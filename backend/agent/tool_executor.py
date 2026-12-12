"""Routes Claude tool calls to the right backend. No Claude API calls here.

Two routing paths:

  * ``QUERY tools`` — names listed in
    :data:`backend.db.queries.QUERY_NAMES`. The executor calls
    :func:`backend.db.connection.execute_query` and wraps the resulting
    DataFrame in a JSON envelope.

  * ``DIRECT tools`` — names listed in :data:`_DIRECT_HANDLERS`. The executor
    invokes the registered Python handler directly and returns its
    ``tool_result`` block as-is. Used for L2 lookups (e.g.
    ``get_kb_section``) that don't go through the SQL/pandas layer.

Errors (unknown tool, missing parameter, query failure) are returned as
``tool_result`` blocks with ``is_error=True`` and a human-readable message —
the agent loop forwards them to Claude so it can recover or apologise.
"""
from __future__ import annotations

import json
import importlib
from typing import Any, Callable, Literal

from pydantic import BaseModel, ConfigDict, Field

import pandas as pd

from backend.agent import prompts
from backend.agent.measure_scope import DEALER_COMPARISON_MEASURES
from backend.db import queries, financial_health
from backend.db.composite import assemble_dealer_full_context
from backend.db.connection import execute_query
from backend.db.explanation_evidence import FindingEvidenceUnavailable  # noqa: F401  re-exported for agent/explanation.py
from backend.db import subscription_evidence
from backend.db.triage import TRIAGE_HANDLERS

# Defensive cap on the number of tool-result rows we hand back to Claude.
# Anthropic's input context window is 200k tokens; very large tool results
# (e.g. get_inventory_comparison returning 4,000+ NO_INVOICE_RECORD rows)
# can blow past that on the next round-trip. The cap kicks in only when a
# tool returns more rows than this — no existing tool returns more than ~1k
# rows in production so existing behaviour is unaffected. Sort order on the
# original query is preserved, so the most-actionable rows are kept.
_TOOL_ROW_CAP = 500
# Workspace-only fixture reads must not become callable or advertised agent tools.
_INTERNAL_QUERY_NAMES = {"get_subscription_demo_records"}


# measure -> (label, module, reader). Readers return one period-evidence dict:
# reader(period, dealer_id, **_reader_options) per requested month, or for a dealer comparison
# reader(earlier, later, dealer_id) once, keyed on the later month.
_STANDALONE_EVIDENCE = {
    "investigation_priority": ("Investigation priority", "backend.assurance.overview",
                               "investigation_priority_evidence"),
    "dealer_statement": ("Dealer statement", "backend.db.dealer_statement_evidence",
                         "dealer_statement_evidence"),
    "verification_outcome": ("Verification outcome", "backend.audit.verification_outcome",
                             "verification_outcome_evidence"),
    "commission_variance": ("Commission variance by product", "backend.db.variance_evidence",
                            "commission_variance_evidence"),
    "data_coverage": ("Data coverage", "backend.db.data_coverage_evidence", "data_coverage_evidence"),
    "activation_exceptions": ("Activation exceptions", "backend.db.exception_evidence",
                              "activation_exceptions_evidence"),
    "payment_exceptions": ("Payment exceptions", "backend.db.exception_evidence",
                           "payment_exceptions_evidence"),
    "investigation_queue": ("Investigation queue", "backend.assurance.overview",
                            "investigation_queue_evidence"),
}


def _reader_options(measure: str, request: dict[str, Any]) -> dict[str, Any]:
    """Validated scope filters a reader takes besides month and dealer."""
    if measure == 'verification_outcome' and request.get('verification_focus'):
        return {'focus': request['verification_focus']}
    if measure != "investigation_queue":
        return {}
    options = {"severity": request.get("queue_severity"),
               "modules": list(request.get("queue_modules") or [])}
    if request.get("limit") is not None:
        options["limit"] = request["limit"]
    return options


