# Shift Planner — Overview & Roles

[Deutsche Version](../de/index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

Shift Planner is a shift-planning tool for healthcare teams. It combines monthly wishes and roster matrices with statutory working-time rules (ArbZG and TV-Ärzte), rolling 12-month fairness accounts, automatic roster generation (CP-SAT solver), shift swaps, and a dual-valuation hours ledger.

## Roles and Capabilities

Every person signs in with a global email account (`Account`) and can hold memberships in one or more organizations. Within an organization, your role determines what you can do:

| Role | Typical responsibilities | Default landing page |
|---|---|---|
| **Administrator** (`admin`) | Manages team members, contracts, employment periods, working-time rules, shift groups, shift types, organization holidays, and creating or deleting planning months. | `/` (Dashboard) |
| **Planner** (`planner`) | Plans existing months within assigned shift groups: Requests matrix, Final roster, plan lifecycle (`Draft` → `Preliminary` → `Published`), solver, Analysis, Fairness, Compliance report, swap approvals, and Hours ledger. | `/` or `/planning` |
| **Team member** (`team_member`) | Submits wishes, no-gos, and day statuses, reads preliminary and published rosters, offers or claims shift swaps, logs duty activity, and reviews personal hours. | `/my` |
| **Applicant** (`applicant`) | Has requested to join an existing organization and is waiting for an administrator to approve the join request. | `/pending-onboarding` |

One person can hold overlapping capabilities — for example, a **Planner** or **Administrator** whose login is also linked to a team-member profile. That user has access to both the **Workbench** and the **Member area**.

## Workbench vs. Member Area

Shift Planner separates its interface by workflow rather than squeezing every screen into one responsive layout:

- **Workbench (desktop-first):** Designed at `1440 px` wide and supported down to `1024 px`. Provides compact grids, resizable panes, a persistent right-hand inspector, keyboard navigation, and a command palette (`Ctrl/Cmd+K`). Covers `/`, `/planning`, `/hours`, and `/organization/*`.
- **Member area (mobile-first):** Designed at `375 px` wide with touch-friendly controls and a bottom navigation bar. Covers `/my`, `/my-planning`, `/my-hours`, and `/profile`.
- **Shared pages:** Sign-in (`/login`), registration (`/register`), onboarding (`/onboarding`), and settings (`/settings`) work at every screen width.

If your account has both planning and team-member capabilities, open the account menu in the top-right corner at any time to switch between **Workbench** and **Member area**.

![Workbench wishes grid for a planning month, with the Requests tab and the inspector on the right](../assets/workbench-planning-wishes.png)

*The Workbench on a desktop: the month's Requests grid (day rows, one column per team member) with the inspector on the right.*

![Member home on a phone, showing upcoming shifts and the bottom navigation](../assets/member-home.png)

*The Member area on a phone: the home screen with upcoming shifts and the bottom navigation bar.*

## Guide Structure

This guide is organized into five parts that are being added incrementally:

1. **[Account, Sign-In & Onboarding](./01-getting-started.md):** Sign-in, registration, onboarding, applicant waiting state, invites vs. join requests, and multi-organization accounts.
2. **Member Area:**
   - [Member Home](./02-member-home.md) (`/my`)
   - [Wishes, Roster & Calendar Export](./03-member-wishes-and-roster.md) (`/my-planning`)
   - [Shift Swaps & Giveaways](./04-member-swaps.md) (`/my-planning?tab=shifts`)
   - [Duty Activity & My Hours](./05-member-duty-activity-and-hours.md) (`/my-planning`, `/my-hours`)
   - [My Profile & Recurring Patterns](./06-member-profile.md) (`/profile`)
3. **Planner Workbench:**
   - [Workbench: Layout, Keyboard & Dashboard](./07-workbench-overview.md) (`/`, `/planning`)
   - [Planning the Wishes Matrix](./08-planning-wishes-matrix.md) (`/planning`, Requests tab)
   - [Final Roster, Change Sets & Solver](./09-planning-roster-and-solver.md) (`/planning`, Final roster tab)
   - [Analysis, Compliance, Fairness, Swaps & Hours Ledger](./10-planning-analysis-swaps-and-hours.md) (`/planning`, Analysis tab, `/hours`)
4. **Administration:**
   - [Team Management, Contracts & Working-Time Rules](./11-admin-team-and-contracts.md) (`/organization/team/*`)
   - [Shift Groups, Shift Types & Organization Holidays](./12-admin-shifts-and-holidays.md) (`/organization/shifts/*`)
5. **[Settings, Shortcuts & Troubleshooting](./13-settings-and-troubleshooting.md):** Language, organizations, signed-in devices, password change, account deletion, keyboard shortcut reference, and FAQ.
