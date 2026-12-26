---
opened: 2026-12-23
---

# F004 · Dealer Marketing is specified for Sales and Distribution: first version, data needed and scope boundary

## Outcome

A written specification says what the first version of Dealer Marketing covers for Sales and Distribution (S&D), which data it needs and does not yet have, and where it sits against the AGENTS.md scope. It is a decision document for the owner, not code.

## Scope

- Name the first version in product terms, from the four steps proposed for it: see the stock, know what sells, share ready-made material, measure the result.
- State the data each step needs and whether the platform has it. Known gaps from the S&D session: no local-government or other location field in the sample records, no stock-balance definition (Inventory compares activations with recorded purchases and must not claim stock on hand), and no stated refresh cadence for the live schema (Live Presto stays parked).
- State where S&D would see each KPI by trade partner and partner type (`account_profile_class`), and whether partner-type filtering or grouping exists today. The records carry the field and the account tables show it; no filter was found.
- Say what in AGENTS.md scope has to change, and who decides: marketing is not in the in-scope list, and notifications and alerts and write-back to production tables are out of scope, which bears on "share ready-made material".
- Say whether S&D may see payment, settlement and dispute figures per dealer without Finance. That is an access decision for its owner, not an assumption.
- Place it in the navigation: the app has eight tabs. Options to weigh: a ninth tab, or demoting the two simulated workspaces (Partner Sales, Financial Health) rather than Audit Trails, which carries the evidence behind the trust claim.

## Out of scope

- Any code, endpoint or screen for Dealer Marketing.
- Editing `spec/vision.md`, which is human-owned; the spec only proposes the change.
- Sending messages or offers to customers, and any claim of real-time data before a refresh cadence is known.

## Acceptance

- The spec lists, for each of the four steps, the data needed, what exists and what is missing.
- Every open decision names its owner and the question to put to them.
- No figure or claim in it is stated as available that the records cannot support.

## Notes

Opened from a Sales and Distribution (S&D) conversation about where the platform goes next. Dealer Marketing is not built and has no screen or endpoint. `spec/vision.md` and the board TRACK say to hold feature work until the GM and Finance feedback; this ticket is specification only, so it does not breach that, but the owner should confirm the S&D audience belongs in the product principles.
