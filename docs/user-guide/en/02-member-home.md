# Member Home

[Deutsche Version](../de/02-member-home.md) · [Overview & Roles](./index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

Member home (`/my`) is the default landing page for team-member-only users. It brings together your upcoming duties, pending swap actions, and open wishes periods in a mobile-first layout.

## What You See on Member Home

On `/my`, the most important items for your current schedule appear at a glance:

- **Open wishes prompt:** Whenever a planning month in one of your shift groups is in **Draft** status, a card displays “Wishes are still open for YYYY-MM.” and links directly to the **Wishes** tab on `/my-planning`.
- **Open swaps:** When shift-swap requests need your attention (such as open giveaways or direct swap proposals targeting you), a card shows the count and links directly to `/my-planning?tab=shifts`.
- **Upcoming shifts:** Lists your next five assigned duties with date, shift template, and time range in your organization's time zone.
- **My hours:** A direct link at the bottom opens your personal hours ledger (`/my-hours`).

![Member home on a phone with the Upcoming shifts section and the bottom navigation bar](../assets/member-home.png)

*Member home (`/my`) on a phone. The screenshot shows the empty state “No upcoming shifts in the next few weeks,” because the test data has no duties after the current date.*

## Shift-Group Selector

If you belong to only one shift group, it is selected automatically.

If you belong to multiple shift groups, a **Shift group** selector appears at the top of `/my`:

- Pick a specific shift group to filter **Upcoming shifts** and **Open swaps** to that group.
- Leave the selector empty to show entries across all of your shift groups.
- Your selected shift group is carried over via `?shiftGroup=` when you navigate to `/my-planning` or `/my-hours`.

## Navigation in the Member Area

On phones (`375 px`), you move through the Member area using the fixed five-tab bottom navigation bar:

| Tab | Route | Purpose |
|---|---|---|
| **Home** | `/my` | Overview of upcoming shifts, open swaps, and open wishes periods. |
| **Wishes** | `/my-planning` | Enter day statuses, day comments, template wishes, and no-gos. |
| **Duties** | `/my-planning?tab=roster` | Read the preliminary or published roster for your shift group. |
| **Swaps** | `/my-planning?tab=shifts` | Own shifts, duty activity logging, and the shift-swap marketplace. |
| **Profile** | `/profile` | Name, nickname, preferences, custom properties, recurring patterns, and consents. |

You can also open **My hours** (`/my-hours`) from the clock icon in the top header on phones (or from the left sidebar on wider screens). If your account also has planner or administrator capabilities, open the account menu in the top-right corner at any time to switch to the **Workbench**.
