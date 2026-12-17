# Analysis, Compliance, Fairness, Swaps & Hours Ledger

[Deutsche Version](../de/10-planning-analysis-swaps-and-hours.md) · [Overview & Roles](./index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

The **Analysis** tab on `/planning` (`?tab=analysis` or `g a`) and the **Hours ledger** (`/hours`) combine rule validation, the compliance report, rolling fairness accounts, shift swap approvals, and time entries.

## Conflict Summary & Validation

The **Conflict summary** appears on both the **Final roster** tab and the **Analysis** tab. Clicking any finding opens its rule code, message, and a jump link to the team member in the right-hand Inspector (`?finding=...`).

Validation always evaluates a **date window** across month boundaries, so rest periods, coupled shifts, and consecutive weekends detect conflicts spanning the previous month. Findings carry three severities:

- **Info (`info`):** Non-blocking hints such as `avoid_time_window`.
- **Warning (`warning`):** Allows assignment while flagging risks — for example consecutive calendar weekends (`ROSTER_CONSECUTIVE_WEEKENDS`), duplicate duties on the same day, or soft template/working-time rules.
- **Error (`error`):** Blocks saving the assignment — for example overlapping a blocking day status (`ROSTER_MATRIX_UNAVAILABLE_OVERLAP`), a template no-go without manual override, a missing coupled partner shift, unmet team-member property requirements, or hard ArbZG/TV-Ärzte rules (daily maximum, minimum rest, weekly average, maximum on-call duties).

## Compliance Report

The **Compliance report** card on the **Analysis** tab evaluates every member in scope against the **active working-time rule-set version** (for example `Rule set TV-Ärzte (TdL) version 1`):

- **Statutory** vs. **Tariff credit:** Both minute totals are shown side by side and are never collapsed into one number (for example a 24-hour *Bereitschaftsdienst* counts `1,440 min` toward statutory working time and `864 min` toward Stufe I tariff credit).
- **Weekly average / cap:** Rolling weekly average against the applicable cap and its source (**Base cap** or **Opt-out** including tier).
- **Consecutive days**, **Duties** (counts only categories configured on the rule set, defaulting to on-call duties / *Bereitschaftsdienst*), **Documentation** (recorded vs. above-threshold days), and **Rest** (including **Compensation pending**).
- **Exports:** **Download XLSX** and **Download PDF** export the report with the active rule-set version and generation timestamp printed on the document.

![Compliance report on the Analysis tab showing separate Statutory and Tariff credit columns and XLSX/PDF export buttons (English interface)](../assets/planning-analysis-compliance.png)

*The **Compliance report** (`/planning?tab=analysis`, `2026-09`) evaluated with `Rule set TV-Ärzte (TdL) version 1` and **Download XLSX** / **Download PDF** exports.*

## Rolling 12-Month Fairness Accounts

The **Fairness** card shows per-member figures across each configured dimension (**Duties**, **Weekend / holiday**, **Night**, **Statutory hours**) over the rolling window (default **12 months**, for example `2025-11 – 2026-10`):

- **Actual:** Completed duties or statutory hours (including opening fairness balances).
- **Expected:** Pro-rated share summed per month from employment percentage, contract-group weekly hours, and presence on that month's period roster (new joiners are measured only for months they were on the roster).
- **Deviation:** `Actual − Expected`. Positive values (amber) are above the expected share; negative values (teal) are below. Every column header is sortable.

![Rolling 12-month Fairness accounts on the Analysis tab showing Actual, Expected, and Deviation per dimension (English interface)](../assets/planning-analysis-fairness.png)

*The **Fairness** card (`/planning?tab=analysis`, `2026-10`) over the rolling 12-month window `2025-11 – 2026-10`.*

## Planner Shift Swap Management (Shift Exchange)

The **Shift exchange** card on the **Analysis** tab requires a selected month and shift group. Planners whose account is also linked to a team member see a shortcut link **Offer or claim duties in My planning.** The desk has two lists:

- **Open and unanswered:** Lists open giveaways (**Open**) and unanswered direct proposals (**Proposed**), ordered by soonest duty first, with urgency badges (**Urgent**, **Soon**, **This week**, **Later**), duty proximity, and request age. Planners can remove stale offers via **Withdraw**.
- **Swap approvals:** Lists claimed or accepted requests with **Before** → **After** summaries for **Offered duty** and (when present) **Return duty**, plus any attached **Warnings**. Clicking **Approve and apply** (or **Apply**) updates the roster immediately — even on **Published** shift groups, automatically snapshotting a new plan version (`swap_apply`). **Reject** declines the request.

![Shift exchange desk on the Analysis tab showing Open and unanswered giveaways and Swap approvals (English interface)](../assets/planning-analysis-swaps.png)

*The **Shift exchange** desk (`/planning?tab=analysis`, `2026-09`) showing an open giveaway under **Open and unanswered** and an accepted direct exchange under **Swap approvals**.*

## Planner & Admin Hours Ledger (`/hours`)

The **Hours ledger** (`/hours`) displays the monthly time account for the selected **Planning month**, **Shift group** (required for planners; administrators may also choose **All**), and **Team member**:

- **Summary tiles:** **Opening balance**, **Contract target**, **Statutory**, **Credited**, **Running account** (`Opening balance + credited minutes counting toward contract − contract target`; statutory minutes are excluded), and **Absences** (including vacation days used and left).
- **Entries table & corrections:** Lists entries with date, kind, source (**Roster**, **Day status**, **Manual**), and separate **Statutory** and **Credited** columns. Roster and day-status entries are derived automatically from planning data. Click **Correct** to adjust minutes or comment on a row; the original derived value remains visible underneath.
- **Derived vs effective:** Lists every row where a manual correction diverges from its derived snapshot.
- **Add manual entry:** Adds extra work or absence entries that are never overwritten by later derivations.
- **Duty-activity privacy:** Individual duty-activity episodes (**Call-out** / **In-duty activity**) are hidden from planners and administrators by default unless the organization's duty-activity access policy grants individual read access; their minutes are still included in the totals.

![Hours ledger on /hours showing team member selector, summary KPI cards, and right-hand Inspector (English interface)](../assets/workbench-hours-ledger.png)

*The **Hours ledger** (`/hours`, `2026-09`) showing separate **Statutory** and **Credited** totals, **Running account**, and the right-hand Inspector.*
