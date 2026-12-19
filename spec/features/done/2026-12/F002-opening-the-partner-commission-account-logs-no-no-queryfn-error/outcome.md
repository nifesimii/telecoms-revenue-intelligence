# Outcome

Fixed in commit 37a4603, not "does not reproduce". The "No queryFn was passed" console error from #18 comes from the Payments list: its evidence badge ran a dealer-verification query without a `queryFn`. Commit 37a4603 gives that query the shared query function, and the new acceptance test in `payments.spec.js` fails on the base code with the exact #18 message.

The first finding was wrong. It said that TanStack Query 5.102.3 contains no such text. The message is in `@tanstack/react-query/build/modern/useBaseQuery.js` and is logged in development builds only. The first search looked only in `query-core`. #18 was closed as not planned on 2026-12-16 on that wrong reasoning. Reopening it and closing it against 37a4603 is the owner's decision. Not verified: that the Commission Account screen in #18 showed the same Payments-list query.
