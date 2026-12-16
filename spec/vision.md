# Vision

> Human-owned durable intent for every role. Keep this file at or below 1000 lines. The injected copy is capped at 1000 lines; keep each item high-signal and move supporting history to feature notes. The coordinator may propose changes but does not invent or rewrite this intent unprompted.

## Product principles

- Finance and Revenue Assurance use the platform to show each dealer what MTN owes, explain the variance between the dealer's figure and MTN's, and resolve disputes with evidence. FBB Operations uses it for partner performance.
- The platform validates; it never recalculates. `fbb_commission.py` stays the calculator.
- Recorded figures come before explanation, and every explanation traces to evidence the user can inspect.
- The agent cites only rules the KB documents. When the tools and KB cannot answer, it says so and names the data needed; it does not guess.
- Unavailable is never shown as zero.
- Read-only against production. Writes exist only in the fictional Partner Sales simulation, for its demonstration logins.
- Collections are bounded: at most 100 rows per page, and the backend owns search, sorting, counts and aggregates.
- The AGENTS.md out-of-scope list is binding: no partner portal, no MoMo/VTU/Bonus, no OCR, no multi-agent systems, no alerts, no vector store, no dynamic SQL.

## Current direction

- Present the platform to the GM end to end on `atlas.ledgestack.com` with fictional sample data. The date is not set, so the hosted demo stays ready to show at short notice; deploying right before presenting resets the simulation to its seed.
- The bare bones are built. The GM presentation and the conversations with Finance that follow it decide the product's next direction; until then, don't build speculative features.
- Until that feedback arrives, change only what makes the demo wrong, fragile or hard to follow.
