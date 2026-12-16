---
opened: 2026-12-16
landed: 2026-12-16
---

# F002 · Opening the Partner Commission Account logs no No-queryFn error

## Outcome

Opening the Partner Commission Account as Finance no longer logs TanStack Query's "No queryFn was passed" error in the browser console, so a presenter who opens dev tools sees a clean console. Closes GitHub issue #18.

## Scope

- Start at `frontend/src/components/sales/CommissionAccount.jsx` and `frontend/src/hooks/useWorkspaceQuery.js`: find the query, or a query sharing its key, that starts without a `queryFn`.
- First confirm the error still appears on the current build; if it does not, record that and close #18.

## Out of scope

- Other console warnings and any change to what the Commission Account shows.

## Acceptance

- Opening the commission account as Finance logs no "No queryFn was passed" error.
- The Partner Sales acceptance tests still pass.
- #18 is closed with a pointer to the fix.

## Notes

- Not reproduced on 2026-12-16. The installed TanStack Query (5.102.3, unchanged since #18 was filed) contains no "No queryFn was passed" text; its only related failure is a `Missing queryFn` query error, which neither TanStack nor the app logs. All three Commission Account queries (`['health']`, `['dealer-statement', …]`, `['commission-detail', …]`) pass a `queryFn`, as does every query sharing those keys. The full acceptance suite (106 tests) and a Finance session on the local app, opening all six commission accounts including the linked 296065, logged no queryFn message. Close #18 as not reproducible; reopen with the exact console text if it returns.

