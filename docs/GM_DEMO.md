# Trade Partner Intelligence Platform — Demo Guide

A short read-along for the preview at
[https://atlas.ledgestack.com](https://atlas.ledgestack.com). Log
in with the credentials shared separately.

> **Everything you see is fictional sample data.** No real MTN systems are
> connected. Numbers are for shape-testing the platform; treat them as
> illustrative, not indicative.

---

## What this platform does

Explains, validates, and audits FBB trade-partner commissions so Finance
and Revenue Assurance can answer four kinds of questions with evidence,
not with intuition:

1. **What do we owe each partner this month?**
2. **Why did a partner's commission change vs last month?**
3. **Why did a specific partner earn zero commission?**
4. **Can we prove, step-by-step, that we paid a partner the right amount?**

The last one is the newest addition — a persisted *verification chain*
(audit trail) behind every finding, not just a text explanation.

---

## The eight tabs

The tabs share one **Reporting period** selector in the header. It opens on the
latest month, June 2026.

**Overview**: the landing page. It answers "is this month OK, and if not, where
do I look first?" Five bands, top to bottom:
- **Financial position**: the **Outstanding to partners** headline, with
  **Commission owed**, **Amount settled** and **Settlement coverage**, and a
  **Synthetic payments** badge that names the payment source. **Review N payment
  exceptions →** opens the Payment tab on its Exceptions view. **Compare with**
  shows the change against an earlier month.
- **Investigate next**: every dealer account with findings, ranked by severity
  and then outstanding amount, with **View evidence →** and **Ask Atlas about
  these findings**.
- **Evidence gap**: dealer-product combinations with no invoice record.
- **Assurance checks**: finding counts per module for the whole period.
- **Audit evidence**: saved verification chains per audit module. A module shows
  "No saved trails for this period" until someone runs it for that month.

**Commission**: Commission Intelligence. A ledger of dealer accounts, with
**Activation commission** and **Subscriptions** views. **View breakdown →** opens
one account: its recorded commission, zero-commission records, and commission by
denomination against the comparison month. The **Atlas** assistant answers
open questions from the data tools and the knowledge base, and names the tools
it used.

**Activation**: per-dealer activation totals, qualification rates and
month-on-month change, in three views: **Dealer accounts**, **Period comparison**
and **Exceptions**.

**Inventory**: activations against recorded IFS purchases, per dealer and product,
in three views: **Needs investigation**, **Invoice coverage gaps** and **Within
recorded purchases**. **Observed excess only** narrows the comparison to
activations above recorded purchases. The table is server-paginated; search and
the summary figures cover the complete matching result, not only the visible page.

**Payments**: Payment Intelligence. The outstanding headline, then three views of
one bounded collection: **Exceptions**, **All Payments** and **Period comparison**.
**View evidence** on a dealer row opens that exact account: outstanding,
commission owed, amount settled, payment status, recorded activation evidence and,
on request, the saved payment reconciliation trail. **Prepare dispute response**
composes a Finance draft from recorded figures, with no model call, and offers
**Copy to clipboard** and **Download .md**.

**Partner Sales**: the two-login order, invoice and commission-account
simulation. Present it with `docs/PARTNER_SALES_REHEARSAL.md`.

**Financial Health**: three statements and six indicators for 20 sample dealer
businesses, January to June 2026.

**Audit Trails**: the verification-chain browser. Pick a module, read the saved
trails for the period, or run a new assessment. Every "Partner X was or wasn't
paid" claim gets a persisted 6-step chain that a reviewer can walk through and
challenge.

---

## The four audit modules

Every module answers a different question about the same underlying data.
They coexist by design. A partner can, and usually will, appear in several
modules with different verdicts. Counts below are for **Feb 2026** on the sample
data with simulated payments, checked on 2026-12-18.

**1. Zero-Commission**: *"Was Partner X paid for their zero-commission
records for period Y?"* Narrow, per partner. Conclusions: `PAID` /
`NOT_PAID` / `INSUFFICIENT_DATA`. Feb 2026: 487 trails, 460 `NOT_PAID` and 27
`PAID`, all LOW confidence. The sample data is ambiguous on purpose.

**2. Inventory Mismatch**: *"Do Dealer X's activations of product Y
exceed invoiced purchases in a way that isn't explained by carryover,
SKU consolidation, or an ingestion gap?"* One trail per (dealer, product).
Conclusions: `RECONCILED` / `EXCESS_ACTIVATION` / `INSUFFICIENT_DATA`.
Feb 2026: 4,006 trails. 11 `EXCESS_ACTIVATION` at HIGH confidence are the
actionable rows; 1 `RECONCILED`; the rest are `INSUFFICIENT_DATA` because no
invoice record is in the data window.

**3. Payment Reconciliation**: *"Was Partner X paid the correct amount
for period Y?"* Broader than Zero-Commission. It covers every partner with
commission activity, not just zero-commission cases. Conclusions:
- `PAID_IN_FULL`: within ±1 NGN of expected
- `DISPUTED_ROUNDING`: off by <100 NGN or <1% (rounding / FX / small fees)
- `UNDERPAID`: paid less than expected beyond both tolerances
- `OVERPAID`: paid more than expected beyond both tolerances
- `INSUFFICIENT_DATA`: no activity or dataset gap

Feb 2026: 939 trails, 912 `UNDERPAID` at MEDIUM confidence and 27
`PAID_IN_FULL`. The simulated payments produce only those two conclusions.
`OVERPAID` and `DISPUTED_ROUNDING` appear only on APDP data.

**4. Eligibility Window**: *"Are the zero-commission records genuinely
outside the 6-month invoice→activation window?"* Verifies the KB's
most-cited zero-commission root cause per IMEI. Conclusions:
- `POLICY_MET`: every zero-commission record legitimately outside the window
- `POLICY_VIOLATED`: inside-window records with no other explaining root
  cause (partner may be owed commission on the listed IMEIs)
- `MIXED_ATTRIBUTION`: inside-window records exist, but every one is
  attributable to another documented cause (NULL profile / commission rate-card
  lookup miss / Hynex alias). The label is imprecise, not the underlying
  calculation
- `INSUFFICIENT_DATA`

Feb 2026: 487 trails, 465 `MIXED_ATTRIBUTION` and 22 `POLICY_MET`, all HIGH
confidence. This is a real Finance insight: the "6-month rule" label is often
pinned where another root cause is the actual driver.

### Confidence

Every trail carries a `HIGH` / `MEDIUM` / `LOW` confidence, driven by how
many step-level caveats fired. `HIGH` means the chain was clean, `LOW`
means read the step-by-step before acting.

---

## How to run an audit

1. Open the **Audit Trails** tab.
2. Pick a **Module** (four options).
3. Pick a **Reporting period** in the header. Feb 2026 has the richest sample
   data.
4. Saved trails for that module and month load by themselves. If there are none,
   open **Run a new assessment**, tick the acknowledgement and select **Run and
   replace saved trails**. A run takes from a few seconds to about half a minute,
   and it replaces every saved trail for that module and month.
5. Use **Dealer or product search** to filter by partner code or name.
6. Use **Caveat step** to isolate trails where one step recorded a caveat
   ("show me every trail where step 6 flagged an ingestion gap").
7. Select **Open evidence** on a trail to see the full 6-step chain. Each step
   shows what was checked, what was found, and whether it raised a caveat.

---

## Sample-data caveats (be honest with viewers)

- **All numbers are fictional.** No customer PII, no real dealer names. The
  screens do not label themselves as fictional, so say it out loud.
- **Payment side is simulated and environment-matched.** Localhost and Render
  both use `PAYMENT_SOURCE=simulated`, so the Payment tab, Overview position,
  dealer names, totals and exception counts are deterministic and identical.
  The **Synthetic payments** badge names that source. APDP remains available as
  an opt-in integration environment, but is not the data source for the GM
  preview.
- **`Zero-Commission` module reads LOW confidence everywhere.** Legit:
  sample commission rate-card product codes don't overlap activation codes (trips
  step 2) and sample payments are adjacent-period partials (trips step 5). This
  is the system being honest about ambiguous data, not a bug.
