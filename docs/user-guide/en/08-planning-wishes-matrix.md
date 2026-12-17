# Planning the Wishes Matrix

[Deutsche Version](../de/08-planning-wishes-matrix.md) · [Overview & Roles](./index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

The **Requests** tab on `/planning` brings together all day statuses, comments, monthly notes, and shift wishes or no-gos for the selected shift group in one shared grid: **days as rows**, **team members as columns**.

## Reading the Wishes Grid

- **Day-status fill:** Every cell with a day status is filled with that status's color (dark text on the light preset). Statuses that block roster assignment (`blocks_roster_assignment`) also show a **Block** badge.
- **Wish and no-go chips:** Template wishes and no-gos appear as filled chips directly inside the cell. When a shift type runs both a day and a night shift on the same date, wishes target the selected band.
- **Column headers:** Show the planning display name (nickname when set, otherwise last name), employment percentage, filled-days count (for example `100% · 4/31`), and a marker for notes or an acknowledged response.
- **Read-only lock:** Once the shift group is **Published**, or while viewing a saved plan version, the grid is read-only and the reason is shown in the context bar.

![Requests tab on /planning with color-filled wishes grid, open day-status combobox, and right-hand Inspector (English interface)](../assets/planning-wishes-grid.png)

*The **Requests** grid on `/planning` with the inline **Day status** combobox open and the right-hand Inspector showing the selected day.*

## Period Roster vs. Live Membership & Refresh

Each planning month stores its own **period roster** per shift group (`planning_period_shift_group_members`). When a month is created, it is seeded from the shift-group membership stints overlapping that calendar month, so later team rotations never alter past months automatically.

When membership in an unpublished shift group changes, click **Refresh month roster** (people icon) in the toolbar:

1. The **Update people in this month** dialog previews everyone under **Add** and **Remove**.
2. If removing someone would delete existing wishes, intents, notes, or duties, the preview lists the exact counts that will be dropped.
3. Changes are applied only after you click **Confirm**. Assignments on shared templates stay in place if the person remains on another covering (or published) shift group's period roster, and derived hours for removed members are reconciled in the same transaction.

**Refresh month roster** is disabled when the shift group is **Published**.

![Update people in this month dialog opened from Refresh month roster (English interface)](../assets/planning-wishes-roster-refresh.png)

*The **Update people in this month** dialog comparing the month's period roster against current shift-group membership.*

## Keyboard Editing, Ranges & Undo/Redo

The Wishes grid supports full spreadsheet-style keyboard editing:

- **Navigate & select:** `Arrow keys` move the active cell, `Shift+Arrows` extend a range, `Shift+Space` selects the row, `Ctrl/Cmd+Space` selects the column, and `Ctrl/Cmd+A` selects the whole grid.
- **Set & clear day status:** Typing or pressing `Enter` opens the inline **Day status** combobox; `Delete` clears the selected range.
- **Date ranges & copy/paste:** To fill a multi-day range (such as a vacation week), select the cells and use `Ctrl/Cmd+D` (**Fill down**), `Ctrl/Cmd+R` (**Fill right**), or `Ctrl/Cmd+C` / `Ctrl/Cmd+V` (**Copy/Paste range**). Unlike `/my-planning`, `/planning` does not render a separate date-range interval form — multi-day fills happen directly on the grid as a single bulk write.
- **Undo & redo:** `Ctrl/Cmd+Z` and `Ctrl/Cmd+Y` undo and redo edits on the client. Each write sends the last seen timestamp (`expected_updated_at`); if someone else modified a cell in the meantime, it is skipped instead of overwritten and reported with “X changed cells were skipped.”

## Inspector for Day Status, Wishes & Monthly Notes

Clicking a cell opens that day and team member in the right-hand Inspector (also deep-linkable via `?day=...&member=...`):

- **Day status:** Displays the current day status together with the timestamp and source of the last change (for example manual or recurring pattern).
- **Comment:** Editable day comment (saved on blur; requires a day status on that cell).
- **Wish per shift:** Provides the one-click **No-go for every shift** button (or **Lift the no-go for every shift**) plus per-template selectors (**No wish**, **Wish**, **No-go**) for every shift type that actually runs on that date. Templates with both day and night slots show separate **Day** and **Night** rows.
- **This month:** Lists all comments and wishes for that team member across the month; clicking an entry jumps to that date.
- **Planning preferences, Monthly comment & Response:** At the bottom of the Inspector, edit the member's profile-wide **Planning preferences**, the shift-group **Monthly comment**, and the **Response** checkbox (marks that the member has responded to the wish request — this rate also feeds the Dashboard). Click **Save** to persist.

## Exporting Wishes as CSV

Open **Export** in the toolbar (or via the command palette `Ctrl/Cmd+K` → **Export**) and choose **Requests CSV export**. The file contains the day statuses for the selected shift group (administrators may omit the shift-group filter to export the entire organization).
