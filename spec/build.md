# Build

> Coordinator-maintained narrative board. TRACK, NEXT, PARKED and DROPPED are coordinator prose: keep them true in the change that moves feature state. NOW and PROVEN are generated from the feature lanes by `limen land`, `limen ticket done` and `limen board --write`; edit the tickets, not those lines.

TRACK at most three bullets. NEXT one clause per ticket. PROVEN names the last ten landed features, then one count line per month.

Status marks are prose only: 🟠 ACTIVE · 🔴 PLANNED · 🟢 PROVEN · ⚪ DROPPED. Nothing in `limen` treats them as workflow state.

## TRACK

- GM presentation readiness: the hosted demo at `atlas.ledgestack.com` tells the end-to-end story on fictional sample data and can be shown at short notice, because the date is not set.
- Hold feature work until the GM presentation and the Finance conversations after it set the next direction; fix only what makes the demo wrong, fragile or hard to follow.

## NOW

<!-- Generated from spec/features/active/ by limen land, limen ticket done and limen board --write. Edit the tickets, not these lines. -->

- `F003-a-full-rehearsal-on-the-hosted-demo-runs-end-to-end-without-a-fault` (🟠 ACTIVE): A full rehearsal on the hosted demo runs end to end without a fault; needs Adam since 2026-12-18: The hosted half of F003 needs the atlas.ledgestack.com logins, which this seat does not have. Will you walk docs/GM_DEMO.md and docs/PARTNER_SALES_REHEARSAL.md on the hosted site yourself after the local slice lands (recommended: the logins stay off this seat), or put the hosted DEMO_LOGINS in a local untracked file for a job to use?

## NEXT

- None planned: after F003, hold feature work until the GM presentation sets the direction.

## PARKED

- Live Presto: `_run_presto` stays unimplemented until a service account exists and Finance confirms the direction.
- Enterprise identity and authorisation: demonstration logins suffice until the platform leaves demo use.
- APDP Kafka and Flink ingestion: the fixture path feeds the demo; the live path waits for a real data source.

## DROPPED

## PROVEN

<!-- Generated from spec/features/done/ by limen land, limen ticket done and limen board --write. Edit the tickets, not these lines. -->

- `F002-opening-the-partner-commission-account-logs-no-no-queryfn-error` (🟢 PROVEN): Opening the Partner Commission Account logs no No-queryFn error; landed 2026-12-16
- `F001-the-demo-prep-changes-are-committed-and-live-on-atlas-ledgestack-com` (🟢 PROVEN): The demo-prep changes are committed and live on atlas.ledgestack.com; landed 2026-12-16
- 2026-12: 2 landed. spec/features/done/2026-12/