- **`Payment Reconciliation` shows two conclusions on the simulated payments**:
  `UNDERPAID` and `PAID_IN_FULL`. Do not promise the four-way spread; that needs
  APDP data.
- **Inventory coverage gaps are large**: intentional. The IFS data window
  doesn't cover every historical purchase, so many activations look "unmatched."
  The audit module treats this as a data-coverage caveat, not a mismatch.
- **Audit evidence depends on saved runs.** A module and month with no run shows
  "No saved trails for this period". Run the modules for Feb 2026 before the
  presentation, not during it.
- **Atlas can be slow.** The Anthropic API is on the hot path and a
  multi-tool answer can take 20–30 seconds. Normal.
- **Inventory and Payment tables are intentionally paginated.** Use search or
  Next/Previous rather than expecting every dealer row in the DOM at once.

---

## What to look at first (3-min GM tour)

1. **Overview**: read the **Financial position** band (Outstanding to partners,
   Commission owed, Amount settled, Settlement coverage, with the Synthetic
   payments badge), then **Investigate next** and **Audit evidence**.
2. Change the period to **Feb 2026**. Outstanding to partners reads
   NGN 5,246,374.49 across 939 dealer accounts.
3. **Payments** → **All Payments** → **View evidence** on any dealer row. Walk the
   account: outstanding, commission owed, amount settled and payment status, then
   recorded activation evidence. Select **Load saved trail** to show the saved
   reconciliation chain. Then **Prepare dispute response** → **Compose response**
   for the Finance-ready draft, and **Download .md**. For Juniper Shore
   Communications (254048) the draft explains all 6 zero-commission records as
   the Hynex / Hynex_1 denomination split.
4. **Audit Trails** → **Payment Reconciliation** for Feb 2026 → note 912
   `UNDERPAID` and 27 `PAID_IN_FULL`, then **Open evidence** on one trail to
   walk the 6-step chain.
5. **Audit Trails** → **Eligibility Window** → note that `MIXED_ATTRIBUTION`
   dominates; open one trail and read step 5 to see the attributed root cause.
6. **Inventory** → **Observed excess only** → 12 dealer-product combinations and
   162 excess units. The top row is Laurel Light Ventures (409091): 164
   activations against 60 recorded purchases.

Known faults and their workarounds: `docs/REHEARSAL_KNOWN_FAULTS.md`.

---

## What we'd love feedback on

- Is the audit-conclusion vocabulary (`UNDERPAID` / `POLICY_VIOLATED` /
  `EXCESS_ACTIVATION`) the right Finance-facing language, or do you have
  in-house terms we should adopt?
- Are the six-step chains the right level of detail, or would you rather
  see fewer steps with richer detail per step?
- Which audit module would you want to see wired to real (not simulated)
  data first?
- What would you want to see that isn't here?

Direct any feedback to Nifesimi.