def execute_measure_request(request: dict[str, Any]) -> dict[str, Any]:
    """Route a validated measure request without exposing unrelated query fields."""
    from backend.db.measure_evidence import collect_measure_evidence

    measures = request.get("measures") or []
    if measures == ['dealer_investigation']:
        from backend.db.investigation_evidence import investigate
        result = investigate(request['dealer_id'], request['periods'], request['investigation_family'],
                             offset=request.get('record_offset', 0), limit=request.get('limit') or 20)
        return {'requested_periods': request['periods'], 'dealer_id': request['dealer_id'],
                'measures': [], 'explanations': [], 'investigation': result}
    if len(measures) != 1 or measures[0] not in _STANDALONE_EVIDENCE:
        return collect_measure_evidence(request)
    # Standalone evidence reuses an existing computation unchanged; the
    # reader is resolved at call time so its layer loads only when asked.
    measure = measures[0]
    label, module, reader = _STANDALONE_EVIDENCE[measure]
    read = getattr(importlib.import_module(module), reader)
    periods, dealer_id = list(request["periods"]), request.get("dealer_id")
    if measure in DEALER_COMPARISON_MEASURES:
        evidence = [read(*sorted(periods), dealer_id)]
    else:
        options = _reader_options(measure, request)
        evidence = [read(period, dealer_id, **options) for period in periods]
    return {"requested_periods": periods, "dealer_id": dealer_id, "explanations": [], "measures": [{
        "measure": measure, "label": label, "unit": "text", "aggregation": "none", "note": "",
        "periods": evidence,
    }]}


def execute_dealer_lookup(request: dict[str, Any]) -> dict[str, Any]:
    """Retain bounded name/code association lookup for non-financial questions."""
    from backend.db.measure_evidence import collect_dealer_codes

    return collect_dealer_codes(request)


def execute_affiliation(request: dict[str, Any]) -> dict[str, Any]:
    """Collect the sibling account codes recorded under one dealer, with month commission."""
    from backend.db.affiliation_evidence import collect_affiliation

    return collect_affiliation(request)


def execute_tool(tool_use: dict[str, Any]) -> dict[str, Any]:
    """Execute one ``tool_use`` block and return a ``tool_result`` block.

    Args:
        tool_use: The dict-shaped ``tool_use`` content block from Claude.
            Expected keys: ``id`` (str), ``name`` (str), ``input`` (dict).
            Extra keys are tolerated.

    Returns:
        A ``tool_result`` content block dict with:
            * ``type``: always ``"tool_result"``
            * ``tool_use_id``: echoes ``tool_use["id"]``
            * ``content``: JSON-stringified envelope on success,
              human-readable error message on failure
            * ``is_error``: present and ``True`` only on failure
    """
    tool_use_id = str(tool_use.get("id", ""))
    tool_name = str(tool_use.get("name", ""))
    tool_input = tool_use.get("input") or {}

    if not isinstance(tool_input, dict):
        return _error_result(
            tool_use_id,
            f"Tool input must be a JSON object, got {type(tool_input).__name__}.",
        )

    # Direct handlers (L2 KB lookup, etc.) bypass the SQL/pandas layer.
    if tool_name in _DIRECT_HANDLERS:
        try:
            return _DIRECT_HANDLERS[tool_name](tool_use_id, tool_input)
        except Exception as exc:  # noqa: BLE001 — surface any failure to Claude
            return _error_result(
                tool_use_id,
                f"Tool {tool_name!r} failed: {type(exc).__name__}: {exc}",
            )

    if tool_name not in queries.QUERY_NAMES or tool_name in _INTERNAL_QUERY_NAMES:
        valid_query = [name for name in queries.QUERY_NAMES if name not in _INTERNAL_QUERY_NAMES]
        valid_direct = list(_DIRECT_HANDLERS.keys())
        return _error_result(
            tool_use_id,
            (
                f"Unknown tool: {tool_name!r}. "
                f"Valid tools: {valid_query + valid_direct}."
            ),
        )

    try:
        df = execute_query(tool_name, tool_input)
        if tool_name == "get_orsc_summary" and not df.empty:
            # Share the workspace's recorded evidence without changing revenue SQL.
            evidence = subscription_evidence.summaries(str(tool_input["mon_period"]))
            df = pd.DataFrame([
                {**row, **evidence.get(str(row["dealer_id"]), subscription_evidence.unavailable())}
                for row in df.to_dict(orient="records")
            ])
    except KeyError as exc:
        return _error_result(
            tool_use_id,
            f"Missing required parameter for {tool_name}: {exc}",
        )
    except Exception as exc:  # noqa: BLE001 — surface any failure to Claude
        return _error_result(
            tool_use_id,
            f"Tool {tool_name!r} failed: {type(exc).__name__}: {exc}",
        )

    return _success_result(tool_use_id, tool_name, tool_input, df)


