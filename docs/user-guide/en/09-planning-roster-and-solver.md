# Final Roster, Change Sets & Solver

[Deutsche Version](../de/09-planning-roster-and-solver.md) · [Overview & Roles](./index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

The **Final roster** tab on `/planning` (directly reachable via `?tab=roster` or `g r`) is where planners assign team members to the concrete slots generated from shift templates. Above the grid sits the **Conflict summary** for the selected month.

## Roster Views & Workload Pane

Use **Roster view** in the context bar (or `?rosterView=` / Command palette `Ctrl/Cmd+K`) to choose the column layout:

- **Template (`template`, default):** One column per shift template and position; multiple slots on the same day stack vertically inside the cell.
- **Day/night (`day-night`):** Splits a template into separate **Day** and **Night** columns only when that template runs both bands (night = ends on a later local date or starts at or after 14:00 local time).
- **Variant (`variant`):** One dedicated column per template, variant, and position.

Right beside the roster grid sits the resizable **Workload this month** pane showing unassigned shifts, employment percentage, total shifts, and counts per shift category (collapsed by default below `1280 px`; sortable by clicking column headers). As the pane notes, these numbers cover only the selected planning month and are separate from rolling 12-month fairness accounts.

![Final roster tab on /planning with SplitPane showing roster grid, Workload this month, and Slot Inspector on the right (English interface)](../assets/planning-roster-grid.png)

*The **Final roster** tab (`/planning?tab=roster`) in the three-part `SplitPane`: roster grid on the left, **Workload this month** in the middle, and the **Duty** Inspector on the right.*

## Assigning Duties: Cell Picker & Slot Inspector

You can assign people directly in the grid or from the right-hand Inspector:

- **Inline cell picker:** Click a cell, press `Enter`, or start typing a name to open the combobox. Entries show day-status dots, wish/no-go cues, and conflict hints. Check **Bypass no-go** (`manual_override`) when you intentionally override a template no-go; choose `—` to clear the slot.
- **Slot Inspector:** Clicking a slot (`?slot=<id>`) shows the template, date, variant, day class, and times (in the organization's time zone) plus all candidates grouped into four sections:
  - **Can take this duty** (`ok`) — directly assignable with **Assign**.
  - **Can take it, with warnings** (`warning`) — lists the warnings while keeping **Assign** enabled.
  - **Blocked** (`blocked`) and **Not eligible** (`ineligible`) — display the exact refusal reason next to the person's name (for example not on the period roster, no active shift-group stint on the slot date, blocking day status, no-go, or blocking rule).
  - Next to each name appears the slot-relevant rolling fairness deviation (`Δ`; negative values are below the expected share).
  - Below the candidates, the Inspector shows **This person's day** (day status, comment, and wishes/no-gos of the current assignee), **Assignment history**, and any **Swap requests** referencing that slot.

![Roster cell picker open on /planning showing name search and the Bypass no-go checkbox (English interface)](../assets/planning-roster-picker.png)

*The inline cell picker on an open slot in **Final roster** (`2026-10`, Draft) with name search and **Bypass no-go**.*

## Bulk Edits (Roster Change Sets) & Undo/Redo

Copying, pasting, filling (`Ctrl/Cmd+C`, `Ctrl/Cmd+V`, `Ctrl/Cmd+D`, `Ctrl/Cmd+R`), and clearing a range (`Delete`) write all affected slots as one **roster change set** (`roster_change_sets`):

- The date window is evaluated once against all active rules.
- If any item violates a hard rule (`error`) or an unresolved name is pasted, the set is refused and the Inspector displays **Change refused** with each slot's reason.
- Click **Apply what is legal** (`best_effort`) to commit every legal row in the range and skip only the refused slots.
- **Undo (`Ctrl/Cmd+Z`) & Redo (`Ctrl/Cmd+Y`):** Server-backed revert of the last change set. A slot is reverted only if it still holds the expected assignment; slots edited in the meantime are protected (“This duty changed in the meantime.”).

## Automatic Roster Generation (CP-SAT Solver)

Click the sparkles icon **Generate roster** in the toolbar (or `Ctrl/Cmd+K` → **Generate roster**) to open the solver dialog (disabled when the shift group is **Published**):

1. **Time budget (seconds):** Capped by the organization's ceiling (default `120 s`). A `random_seed` and `num_search_workers = 1` are generated and persisted server-side per run for reproducibility.
2. **Overwrite existing assignments:** When off, already filled slots remain fixed.
3. **Objective weights:** Pre-filled from organization defaults (**Unfilled slots**, **Duty count**, **Fairness**, **Unmet wishes**, **Avoid time windows**) and editable for that run. No-gos are hard constraints and not a weight.
4. **Generate & poll:** The run executes asynchronously (**Queued** → **Running** → **Succeeded** / **Failed** / **Cancelled**) and can be stopped at any time with **Cancel run**.
5. **Inspect & confirm:** Once finished, the dialog (and the **Solver** card on the **Analysis** tab) displays the count of proposed assignments, **Objective breakdown**, any **Unfilled slots** with their **Binding rules**, and **Post-solve checks**. Nothing is written automatically: only after clicking **Apply proposal** and confirming does the solver write one roster change set. Every cell stays editable afterwards.

![Generate roster dialog showing Time budget, Overwrite existing assignments, and Objective weights (English interface)](../assets/planning-solver-dialog.png)

*The **Generate roster** dialog on `/planning` with time budget (120 s ceiling) and CP-SAT objective weights.*

## Refresh from Templates vs. Reset Roster

The toolbar provides two distinct slot-rebuild actions (both disabled when **Published**):

- **Refresh roster from templates** (refresh icon, non-destructive): Adds missing slots from updated shift templates, removes obsolete ones, and updates slot metadata. **Existing assignments on unchanged slots are preserved.**
- **Reset roster** (amber icon, destructive): Regenerates all slots in scope from current templates and **clears all existing assignments**. Requires explicit confirmation.

## Plan Lifecycle & Plan Versions

Planning status is stored per **month and shift group** and changed via **Plan status** in the context bar:

| Status | Meaning |
|---|---|
| **Draft** (`draft`) | Planners edit wishes and roster; team members edit wishes but cannot see the Final roster yet. |
| **Preliminary** (`preliminary`) | Team members can read the Final roster, still edit wishes, and open shift swaps. First transition defaults to version `0.1`. |
| **Published** (`published`) | Read-only lock on wishes and roster (except approved shift swaps). First transition defaults to version `1.0`. To edit again, reopen to **Preliminary** from the status menu (optionally checking **Major update (e.g. 2.0)**). |

Next to the status badge in the toolbar sits version management:

- **Save version** (available in **Preliminary**): Saves an immutable snapshot of both roster and wishes with major/minor version and an optional note.
- **Versions:** Opens the version history drawer. Each saved version can be inspected read-only (**View version** / **Back to current plan**) or exported directly.

![Versions history drawer open on /planning showing saved snapshots v1.0 Published and v0.1 Preliminary (English interface)](../assets/planning-status-versions.png)

*The **Versions** drawer on `/planning` (`2026-09`, Published) listing immutable plan snapshots (`v0.1` Preliminary, `v1.0` Published).*

## Roster Exports (CSV, Excel, PDF)

Open **Export** in the toolbar (or `Ctrl/Cmd+K` → **Export**) to download the Final roster:

- **Roster CSV export:** Available in every planning status.
- **Roster Excel export (`.xlsx`)** and **Roster PDF export (`.pdf`):** Available once the selected shift group is **Preliminary** or **Published** (with color-coded team members and headers).
