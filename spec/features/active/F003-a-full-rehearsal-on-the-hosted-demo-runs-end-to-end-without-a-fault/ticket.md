---
opened: 2026-12-16
---

# F003 · A full rehearsal on the hosted demo runs end to end without a fault

## Outcome

Someone can present the whole platform to the GM on `atlas.ledgestack.com` without a broken screen, a wrong figure or a surprising answer. Every fault found in a full rehearsal is fixed or written down with a way round it.

## Scope

- Follow `docs/GM_DEMO.md` and `docs/PARTNER_SALES_REHEARSAL.md` on the hosted site: Overview, Commission, Payments, the Atlas acceptance questions, then Partner Sales with Finance in a normal window and the partner in a private window.
- Fix demo faults found along the way, each as its own commit.
- Run after F001 and F002 are deployed.

## Out of scope

- New features, or polish that does not affect what the GM sees.
- Rewriting the presentation deck beyond correcting what the rehearsal shows is wrong.

## Acceptance

- Each of the four Atlas acceptance questions returns a correct, KB-grounded answer on the hosted demo.
- The Partner Sales two-login journey from order to issued invoice to partner view completes with no 403s or stale screens.
- The browser console stays free of errors throughout.
- A short list of known faults and their workarounds is kept beside the rehearsal script, or the list is empty.

## Notes

- Slice 1 (local, 2026-12-18): rehearse both scripts against the local app on sample data, because this seat has no hosted logins, no Anthropic key and no browser. Install frontend dependencies and Playwright Chromium. Run the Playwright acceptance suite. Then walk `docs/GM_DEMO.md` and `docs/PARTNER_SALES_REHEARSAL.md` step by step in Playwright, Finance and partner in separate browser contexts, and capture console errors. Check that every expected text in both scripts matches the current screens; ADR 0003 removed the on-screen fictional labels, so `PARTNER_SALES_REHEARSAL.md` line 19 is likely stale. For the four Atlas acceptance questions, check the tool results on sample data; the live answers need the hosted run. Do not touch the hosted site. Fix each fault as its own commit. Keep the known-faults list beside the rehearsal scripts.
- Slice 2 (hosted): the owner walks the scripts on `atlas.ledgestack.com`, or shares the hosted logins so a job can, then resets the simulation.