# ---------------------------------------------------------------------------
# Direct handlers — non-query tools that bypass the SQL layer entirely
# ---------------------------------------------------------------------------


def _handle_get_kb_section(
    tool_use_id: str, tool_input: dict[str, Any]
) -> dict[str, Any]:
    """L2 KB lookup. Returns the requested addendum's markdown verbatim."""
    section = tool_input.get("section")
    if not section or not isinstance(section, str):
        valid = sorted(prompts.ADDENDA_REGISTRY.keys())
        return _error_result(
            tool_use_id,
            (
                "get_kb_section requires a 'section' string parameter. "
                f"Valid sections: {valid}."
            ),
        )

    try:
        content = prompts.get_kb_section(section)
    except KeyError:
        valid = sorted(prompts.ADDENDA_REGISTRY.keys())
        return _error_result(
            tool_use_id,
            (
                f"Unknown KB section: {section!r}. "
                f"Valid sections: {valid}."
            ),
        )
    except FileNotFoundError as exc:
        return _error_result(
            tool_use_id,
            f"KB addendum file missing on disk: {exc}",
        )

    envelope = {
        "tool": "get_kb_section",
        "section": section,
        "description": str(
            prompts.ADDENDA_REGISTRY[section].get("description", "")
        ),
        "content_chars": len(content),
        "content": content,
    }
    return {
        "type": "tool_result",
        "tool_use_id": tool_use_id,
        "content": json.dumps(envelope, ensure_ascii=False),
    }


def _handle_get_dealer_full_context(
    tool_use_id: str, tool_input: dict[str, Any]
) -> dict[str, Any]:
    """L1 composite — one call returns the full dealer dossier across Phases 1-4."""
    distributor_code = tool_input.get("distributor_code")
    mon_period = tool_input.get("mon_period")

    if not distributor_code or not isinstance(distributor_code, (str, int)):
        return _error_result(
            tool_use_id,
            "get_dealer_full_context requires a 'distributor_code' parameter.",
        )
    if not mon_period or not isinstance(mon_period, str):
        return _error_result(
            tool_use_id,
            "get_dealer_full_context requires a 'mon_period' string parameter "
            "in YYYYMM format.",
        )

    try:
        dossier = assemble_dealer_full_context(
            str(distributor_code), str(mon_period)
        )
    except Exception as exc:  # noqa: BLE001 — surface to Claude
        return _error_result(
            tool_use_id,
            f"get_dealer_full_context failed: {type(exc).__name__}: {exc}",
        )

    envelope: dict[str, Any] = {
        "tool": "get_dealer_full_context",
        "parameters": {
            "distributor_code": str(distributor_code),
            "mon_period": str(mon_period),
        },
        **dossier,
        "drill_down_hint": (
            "This is the dealer's full Phase 1-4 dossier in one envelope. "
            "Lead the response with the dealer name + period, then the "
            "headline (commission, qualification rate, payment status). "
            "If there are inventory.confirmed_mismatches > 0 or "
            "activation_exceptions, present those next — they explain why "
            "payment is DISPUTED / PARTIALLY_PAID. For prior-month "
            "comparison call get_month_on_month_variance separately."
        ),
    }

    return {
        "type": "tool_result",
        "tool_use_id": tool_use_id,
        "content": json.dumps(envelope, ensure_ascii=False),
    }


