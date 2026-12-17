# Duty Activity & My Hours

[Deutsche Version](../de/05-member-duty-activity-and-hours.md) · [Overview & Roles](./index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

Here you log actual activations during stand-by duties or active work during on-call duties (*Bereitschaftsdienst*), and review your personal hours ledger under **My hours** (`/my-hours`).

## Purpose Acknowledgement Before First Capture

Before you can record a duty-activity episode for the first time, you must acknowledge your organization's **Duty activity purpose** statement.

- You can read and acknowledge it on **My profile** (`/profile`) in the **Duty activity purpose** section, or directly inside the live banner on `/my-planning`.
- Tap **I acknowledge the purpose** once. After that, capture is enabled.

## Recording Duty Activity (Live Timer and Retrospective)

Shift Planner distinguishes two kinds of duty activity based on the shift template's category:

- **Call-out (`call_out`):** Used for **Stand-by duty** (*Rufdienst*). Every logged call-out counts toward **statutory working time (ArbZG)** and can interrupt rest periods.
- **In-duty activity (`in_duty_activity`):** Used for **On-call duty** (*Bereitschaftsdienst*). Documents actual utilization during the shift without adding extra statutory time (an on-call duty already counts 100% toward statutory working time).

You can capture episodes in two ways:

1. **One-tap live timer:** While an assigned shift is running, the live banner on `/my-planning` lets you start and stop an episode with a single tap.
2. **Retrospective entry:** On the **My shifts** tab (`/my-planning?tab=shifts`), open the duty-activity list below your shifts to enter a start time, end time (within the shift bounds, non-overlapping), and optional notes, and to view the shift's utilization band.

![Duty activity section on the My shifts tab on a phone](../assets/member-duty-activity.png)

*Duty activity logging on `/my-planning?tab=shifts` with retrospective entry and utilization display.*

## My Hours Ledger (`/my-hours`)

Under **My hours** (`/my-hours`), you review your monthly hours ledger for the selected planning period.

### Statutory Working Time vs. Tariff Credit

Shift Planner tracks **two independent numbers** for every duty and never collapses them into one:

- **Statutory working time (ArbZG):** The real elapsed duration under working-time law. A 24-hour *Bereitschaftsdienst* counts `100%` (and `25 h` across the autumn DST change or `23 h` across the spring change).
- **Tariff credit (TV-Ärzte):** The time credited toward your contract according to your contract group (for example, `60%` for *Bereitschaftsdienst* Stufe I, plus any holiday credit bonus).

### Reading the Ledger

- **Opening balance:** Carried-over overtime balance configured for your profile.
- **Contract target:** Calculated from your dated employment percentage (`EmploymentPeriod`) and your contract group's regular week pattern.
- **Running balance:** Opening balance plus credited minutes that count toward the contract, minus the contract target.
- **Privacy guarantee:** Your individual duty-activity episodes are visible to you on `/my-hours`. Planners and administrators see only aggregate utilization by default unless an explicit access policy grants individual read access.

![Personal hours ledger on My hours showing statutory working time and tariff credit separately](../assets/member-hours.png)

*Your personal hours ledger on `/my-hours`, keeping statutory working time (ArbZG) and tariff credit (TV-Ärzte) separate.*
