# Glossary

The words this product uses for its main things: one meaning per word, the words
the code uses for the same thing, and the words to avoid. Look a term up; do not
read the file front to back.

## How to use this file

- Use the **product word** in screens, answers, tickets and docs. Use the **code
  words** only in code, queries and API payloads, and do not rename them: tool names,
  audit module names, enum values and columns are persisted or allow-listed
  (`ARCHITECTURE.md` §6 "Naming").
- A bare word that appears under **Qualify** has several meanings. Never use it alone.
- `CONTEXT.md` defines 23 terms in full. Its `_Avoid_` lists are binding and win
  over this file. Those terms appear here as one-line entries marked `CONTEXT.md`.
- `ARCHITECTURE.md` §6 owns the layer-by-layer rule for dealer identifiers. The KB
  (`backend/knowledge_base/`) owns the commission rules. This file owns the words.
- Entries marked **⚠ Confirm** are proposed from the code and not yet agreed. They
  are numbered in §12. Unmarked entries come from `CONTEXT.md`, the KB, an ADR,
  `ARCHITECTURE.md`, or were agreed with the maintainer on 2026-12-26.

Contents: [1 Parties](#1-parties-and-identifiers) · [2 Time](#2-time-and-periods) ·
[3 Commission](#3-commission) · [4 Settlement](#4-settlement-balances-and-invoices) ·
[5 Inventory](#5-inventory) · [6 Assurance](#6-assurance-audit-and-evidence) ·
[7 Atlas](#7-atlas) · [8 Data modes](#8-data-modes-and-not-real-data) ·
[9 Partner Sales and Financial Health](#9-partner-sales-and-financial-health) ·
[10 Acronyms](#10-systems-and-acronyms) · [11 Inconsistencies](#11-naming-inconsistencies) ·
[12 Confirm](#12-definitions-needing-confirmation) · [13 Maintenance](#13-maintaining-this-file)

---

## 1. Parties and identifiers

**Dealer**: one trade partner account, identified by its account code. A dealer is
never a business that holds several codes.
- Code: `dealer_id`, `dealer_name` (API responses, frontend); `distributor_code`, `distributor_name` (raw tables, query and tool inputs).
- Avoid: "dealer" for several same-named accounts taken together; "distributor" in product copy.

**Trade partner**: the same account in contractual and sales framing, as in Partner Sales.
- Code: `partner`, `buyer` objects in `backend/sales/`.
- Avoid: bare "partner" outside Partner Sales terms (partner login, partner order).
- ⚠ Confirm 1: trade partner and dealer are the same grain.

**Account code**: the identifier of one exact account (`CONTEXT.md`). Same-named accounts have different account codes.
- Code, one field under five names: `distributor_code` (raw, queries, tool inputs); `dealer_id` (API responses); `account_code` (Partner Sales); `partner_code` (audit trail subject, may be composite `dealer:product`); `customer_no` (IFS invoice history).
- Avoid: "Partner code" for an account code (`CONTEXT.md`).

**Recorded name**: the dealer name as stored in the records. It is the only link between accounts that may belong to one business, and it is unverified.
- Code: `distributor_name`; `dealer_aliases.json`; tool `get_dealer_codes`.
- Qualify: say "other codes recorded under the same name". Never "same dealer", "branch" or "legal entity" (`docs/DEALER_CODE_LOOKUP.md`).

**Partner type**: the classification of an account: FIXED BROADBAND, DATA PARTNERS, CONNECT STORES, CONNECT HUB, PENTAGON FRANCHISE, ENTERPRISE BUSINESS, DEALER, SIM REG AGENCY or POS AGENCY. Its presence does not prove commission eligibility. An account with no entry in the customer master has no partner type: a **missing partner classification**.
- Code: `account_profile_class` (tables, API); `partner_type` (customer master, KB); `profile_class` (backend helpers).
- ⚠ Confirm 2: "partner type" is the product word.
- Avoid: reading "DEALER" (one value) as the name for every account.

**MTN Finance**, **Revenue Assurance**, **FBB Operations**: the internal users. Product-master owners resolve denomination splits (KB §11).
- Code: `internal login` role; no code word for the others.

---

## 2. Time and periods

**Reporting month**: the calendar month whose records are examined, written `YYYYMM`. It selects records. It is not the anchor of the eligibility window.
- Code: `mon_period` (source tables, queries, most API); `report_month` (`payment_simulation.csv`); `reporting_period` (helpers); `period` (generic).
- Avoid: "statement period" for it.

**Comparison month**: the earlier month a figure is compared with. In Financial Health it is the previous available month, and January has none.
- Code: `prior_period`, `period_a` / `period_b` (variance tools).

**Statement period**: the span over which opening outstanding commission rolls to closing outstanding commission in the Partner Commission Account (`CONTEXT.md`).
- ⚠ Confirm 3: the statement period always equals one reporting month.

**Eligibility window**: **open term, no agreed definition.** Two definitions conflict: a window relative to the reporting month (the KB's "6-month" rule), and an invoice-to-activation interval of 0–180 days (the audit model and the sample-data demo policy). Finance owns the decision.
- Code: `eligibility_window` (audit module); `OUTSIDE_6_MONTH_WINDOW` (recorded reason); `activation-180d-v1` (rule version).
- Qualify: always name which window; never state that an activation is "ineligible" in live mode.

---

## 3. Commission

**Commission**: **Qualify.** It names three different things. Say activation commission, subscription commission, or ORSC subscription revenue (which is not commission).

**Activation commission**: the recorded commission on a partner's device activations (`CONTEXT.md`). Distinct from subscription revenue and from settlement.
- Code: `activation_commission_amount`; `commission_owed` (payment tables); the sum of `commission_rate` over qualified records.
- Avoid: "payable" or "authoritative" for recorded commission. Recorded commission does not establish commission payable. ⚠ Confirm 4: the KB also calls `commission_owed` "the authoritative amount MTN owes".

**Activation**: the first subscriber activation of one device, identified by IMEI. One record per device.
- Code: `first_activation_date`, `imei`, table `fbb_comm_dev_act`.
- Avoid: "sale". Activations are not retail sales or purchases (see **Sales**).

**Commission rate card**: the monthly price list that gives each product a commission amount per activation. Matched by month snapshot.
- Code: `usp_dimension`, `USP`, `usp_snapshot_period`, `usp_lookup`, `USP_SNAPSHOT_MISS` (compatibility aliases, kept).
- Avoid: "USP" in prose; `backend/terminology.py` rewrites it.

**Unit selling price**: the numeric selling price of a product on the rate card. It is not the commission amount.
- Code: `unit_selling_price`.

**Commission amount per activation**: the rate card's commission for one activation, in NGN.
- Code: `commission_rate`. The column holds an amount (for example 1,255.81), not a percentage.
- Avoid: reading `commission_rate` as a percentage; deriving it as 10% of the selling price. The 5G ROUTER tier is not 10%.

**Denomination**: the rate-card tier of a product: MIFI, MIFI_1, HYNETFLEX, HYNETFLEX_1, 5G ROUTER. Month-on-month changes are explained by denomination.
- Code: `product_denomination`; `calculation_denomination`, `canonical_denomination` (calculation evidence).
- Avoid: "denomination" for the product itself.

**Product**: one sellable item, identified by product code.
- Code: `product_code` (activation, ORSC); `item_no` (rate card); `part_no` (IFS invoices); `product_name`.
- ⚠ Confirm 5: `product_aliases.py` treats `Hynex` and `Hynex_1` as product codes, while the data holds numeric codes and the rate card uses `HYNETFLEX`.

**Qualified activation**: an activation whose recorded commission amount is above zero. It is a recorded classification, not verified eligibility.
- Code: `qualified_activation_count`; **qualification rate** is `qualification_rate_pct`.
- Avoid: "eligible" for qualified.

**Zero-commission record**: an activation record whose commission amount is zero.
- Code: `non_qualified_activation_count`, `get_zero_commission_records`; "all unqualified" is `ALL_UNQUALIFIED`.
- Qualify: not the same as **zero-amount record**, which is an ORSC source record.

**Zero-commission cause**: one of four documented causes. A zero alone establishes none of them. Each needs record-level evidence, otherwise it is "unverified".

| Product word | Code word |
|---|---|
| Product not matched to commission rate card | `USP_SNAPSHOT_MISS` |
| Outside the eligibility window | `OUTSIDE_6_MONTH_WINDOW` (see Eligibility window) |
| Missing partner classification (NULL `account_profile_class`) | `usp_missing` (misleading alias: it is not about the rate card) |
| Known denomination split (Hynex / Hynex_1) | `HYNEX_DENOMINATION_SPLIT` |

**Month-on-month change**: the arithmetic change in recorded commission against the comparison month, broken down by denomination.
- Code: `get_month_on_month_variance`, `delta_ngn`, `delta_pct`.
- Qualify: "variance" (see §11 row 10).

**ORSC**: Ongoing Revenue Service Commission, the recurring programme on devices a partner sold.
- Code: `fbb_comm_orsc`, `get_orsc_summary`.

**ORSC subscription revenue**: the recorded data subscription amount used as the revenue basis for ORSC (`CONTEXT.md`). It does not establish commission payable.
- Code: `data_subscription_amount`. Avoid: ORC, "ORSC payable".

**Subscription commission**: recurring earnings on subscriptions of devices the partner sold. Settled and outstanding subscription commission are defined in `CONTEXT.md`.
- Code: `subscription_commission_ngn`, `subscription_settled_ngn`.
- Avoid: deriving it from revenue or from the activation rate.

**No source records**: no records exist for the stream and month. It does not establish a zero balance (`CONTEXT.md`).
**Zero-amount record**: a source record exists with amount zero (`CONTEXT.md`).
**Unavailable / unknown**: missing evidence. It is never zero. Show it as null or "unavailable".

---

## 4. Settlement, balances and invoices

**Commission owed**: recorded commission for a dealer and reporting month, as shown in Payments.
- Code: `commission_owed`, `recorded_owed`. See ⚠ Confirm 4 under Activation commission.

**Amount settled**: the portion of commission recorded as paid to the dealer.
- Code: `amount_paid`, `recorded_paid`, `subscription_settled_ngn`. Payment status literals use "paid".
- Avoid: "disbursed" or a payment reference. Atlas cannot confirm bank or Oracle AP payments.

**Outstanding commission**: commission owed less amount settled (`CONTEXT.md`).
- Code: `amount_unpaid`, `remaining_amount`.
- Qualify: bare "outstanding" also means an invoice balance. Say **outstanding commission** or **invoice balance**.
- See **Opening outstanding commission** and **Closing outstanding commission** in `CONTEXT.md`.

**Payment status**: where a dealer's commission stands for the month: `FULLY_PAID`, `PARTIALLY_PAID`, `DISPUTED`, `PENDING`. These are simulated labels linked to upstream flags. A status never establishes a root cause.

**Payment coverage**: amount settled divided by commission owed for a period, as a percentage.
- Code: `payment_coverage_pct`, `payment_rate` (per record).
- Qualify: not **data coverage** (§6).

**Payment exception**: a dealer-month payment record that is not `FULLY_PAID`, so it is `DISPUTED`, `PARTIALLY_PAID` or `PENDING`.
- Code: `get_payment_exceptions`, `payment_assurance.py`. The column `exception_flag` holds the linked upstream flag, not the payment exception.
- Qualify: see **Exception** (§6). ARCHITECTURE.md §3 also says "payment-coverage exceptions": this is not a separate term.

**Disputed**: a payment status linked in the simulation to an upstream flag.
- Qualify: ⚠ Confirm 6: a dealer's actual dispute and the dispute response letter (`dispute_responder.py`) are different from the `DISPUTED` status.

**Dealer payment statement**: owed, paid and outstanding for one dealer and month, with the audit trails behind them.
- Code: `dealer_statement.py`, `/dealers/{dealer_id}/statement`, `DealerStatementModal`.
- Qualify: "statement" alone (§11 row 3).

**Commission account statement**: opening outstanding commission, earnings, settlements and closing outstanding commission in the Partner Commission Account.
- Code: `backend/sales/statements.py`, `linked_commission_statements.json`.
- ⚠ Confirm 7: this and the dealer payment statement are separate documents.

**Partner Commission Account**: `CONTEXT.md`. Avoid "Receivable account" without saying whose receivable.

**Partner sales invoice**, **Simulated invoice**, **Invoice collection**: `CONTEXT.md`. They are what a partner owes MTN, and never change commission.
- **Invoice balance**: the unpaid part of a partner sales invoice. Code: invoice status `Unpaid`, `Partially paid`, `Paid` (in `backend/sales/simulation.py`).
- Avoid: netting an invoice balance against outstanding commission. The two are never netted.

---

## 5. Inventory

**Inventory**: the workspace that compares a dealer's activations with its recorded purchases per product. It is not a stock balance and holds no stock levels.
- Avoid: "stock", "stock balance", "shrinkage", "loss", "overselling" in product copy.

**Recorded purchases**: devices a dealer bought from MTN according to deduplicated IFS invoice lines.
- Code: `total_units_purchased`, `implied_units`, `ifs_invoice_history.csv`. Purchases are not onward sales to customers.

**Inventory gap**: activations less recorded purchases for one dealer, product and month. A positive gap is "excess activations".
- Code: `inventory_gap`, `gap_pct`. **Gap severity**: HIGH from 200%, MEDIUM from 100%, otherwise LOW.

| Product word | Code word (`finding_type`) |
|---|---|
| Observed mismatch: activations exceed recorded purchases | `CONFIRMED_MISMATCH` |
| Invoice coverage gap: activations but no invoice record | `NO_INVOICE_RECORD` |
| Within recorded purchases | `WITHIN_ALLOCATION` |

- Avoid: "evidence gap" (the Overview heading; use invoice coverage gap, ⚠ Confirm 8), "proven loss", and the words fraud, theft, grey market, criminal in any answer (KB §12, binding).

---

## 6. Assurance, audit and evidence

**Assurance**: the backend layer that turns module output into flagged items (`backend/assurance/`). Statuses `PASS`, `FLAG`, `FAIL`, `NOT_IMPLEMENTED`.
- Avoid: "Revenue Assurance" for the layer. Revenue Assurance is a team.

**Finding**: a flagged item that needs a look, with a type, severity and recommended action. It is not a verdict.
- Code: `AssuranceResult.findings`, `finding_type`, "Investigate next", "Explain Findings".
- ⚠ Confirm 9: use **conclusion** for a verdict, never finding.
- Avoid: reading severity as proof of wrongdoing.

**Exception**: **Qualify.** Four uses, each with its own name.
- **Activation exception**: an account flagged in the Activation Exceptions view. Code: `exception_type` = `ALL_UNQUALIFIED`, `HIGH_UNQUALIFIED_RATE`, `UNUSUAL_VOLUME`.
- **Payment exception**: see §4.
- **Linked upstream flag**: the reason attached to a payment record. Code: `exception_flag` (`ALL_UNQUALIFIED`, `HIGH_UNQUALIFIED_RATE`, `CONFIRMED_MISMATCH`).
- Avoid: bare "exception", "coverage exception".

**Audit trail**: the saved, ordered chain of checks behind one claim about one dealer and month, ending in a conclusion with a confidence. A reviewer can challenge each step.
- Code: `VerificationTrail`, `audit.verification_trail`, `/dealers/{dealer_id}/verification`, "saved verification".
- ⚠ Confirm 10: "verification trail" and "audit trail" are the same thing. The slides say six steps; the schema numbers the conclusion as step 7.

**Audit module**: one claim an audit trail can test. Code names are stable keys.

| Product label | Code word | Claim |
|---|---|---|
| Zero-Commission | `zero_commission` | Was the partner paid for zero-commission activity? |
| Inventory Mismatch | `inventory_mismatch` | Do activations exceed invoiced purchases? |
| Payment Reconciliation | `payment_reconciliation` | Was the correct amount paid? |
| Eligibility Window | `eligibility_window` | Are zero-commission records outside the window? |

**Conclusion**: the verdict an audit module reaches, from that module's own vocabulary (`PAID_IN_FULL`, `UNDERPAID`, `POLICY_MET`, `EXCESS_ACTIVATION`, `INSUFFICIENT_DATA` and others). `POLICY_MET` describes the implemented check only and does not confirm the policy.

**Confidence**: `HIGH`, `MEDIUM`, `LOW`: how many caveats survived the checks. It says the recorded checks were clean, not that the business rule is confirmed.

**Evidence**: **Qualify.** Always name the kind.
- **Source records**: the activation, ORSC, invoice or payment rows behind a figure.
- **Saved verification**: a persisted audit trail result.
- **Settlement evidence**: process records about a payment. Code: `settlement_process_evidence.csv`, refs `SET-`.
- **Calculation evidence**: decision records about a commission calculation. Code: `commission_calculation_evidence.csv`, refs `CALC-`.

**Data coverage**: whether source records exist for a stream and month. Missing months are unavailable, not zero.
- Code: `data_coverage.py`, `compile_data_coverage_ticket`. Qualify: not **payment coverage**.

**Sales**: **Qualify.** An ambiguous measure. Dealer purchases, retail sales, activations, subscription revenue and commission are separate measures. "Sales revenue" is a Financial Health income statement line and not retail sales (KB §1).

---

## 7. Atlas

**Atlas**: the AI assistant users talk to, shared across the workspaces. It explains recorded figures from the KB and cites only documented rules.
- Code: `backend/agent/` (conversation loop); `/chat`.
- Avoid: "chatbot", and "agent" in product copy.

**Agent**: the code package behind Atlas. In `AGENTS.md` and Limen docs it means a **coding agent**: say "coding agent" there.

**Tool**: one function Atlas may call, listed in `backend/agent/tools.py`. Tool names are stable keys.

**Knowledge base (KB)**: the documented commission rules. The core is in the system prompt; addenda load through `get_kb_section`.

**Investigation context**: the dealer, month and workspace attached to an Atlas request, separate from the question text (`investigation_context`).

**Phase 1–5**: historical build order in the KB and docstrings, not product words. Avoid them in product copy.

**Workspace**: one of the eight top-level screens: Overview, Commission, Activation, Inventory, Payments, Partner Sales, Financial Health, Audit Trails.
- Code: `VIEWS` in `App.jsx`. The code and docs also say "tab", "view", "panel".

---

## 8. Data modes and not-real data

**Sample data**: the project's way of saying data is not live. Every figure is simulated sample data.
- Code: `USE_SAMPLE_DATA=true`, `data/samples/`, badge "Sample data".
- Product copy: use this word and no other.

**Simulation**: the in-memory Partner Sales state (orders, invoices, collections, logins). **Simulation reset** is in `CONTEXT.md`. Use "simulation" only for this.
- Code: `backend/sales/simulation.py`; **simulated invoice** is in `CONTEXT.md`.

**Payment source**: where payment records come from: `simulated` (default for preview and local) or `apdp`.
- Code: `PAYMENT_SOURCE`; badges "Synthetic payments", "APDP payments".
- ⚠ Confirm 11: the badge says "Synthetic payments" (kept by ADR 0003), which conflicts with "sample data only".

**Synthetic**, **fictional**, **demo**: **Avoid in product copy.** The code, ADRs and `CONTEXT.md` still use them, and code comments keep "fictional" (ADR 0003).
- ⚠ Confirm 12: `CONTEXT.md` still defines **Synthetic demo data**. Align it with this entry when approved. This file does not edit it.

**Live mode**: reading Presto. Not wired.
- Code: `USE_SAMPLE_DATA=false`; `db/connection.py::_run_presto` raises `NotImplementedError`.

---

## 9. Partner Sales and Financial Health

Full definitions are in `CONTEXT.md`. One-line index:

| Term | Meaning |
|---|---|
| Partner login | Demo sign-in tied to exactly one account code |
| Internal login | Demo sign-in shared by Finance and Revenue Assurance |
| Draft order | Unsubmitted order, private to its partner |
| Partner order | Submitted order, `SIM-ORD-` reference, read-only; not an invoice |
| Issued order | Order Finance turned into a simulated invoice; final |
| Rejected order | Order Finance declined with a reason; final |
| Simulation reset | Returns the whole simulation to its starting records |

**Dealer financial health**: the condition of a dealer's whole business, assessed by MTN Finance when considering funding (`CONTEXT.md`). It is not commission or settlement.
- **Financial statements**: Income statement, Cash flow statement, Financial position (month-end). Code: `income`, `cashflow`; the docs also say "balance sheet". Avoid: bare "statement" (§11 row 3).
- **KPI**: one of six indicators with returned status; DSCR is unavailable without contractual repayment evidence. Atlas does not give credit scores, lending thresholds or loan amounts.

---

## 10. Systems and acronyms

| Term | Meaning |
|---|---|
| FBB | Fixed Broadband |
| ORSC | Ongoing Revenue Service Commission |
| IFS | Oracle IFS: source of invoiced sales and purchases |
| AP | Oracle AP: the payment system Atlas cannot see |
| APDP | African Payment Data Platform: payment-data pipeline in `apdp/` |
| TAS | Source of the trade partner master (`tas_augmented_customer_master`); expansion not documented |
| USP | Legacy name for the commission rate card |
| UDDM | The manual upload target for commission output; out of scope |
| IMEI | Device identifier; ORSC joins to IFS on the first 14 characters |
| NGN | Nigerian naira; format `NGN X,XXX,XXX.XX` |
| DSCR | Debt service coverage ratio (Financial Health) |

---

## 11. Naming inconsistencies

The existing code and docs use these names for one concept. The canonical term is
recommended; no code is renamed here.

| # | Concept | Names found | Canonical (product) | Note |
|---|---|---|---|---|
| 1 | One account | `distributor_code`, `dealer_id`, `account_code`, `partner_code`, `customer_no` | account code | Layer rule in ARCHITECTURE.md §6 |
| 2 | Reporting month | `mon_period`, `report_month`, `reporting_period` | reporting month | |
| 3 | "Statement" | dealer payment statement; commission account statement; income / cash flow / financial position statements | name the kind | Bare "statement" avoided |
| 4 | Paid vs settled | `amount_paid`, `recorded_paid`, "settled", "settlement" | amount settled | `PAID` literals stay |
| 5 | Unpaid vs outstanding | `amount_unpaid`, `remaining_amount`, "outstanding" | outstanding commission | Invoice side: invoice balance |
| 6 | Commission amount | `commission_rate` (an NGN amount) | commission amount per activation | Not a percentage |
| 7 | Commission rate card | `USP`, `usp_dimension`, `unit_selling_price` | commission rate card | Rewritten in prose |
| 8 | Denomination | `Hynex` / `Hynex_1` (KB, aliases); `HYNETFLEX` / `HYNETFLEX_1` (rate card) | ⚠ Confirm 13 | May name one device two ways |
| 9 | Audit trail | `VerificationTrail`, "saved verification", "audit trail" | audit trail | |
| 10 | "Variance" | month-on-month change; payment variance (owed vs paid, and period comparison); dispute gap | month-on-month change; payment difference | ⚠ Confirm 14 |
| 11 | `PARTIALLY_PAID` | commission payment status; `Partially paid` invoice status | qualify as commission or invoice status | Same word, two domains |
| 12 | Not-real data | sample, synthetic, simulated, fictional, demo | sample data | See §8 |
| 13 | `tbl_dt` | "invoice date from IFS" (KB); snapshot or partition date (queries, rate card) | ⚠ Confirm 15 | |
| 14 | Partner type | `account_profile_class`, `partner_type`, `profile_class` | partner type | |
| 15 | Eligibility | "6-month window"; "180-day invoice-to-activation" | open | Finance decision |

---

## 12. Definitions needing confirmation

| # | Question | Owner |
|---|---|---|
| 1 | Trade partner and dealer are the same grain (one account)? | Maintainer |
| 2 | "Partner type" is the product word for `account_profile_class`? | Maintainer |
| 3 | Statement period always equals one reporting month? | Finance |
| 4 | Is `commission_owed` "recorded" commission or "the authoritative amount MTN owes"? The KB and `CONTEXT.md` read differently. | Finance |
| 5 | Are `Hynex` / `Hynex_1` product codes, denominations, or product-name strings? | Product-master owners |
| 6 | Does the `DISPUTED` status mean an actual dispute, or a simulation label only? | Finance |
| 7 | Dealer payment statement and commission account statement are separate documents? | Maintainer |
| 8 | Rename the Overview "Evidence gap" heading to "Invoice coverage gap"? | Maintainer |
| 9 | "Finding" = a flagged item and never a verdict? | Maintainer |
| 10 | "Verification trail" = "audit trail"? Six steps, or seven with the conclusion? | Maintainer |
| 11 | Keep the "Synthetic payments" badge, or move to "Sample data" (supersedes ADR 0003)? | Maintainer |
| 12 | Update `CONTEXT.md` "Synthetic demo data" to match §8? | Maintainer |
| 13 | Is Hynex the same device as HYNETFLEX? | Product-master owners |
| 14 | Split "variance" into month-on-month change and payment difference? | Maintainer |
| 15 | What does `tbl_dt` mean in the activation and ORSC tables? | IT Delivery |
| 16 | Eligibility window: which definition applies? (open decision, not a glossary choice) | Finance |

---

## 13. Maintaining this file

- Add a term in the same change that introduces it to the UI, KB, API or schema. Remove it with the last use.
- One entry per product word. A word with a second meaning is split into two qualified terms, never given two senses.
- Write the code words as they appear, in backticks. Do not add rows for generic programming terms.
- Change a definition here and in `CONTEXT.md` or the KB together. `CONTEXT.md` wins on its own terms; the KB wins on commission rules.
- Resolve a ⚠ Confirm by removing the marker and, where the answer is hard to reverse and surprising, recording an ADR.