def _handle_compile_data_coverage_ticket(
    tool_use_id: str, tool_input: dict[str, Any]
) -> dict[str, Any]:
    """Compile the ServiceNow ticket draft for FBB data coverage gaps."""
    from backend.db.data_coverage import compile_data_coverage_ticket

    mon_period = tool_input.get("mon_period")
    source = tool_input.get("source", "both")

    if not mon_period or not isinstance(mon_period, str):
        return _error_result(
            tool_use_id,
            "compile_data_coverage_ticket requires a 'mon_period' string "
            "parameter in YYYYMM format.",
        )
    if source not in ("ifs", "usp", "both"):
        return _error_result(
            tool_use_id,
            f"compile_data_coverage_ticket: invalid source {source!r}. "
            "Must be 'ifs', 'usp', or 'both'.",
        )

    try:
        payload = compile_data_coverage_ticket(str(mon_period), source=source)  # type: ignore[arg-type]
    except Exception as exc:  # noqa: BLE001 — surface to Claude
        return _error_result(
            tool_use_id,
            f"compile_data_coverage_ticket failed: {type(exc).__name__}: {exc}",
        )

    envelope = {
        "tool": "compile_data_coverage_ticket",
        "parameters": {"mon_period": mon_period, "source": source},
        **payload,
        "drill_down_hint": (
            "Lead with the severity + affected_dealers count. Present the "
            "IFS and partner-classification dealer tables verbatim if the user wants the full "
            "list, otherwise summarise the top-3 by activation count. "
            "Hand the markdown ticket_body to the user as-is — they paste "
            "it into ServiceNow themselves (Stage 1 — no live submission)."
        ),
    }
    return {
        "type": "tool_result",
        "tool_use_id": tool_use_id,
        "content": json.dumps(envelope, ensure_ascii=False),
    }


