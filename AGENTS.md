# Trade Partner Intelligence Platform

A finance intelligence platform that explains, validates and investigates FBB
trade partner commissions. Finance and Revenue Assurance use it to show each
dealer what MTN owes, explain the variance between a dealer's expected figure
and MTN's calculated figure, and resolve disputes with evidence. FBB Operations
uses it for partner performance.

`CLAUDE.md` imports this file; edit it here only.

## Where things live

Read these on demand, not up front.

- `ARCHITECTURE.md`: structure and data flow. Read §7 "Known Rough Edges" before
  "fixing" anything that looks odd.
- `PROGRESS.md`: newest session on top. The first session is the current state.
- `CONTEXT.md`: domain vocabulary. Use its terms; its `_Avoid_` lists are binding.
- `docs/adr/`: decisions that constrain the design.
- `backend/agent/tools.py`: the tool catalogue. `.env.example`: environment variables.

## Scope

In scope: activation commission explanation and validation; ORSC revenue
explanation and validation; dealer-level variance investigation; zero-commission
root cause classification.

The platform validates existing calculations. `fbb_commission.py` stays the
calculator; commission recalculation is out of scope.

Out of scope: partner self-service or an IMEI-level dealer portal; MoMo, VTU and
Bonus programs; OCR and contract extraction; multi-agent systems; notifications
and alerts; write-back to any production table; a vector store or embedding
pipeline; dynamic SQL generation; ORSC continuity monitoring; the UDDM platform.
Write endpoints exist only for the fictional Partner Sales simulation
(`docs/adr/0002-partner-sales-two-logins.md`), which also bounds partner login
and tenant isolation to its demonstration logins.

## Layers

`backend/tests/test_architecture.py` enforces the mechanical rules below. Run it
after touching a layer; its failure message names the file and the fix.

- `db/queries.py` is the home of all Presto SQL: parameterized with `%(name)s`,
  SELECT only, filtered by `mon_period`, reading the `development` schema
  (`fbb_comm_dev_act`, `fbb_comm_orsc`, `fbb_comm_inv_sales`, `usp_dimension`).
  Other SQL homes are declared, with reasons, in the test's `SQL_HOMES`.
- `agent/agent.py` owns the conversation loop and has no data-layer imports.
  `agent/tool_executor.py` turns a tool call into a data-layer call and knows
  nothing of Claude's API format. The Anthropic SDK is reached only through
  `agent/inference.py`.
- `agent/prompts.py` builds the system prompt from the knowledge base. Business
  rules live in the KB; Python holds no copy of them.

## Bounded collections

- Inventory and Payment tables use bounded collection responses. Maximum page
  size is 100. The backend owns search, filters, whitelisted deterministic
  sorting, counts and whole-filter-set aggregates.
- Payment Exceptions and All Payments share `/payments`; derive the second view
  from the first read.
- Expanded verification evidence loads per dealer-period on demand.
- TanStack Query owns page caching and deduplication; mount only the active
  Payment sub-tab.
- Native Presto/Postgres paging, Redis and cursor pagination wait for measured
  live query plans.

## Knowledge base and answers

The core KB (`backend/knowledge_base/fbb_commission_kb.md`) is injected whole
into the system prompt; addenda under `knowledge_base/addenda/` are fetched on
demand through `get_kb_section`. The agent explains results from the KB and
cites only rules the KB documents.

Zero-commission records have four root causes:
1. Product not matched to the commission rate card (legacy code `USP_SNAPSHOT_MISS`)
2. Outside the 6-month eligibility window
3. NULL `account_profile_class`
4. Known denomination split (Hynex/Hynex_1)

Answer behaviour:
1. Name the tool called and the period.
2. Lead with the headline number.
3. Explain variances with KB root causes.
4. Stay inside what the data and KB support.
5. Format money as `NGN X,XXX,XXX.XX`.
6. When the tools and KB cannot answer a question, say so and name the data needed.
7. Keep SQL out of responses.

Acceptance questions the agent must answer correctly: "Summarise dealer
commissions for [month]" (ranked table with totals); "Why did [dealer]'s
commission change vs last month?" (delta by denomination); "Which dealers have
zero-commission records and why?" (one of the four causes each); "What is the
ORSC summary for [month]?" (dealer totals with zero-amount flags).

## Local development

`USE_SAMPLE_DATA=true` reads pandas from `data/samples/` CSVs, so every tool and
test runs without Presto or Anthropic access.

Before calling work done, run what CI runs:

```
.venv/bin/pytest backend/tests -q    # about 3 minutes
.venv/bin/ruff check .
.venv/bin/mypy
cd frontend && npm run build
```

mypy gates every module except the ones listed under `ignore_errors` in
`pyproject.toml`. That list only shrinks: fix a module's errors, then delete it
from the list.

## Agent skills

### Issue tracker

Issues are tracked in GitHub Issues on this repo, using the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Uses the default labels: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `CONTEXT.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
