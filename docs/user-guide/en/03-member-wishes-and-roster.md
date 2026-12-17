# Wishes, Roster & Calendar Export

[Deutsche Version](../de/03-member-wishes-and-roster.md) · [Overview & Roles](./index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

Under **My planning** (`/my-planning`), you submit your monthly wishes, read your shift group's roster, and export your duties as an `.ics` file or subscribable calendar feed.

Start by choosing the **Planning period** and **Shift group** at the top. Below them, switch between the three tabs: **Requests** (Wishes), **Final roster**, and **My shifts**.

## Entering Wishes (Wishes Tab)

On the **Wishes** tab, you see your own column for every day of the selected month along with the legend of your organization's **Day statuses** (by default, for example, *Urlaub*, *Forschung*, *Lehre*, *Frei*).

- **Day status and day comment:** Tap any day to open the day editor. Pick a day status and optionally add a comment for the planners. A status that blocks roster assignment prevents scheduling on every calendar day a shift overlaps.
- **Fill a date range:** Use the interval bar above the tabs to apply a day status across a continuous start-to-end date range in one step.
- **Monthly note:** In addition to day comments, you can record a summary note for the whole month.
- **Template wishes and no-gos:** For every shift template that generates a slot on that date, you can set a **Wish** or a **No-go**. When a template runs both a day and a night shift on that date (starting at or after `14:00` local time, or overnight), pick the **Day** or **Night** band. Choosing **No-go for every shift** marks all templates running that day as no-go at once.

![Member My planning screen on the Wishes tab on a phone](../assets/member-wishes.png)

*The **Wishes** tab on `/my-planning`.*

![Open day editor sheet for setting day status, comment, and template wishes or no-gos](../assets/member-wishes-day-sheet.png)

*The day editor for a single date, showing day status, comment, and wish/no-go selection.*

## When Wishes Are Editable

Editability follows the planning status of the selected shift group in that month:

| Plan status | Wishes & notes | Final roster |
|---|---|---|
| **Draft** | Editable | Not visible yet |
| **Preliminary** | Editable (feedback open) | Read-only |
| **Published** | Read-only | Read-only |

Once your shift group's plan is **Published**, your entries remain visible but can no longer be edited.

## Reading the Roster (Final Roster Tab)

On the **Final roster** tab (`/my-planning?tab=roster`), you see the full roster for your shift group once it reaches **Preliminary** or **Published** status.

- Your own assigned duties are highlighted so you can spot them immediately.
- While the plan is still in **Draft**, a notice explains that the roster is not visible yet.
- From any of your own duty cells, you can directly offer that shift for a swap when swaps are open (see [Shift Swaps & Giveaways](./04-member-swaps.md)).

![Final roster tab in the Member area with own duties highlighted](../assets/member-roster.png)

*The **Final roster** tab (`/my-planning?tab=roster`) in Preliminary or Published status.*

## Own Shifts and Calendar Export

The **My shifts** tab (`/my-planning?tab=shifts`) lists your upcoming and past duties for the year, duty-activity logging, and the shift-swap marketplace.

Tap the download icon next to the shift-group selector to open the **Export** dialog:

- Shift Planner generates a personal calendar token for your profile (`/api/v1/me/calendar.ics?token=...`).
- Tap **All my shifts (.ics)** to download your visible duties as an `.ics` file or subscribe to the URL in your calendar app.
- The calendar feed contains only shift template names and start/end times.

![My shifts tab with the download button for personal calendar export](../assets/member-my-shifts-ics.png)

*The **My shifts** tab (`/my-planning?tab=shifts`) and the calendar export dialog.*