class _FinancialPeriod(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    mon_period: str = Field(pattern=r'^\d{4}(0[1-9]|1[0-2])$')


class _FinancialReportInput(_FinancialPeriod):
    distributor_code: str = Field(min_length=1, max_length=100)


class _FinancialSummaryInput(_FinancialPeriod):
    search: str = Field(default='', max_length=200)
    sort_by: Literal['dealer_name', 'revenue', 'net_profit'] = 'dealer_name'
    direction: Literal['asc', 'desc'] = 'asc'
    limit: int = Field(default=25, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


def _handle_financial_report(tool_use_id, tool_input):
    request = _FinancialReportInput.model_validate(tool_input)
    report = financial_health.get_report(request.distributor_code, request.mon_period)
    return {
        'type': 'tool_result', 'tool_use_id': tool_use_id,
        'content': json.dumps({
            'tool': 'get_financial_health_report', 'parameters': request.model_dump(),
            'source': 'synthetic', 'provenance': financial_health.PROVENANCE,
            'status': 'available' if report else 'unavailable', 'report': report,
            'available_periods': financial_health.PERIODS,
            'reason': None if report else 'No synthetic statement exists for this dealer and month. Use the financial summary to find supported dealers; missing data is not zero.',
        }, ensure_ascii=False),
    }


def _handle_financial_summary(tool_use_id, tool_input):
    request = _FinancialSummaryInput.model_validate(tool_input)
    parameters = request.model_dump()
    period = parameters.pop('mon_period')
    summary = financial_health.list_dealers(period, **parameters)
    return {
        'type': 'tool_result', 'tool_use_id': tool_use_id,
        'content': json.dumps({'tool': 'get_financial_health_summary',
                               'parameters': request.model_dump(), **summary}, ensure_ascii=False),
    }


# Registry: tool name -> (tool_use_id, tool_input) -> tool_result dict
_DIRECT_HANDLERS: dict[
    str, Callable[[str, dict[str, Any]], dict[str, Any]]
] = {
    "get_financial_health_report": _handle_financial_report,
    "get_financial_health_summary": _handle_financial_summary,
    "get_kb_section": _handle_get_kb_section,
    "get_dealer_full_context": _handle_get_dealer_full_context,
    "compile_data_coverage_ticket": _handle_compile_data_coverage_ticket,
}


# ---------------------------------------------------------------------------
# Result helpers
# ---------------------------------------------------------------------------


def _success_result(
    tool_use_id: str,
    tool_name: str,
    tool_input: dict[str, Any],
    df: pd.DataFrame,
) -> dict[str, Any]:
    """Wrap a successful DataFrame result in a tool_result block.

    Two envelope shapes:

      1. **Triaged** — if the tool has a registered triage handler in
         :data:`backend.db.triage.TRIAGE_HANDLERS`, the envelope contains
         ``headline`` + ``must_review`` (≤10 rows) + ``worth_review`` (≤10 rows)
         plus the full ``row_count`` and an optional ``drill_down_hint``. The
         full row dump is replaced — the agent gets the answer first, not the
         haystack.

      2. **Raw rows** — fallback for tools without a triage handler. Same shape
         as before: ``row_count`` + ``rows`` (capped at ``_TOOL_ROW_CAP`` with
         ``truncated`` / ``total_rows`` indicators if the cap kicks in).
    """
    total_rows = int(len(df))

    triage_fn = TRIAGE_HANDLERS.get(tool_name)
    if triage_fn is not None:
        triage = triage_fn(df, tool_input)
        envelope: dict[str, Any] = {
            "tool": tool_name,
            "parameters": tool_input,
            "row_count": total_rows,
            "envelope_shape": "triaged",
            "headline": triage.get("headline", {}),
            "must_review": triage.get("must_review", []),
            "worth_review": triage.get("worth_review", []),
        }
        if "drill_down_hint" in triage:
            envelope["drill_down_hint"] = triage["drill_down_hint"]
        return {
            "type": "tool_result",
            "tool_use_id": tool_use_id,
            "content": json.dumps(envelope, ensure_ascii=False),
        }

    # Untriaged fallback — same shape as before.
    if total_rows > _TOOL_ROW_CAP:
        df_for_wire = df.head(_TOOL_ROW_CAP)
        envelope = {
            "tool": tool_name,
            "parameters": tool_input,
            "row_count": _TOOL_ROW_CAP,
            "total_rows": total_rows,
            "truncated": True,
            "truncation_note": (
                f"Result truncated to the first {_TOOL_ROW_CAP} rows of "
                f"{total_rows} total. Rows are returned in the query's "
                "natural sort order; the most-actionable rows come first."
            ),
            "rows": _df_to_records(df_for_wire),
        }
    else:
        envelope = {
            "tool": tool_name,
            "parameters": tool_input,
            "row_count": total_rows,
            "rows": _df_to_records(df),
        }
    if tool_name == "get_dealer_codes":
        envelope.update(df.attrs.get("lookup_metadata", {}))
    return {
        "type": "tool_result",
        "tool_use_id": tool_use_id,
        "content": json.dumps(envelope, ensure_ascii=False),
    }


def _error_result(tool_use_id: str, message: str) -> dict[str, Any]:
    """Wrap an error message in a tool_result block flagged as an error."""
    return {
        "type": "tool_result",
        "tool_use_id": tool_use_id,
        "content": message,
        "is_error": True,
    }


def _df_to_records(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Convert a DataFrame to a list of JSON-friendly dicts.

    Round-trips through ``df.to_json`` so numpy ints/floats, NaN, and date
    columns are normalised exactly the way pandas would normalise them for
    network transport. Returns ``[]`` for an empty DataFrame.
    """
    if df.empty:
        return []
    rows_json = df.to_json(
        orient="records",
        date_format="iso",
        default_handler=str,
    )
    return json.loads(rows_json)



def execute_explanation_evidence(
    request: dict[str, Any], *, check_active: Callable[[], None] | None = None,
) -> dict[str, Any]:
    """Application-only route for scoped finding evidence; not a model tool."""
    from backend.db.explanation_evidence import assemble_finding_evidence
    return assemble_finding_evidence(request, check_active=check_active)


def execute_portfolio_discovery(request: dict[str, Any]) -> dict[str, Any]:
    from backend.db.portfolio_discovery import discover_zero_commission
    return discover_zero_commission(request['periods'][0], limit=request.get('limit') or 20,
                                    offset=request.get('discovery_offset', 0))
