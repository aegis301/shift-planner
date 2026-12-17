# Wishes, Roster & Calendar Export

[Deutsche Version](../de/03-member-wishes-and-roster.md) · [Overview & Roles](./index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

Under **My planning** (`/my-planning`), you enter your wishes for a planning month, read your shift group's roster, and export your duties as a calendar file.

At the top, choose the **Planning month** and the **Shift group**. Below them are three tabs: **Requests** (labelled *Wünsche* in German), **Final roster**, and **My shifts**. On phones, the bottom navigation bar reaches the same areas; there the first area is called **Wishes**.

## Entering Wishes (Requests Tab)

The tab starts with the legend of your organization's **Day status** labels (examples: Urlaub, Forschung, Lehre, Frei). Below it is the **Day status for date range** section, followed by one card per day with the date and an **Edit day** button.

- **Filling a date range:** In **Day status for date range**, choose **From** and **To**, a **Day status**, and an optional **Comment**. The day status applies to every day from start through end. A confirmation appears before existing day statuses are overwritten.
- **Editing a single day:** Tap **Edit day**. In the **Edit day** sheet, set the day status, set wishes or no-gos for the shift types of that day, and add a comment if needed.
- **Day feedback:** Under each date is a **Day feedback** box for notes to the planners.
- **Monthly comment:** Above the matrix, **Monthly comment** is for notes about the whole month.

If a shift type runs both a day shift and a night shift on that date (starting at or after 14:00 local time, or overnight), set your wish or no-go for the specific band. Shift types that generate no slot on that date cannot be selected.

![Requests tab on a phone with the day status legend and the Day status for date range section (English interface)](../assets/member-wishes.png)

*The **Requests** tab on `/my-planning` (labelled *Wishes* in the bottom navigation).*

![Edit day sheet open with day status, comment, and wish or no-go selection (English interface)](../assets/member-wishes-day-sheet.png)

*The **Edit day** sheet for one date, with day status, comment, and wish/no-go selection.*

## When Wishes Are Editable

Editability follows the planning status of the selected shift group in that month:

| Plan status | Wishes & notes | Final roster |
|---|---|---|
| **Draft** | Editable | Not visible yet |
| **Preliminary** | Editable | Read-only |
| **Published** | Read-only | Read-only |

Once your shift group's plan is **Published**, your entries remain visible but can no longer be changed. Only a planner can reopen the month to **Preliminary**, which makes them editable again.

## Reading the Roster (Final Roster Tab)

The **Final roster** tab shows the roster of your shift group once the month is **Preliminary** or **Published**. Your own assignments are outlined in green.

In **Draft**, the tab shows the notice “The final roster appears once the month is preliminary or published.” instead.

From one of your own duty cells, choose **Offer swap** when swaps are open. Details are in [Shift Swaps & Giveaways](./04-member-swaps.md).

![Final roster tab on a phone with the member's own assignment outlined in green (English interface)](../assets/member-roster.png)

*The **Final roster** tab (`/my-planning?tab=roster`). Your own assignment has a green outline.*

## My Shifts and Calendar Export

The **My shifts** tab (`/my-planning?tab=shifts`) shows your upcoming and past duties, duty-activity logging (see [Duty Activity & My Hours](./05-member-duty-activity-and-hours.md)), and the swap marketplace (see [Shift Swaps & Giveaways](./04-member-swaps.md)).

Use the download icon next to the shift group to open the **Export** dialog, which contains **All my shifts (.ics)**:

- The link lists only your duties.
- Each time you open the dialog, a new link is created, and older links stop working.
- The calendar shows only shift type names and times.

![My shifts tab with the Export dialog open and the All my shifts (.ics) download button (English interface)](../assets/member-my-shifts-ics.png)

*The **Export** dialog on the **My shifts** tab (`/my-planning?tab=shifts`).*
