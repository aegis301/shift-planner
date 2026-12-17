# Duty Activity & My Hours

[Deutsche Version](../de/05-member-duty-activity-and-hours.md) · [Overview & Roles](./index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

This chapter explains how to record duty activity during stand-by duty or on-call duty (*Bereitschaftsdienst*), and how to read your personal hours ledger under **My hours** (`/my-hours`).

## Acknowledge the Purpose Before the First Entry

Before you can record duty activity for the first time, you must acknowledge the **Duty activity purpose**.

- You can read it on **My profile** (`/profile`) in the **Duty activity purpose** section. The live banner on `/my-planning` also points to it.
- Click **I acknowledge the purpose**. Recording is unlocked after that. Until then, the first entry is blocked.

## Recording Duty Activity

Shift Planner distinguishes two kinds of duty activity, depending on the category of the duty:

- **Call-out (`call_out`):** For duties in the **Stand-by duty** (*Rufdienst*) category. A call-out counts toward **statutory working time (ArbZG)** and can interrupt rest periods.
- **In-duty activity (`in_duty_activity`):** For duties in the **On-call duty** (*Bereitschaftsdienst*) category. It documents utilization during the duty but adds no extra statutory time, because the on-call duty already counts in full.

You can record duty activity in two ways:

1. **Live timer:** While a duty is running, the **Duty running** banner on `/my-planning` offers the recording. “One tap starts recording, one tap stops it. No required fields.”
2. **Retrospective entry:** On the **My shifts** tab (`/my-planning?tab=shifts`), each duty has a card with **Started at** and **Ended at** fields and the **Save activity** button. The card also shows the time already recorded, its share of the duty, and the utilization band.

An entry must fall within the duty's time span and may not overlap another episode of the same duty.

![Retrospective entry cards on the My shifts tab on a phone (English interface)](../assets/member-duty-activity.png)

*Retrospective duty-activity entry on `/my-planning?tab=shifts`. The screenshot shows the English interface with seeded test data.*

## My Hours Ledger (`/my-hours`)

Under **My hours**, you see your hours for the selected planning month.

### Statutory and Credited Are Separate Columns

Shift Planner tracks **two separate values** for each duty and never adds them into one figure:

- **Statutory (ArbZG):** The real elapsed duty time under the Working Time Act. A 24-hour on-call duty counts in full: 25 hours across the autumn clock change, 23 hours across the spring change.
- **Credited (TV-Ärzte):** The tariff credit for your contract group, for example 60 % for on-call duty at Stufe I, plus any holiday credit bonus.

The page help summarizes it: “Statutory work time and tariff credit are two separate columns. They are never added into one figure.”

### Summary Cards

- **Opening balance:** The starting overtime balance, recorded by your organization's administrators.
- **Contract target:** Derived from your dated employment percentage and your contract group's weekly pattern.
- **Running account:** “Opening overtime plus credited minutes that count toward the contract, minus the contract target. Statutory minutes are not included.”
- **Statutory** and **Credited:** The month's totals for the two separate values.

Your individual duty-activity episodes appear on `/my-hours` only for you. Planners and administrators see aggregate utilization by default, unless an explicit access policy grants individual read access.

![Hours ledger under My hours on a phone with opening balance, contract target, statutory, and credited (English interface)](../assets/member-hours.png)

*The hours ledger under `/my-hours`. Statutory and credited are shown as separate values.*
