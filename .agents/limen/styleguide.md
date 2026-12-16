# Styleguide

> Project-owned coding practice for every coordinator, worker, and reviewer turn. Keep this file at or below 1000 lines. The injected copy is capped at 1000 lines. Edit this file to change how agents write and organize code here. It is not product scope and not speech.

## Shape

- Layers follow AGENTS.md and `backend/tests/test_architecture.py`: Presto SQL in `backend/db/queries.py`, the conversation loop in `agent/agent.py` with no data-layer imports, tool calls translated in `agent/tool_executor.py`, the Anthropic SDK only through `agent/inference.py`. Run the architecture test after touching a layer.
- Business rules live in the knowledge base, not in Python. Code reads rules from the KB; it never keeps a second copy.
- Environment variables are read once in `backend/config.py`. Nowhere else reads the environment.
- Frontend API calls go through `frontend/src/api/client.js`; components never call `fetch` inline. Money and period formatting goes through `frontend/src/lib/format.js`.
- Backend tests live in `backend/tests/`, one file per area (`test_<area>.py`), and run in sample mode with no external services. Frontend journeys live in `frontend/tests/acceptance/`.
- Every module opens with a short docstring or comment saying what it holds and the boundary it keeps, citing the ADR when one governs it.
- Group by responsibility (`backend/sales/`, `frontend/src/components/sales/`), not by technical kind.

## Prefer

- Domain vocabulary from CONTEXT.md; its `_Avoid_` lists are binding in names, comments and copy.
- The dealer-identifier rule from ARCHITECTURE §6: `distributor_code` in SQL, raw frames and tool inputs; `dealer_id`/`dealer_name` in API responses, aliased at the return boundary; `partner_code` in the audit layer; `account_code` in Partner Sales.
- Exact integer amounts in kobo for simulation money; periods as `YYYYMM` strings; displayed money as `NGN X,XXX,XXX.XX`.
- Treat query names, tool names and audit step names as stable keys. Renaming one is a migration, not a refactor.
- Deny by default in access checks; missing configuration leaves the application closed.
- Bounded reads: page size at most 100, with search, filters, sorting, counts and aggregates done on the backend.
- TanStack Query for server state; mount only the active sub-tab.
- Show "Unavailable" when evidence is missing; never coerce it to zero.
- Comments that explain why, at the density of the surrounding file. User-facing copy in plain, short sentences.
- A test for each behaviour change, at the level the change is seen: a backend test for a route or rule, an acceptance journey for a screen.

## Avoid

- SQL outside the declared `SQL_HOMES`, string-built SQL, non-SELECT statements, or naming production schemas.
- Recalculating commission. `fbb_commission.py` is the calculator; the platform validates.
- Write routes outside the Partner Sales simulation, or simulation records mixed into financial evidence.
- Hard-coding business rules, rate cards or root causes in Python or JSX.
- Adding a module to mypy's `ignore_errors` list, adding `# type: ignore` or `noqa` to get green, or skipping and loosening tests. The ignore list only shrinks.
- New dependencies, caches (Redis), cursor pagination or native Presto paging before a measured need.
- Unbounded responses, client-side filtering of full data sets, or mounting every sub-tab at once.
- Drive-by refactors and reformatting. Ruff is correctness-only on purpose; match the surrounding style instead.
- "Fixing" anything listed in ARCHITECTURE §7 "Known Rough Edges" without reading why it is there.
- Narration comments that restate the code, and progress notes in code; session history goes in PROGRESS.md.
