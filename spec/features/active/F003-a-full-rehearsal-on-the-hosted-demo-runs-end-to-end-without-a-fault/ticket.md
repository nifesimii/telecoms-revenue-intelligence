---
opened: 2026-12-16
needs-adam: "The hosted half of F003 needs the atlas.ledgestack.com logins, which this seat does not have. Will you walk docs/GM_DEMO.md and docs/PARTNER_SALES_REHEARSAL.md on the hosted site yourself after the local slice lands (recommended: the logins stay off this seat), or put the hosted DEMO_LOGINS in a local untracked file for a job to use?"
needs-adam-on: 2026-12-18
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

- The local rehearsal comes first, on sample data with Playwright, because this seat has no hosted logins, no Anthropic key and no browser. The hosted walk follows it.
- Open: `docs/PARTNER_SALES_REHEARSAL.md` still says the screens call the records fictional, which ADR 0003 removed.
