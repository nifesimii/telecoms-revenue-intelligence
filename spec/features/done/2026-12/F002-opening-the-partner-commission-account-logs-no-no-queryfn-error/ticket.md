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

- Corrected: the first search was wrong. TanStack Query 5.102.3 does log "No queryFn was passed" (`@tanstack/react-query/build/modern/useBaseQuery.js`, development builds). The Payments list evidence badge ran a dealer-verification query without a `queryFn`; commit 37a4603 fixes it and a new acceptance test in `payments.spec.js` covers it. Not verified: that the Commission Account screen in #18 showed the same query.

