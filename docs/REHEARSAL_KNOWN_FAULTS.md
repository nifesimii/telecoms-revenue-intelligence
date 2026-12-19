# Rehearsal known faults

Faults found while rehearsing [GM_DEMO.md](GM_DEMO.md) and
[PARTNER_SALES_REHEARSAL.md](PARTNER_SALES_REHEARSAL.md), with a way round each one.
Delete an entry when it is fixed. An empty list means the last rehearsal found none.

Last rehearsal: 2026-12-18, local only, on sample data. It ran both scripts in
Playwright Chromium against the real API, on the Vite dev server and on a production
build, with Finance and the partner in separate browser contexts. The console stayed
free of errors, and no request failed, in every walk. The hosted site was not touched.

## Open faults

| Fault | Where | Way round |
| --- | --- | --- |
| With DejaVu Sans as the only fallback font, the Partner Sales invoice table overflows at 320px with amounts near NGN 83 billion. The 320px acceptance checks for the largest amounts fail on such a machine. | Linux without Arial-metric fonts. Windows, macOS and Liberation Sans fit. | None needed for the presentation, which uses a laptop screen and amounts below NGN 1 million. |

## Not yet rehearsed on the hosted site

The local seat has no hosted logins and no Anthropic key. These checks remain for the
hosted rehearsal.

- **Atlas answers.** The four acceptance questions need the live model. Their tool
  results on sample data are correct: the June 2026 dealer summary ranks 922 dealers
  for NGN 52,249,054.17; dealer 74050 changes from NGN 1,216,590.87 in May to
  NGN 1,267,922.85 in June, led by MIFI_1 (+NGN 33,906.87); 74050 has 104
  zero-commission records in June; the June ORSC summary lists 157 dealers, 61 of them
  with zero-amount records.
- **Saved audit trails.** Audit Trails and the Overview's Audit evidence band read the
  audit database. Each module and month shows "No saved trails for this period" until it
  is run, and a run replaces that module and month's trails. Run the four modules for
  Feb 2026 on the hosted site before presenting, not during it.
- **Simulation reset.** Reset the Partner Sales simulation shortly before presenting.

## Local rehearsal setup

- Without Chrome: `npx --prefix frontend playwright install chromium`, then
  `PLAYWRIGHT_CHANNEL= npm --prefix frontend run test:acceptance`.
- Without the audit database, Audit Trails says "Saved evidence could not be read" and
  the Overview says "Audit source unavailable", and the console logs one 503 per audit
  module. Start it first with `docker compose up -d fbb-postgres`.
- A production build served by `vite preview` needs `VITE_API_URL=http://localhost:8000`
  at build time. `frontend/.env.production` leaves it empty, because the hosted backend
  serves the frontend from the same origin.
