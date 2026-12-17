# Workbench: Layout, Keyboard & Dashboard

[Deutsche Version](../de/07-workbench-overview.md) · [Overview & Roles](./index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

The **Workbench** is the desktop interface for **Administrators** and **Planners** (`/`, `/planning`, `/hours`, and the administration pages under `/organization/*`). It is designed at `1440 px` wide and supported down to `1024 px`.

## Dashboard (`/`)

The **Dashboard** (`/`) shows the **Administration** (`admin`) and **Planning** (`planner`) tabs according to your capabilities. Users with both capabilities switch between the two tabs at the top; team-member-only users land in the Member area at `/my` instead (dual-role users can switch at any time via the top-right account menu → **Member area**).

- **Year & Shift group:** Choose the **Year** in the top-right corner. On the **Planning** tab, **Shift group** filters either **All** or a single assigned group.
- **KPIs & charts:** The Planning tab summarizes fill rate, open slots, acknowledged wishes responses, the current month by shift category, a top-workload preview, and a validation summary.
- **Deep links:** The planning-month cards and the **Open planning** button link directly into `/planning?period=<id>&shiftGroup=<id>`.

![Dashboard on the Planning tab with year selector, shift group filter, KPI tiles, and charts (English interface)](../assets/workbench-dashboard.png)

*The **Dashboard** (`/`) on the **Planning** tab (with both **Administration** and **Planning** tabs visible for an administrator). In the seeded state, the target month `2026-10` is still unassigned (82 open slots).*

## Layout of `/planning`, Context Bar & URL Deep Links

Above the main workspace on `/planning` sits the **Context bar**:

- **Planning month (`?period=`):** Switches the month; also reachable with `[` (previous month) and `]` (next month).
- **Shift group (`?shiftGroup=`):** Planners pick one of their assigned shift groups; administrators may also choose **All**.
- **Plan status:** Shows the selected shift group's lifecycle status (**Draft**, **Preliminary**, **Published**) and opens the status menu.
- **Roster view (`?rosterView=`):** Switches the Final roster columns between **Template** (`template`, default), **Day/night** (`day-night`), and **Variant** (`variant`).
- **Version label & read-only notice:** Displays the working version (for example `1.0`) and the notice when a published shift group is read-only.

Below the context bar sits the month toolbar (**Export**, **Versions**, **Refresh roster from templates**, **Refresh month roster**, **Reset roster**, **Generate roster**, plus create/delete month for administrators) and the toggle between **Tabbed view** (**Requests**, **Final roster**, **Analysis**) and **Stacked view**. Expanding **Details** shows the day-status legend.

Every selection is stored in the URL (`?period=`, `?shiftGroup=`, `?rosterView=`, `?tab=`, `?slot=`, `?member=`, `?day=`, `?finding=`) so any workbench view can be bookmarked or shared.

## Command Palette, Keyboard Shortcuts, Density & Sidebar

- **Command palette (`Ctrl/Cmd+K`):** Opens **Commands** to jump between `/planning` and `/hours`, switch month, shift group, roster view, team member, or day, and run lifecycle transitions, solver, refresh/reset, and export. Unavailable actions display their reason inline (for example, admin-only or published shift group).
- **Shortcut help (`?`):** Lists every workbench shortcut (full table also in [Settings, Shortcuts & Troubleshooting](./13-settings-and-troubleshooting.md)). Key navigation shortcuts: `g w` (**Requests**), `g r` (**Final roster**), `g a` (**Analysis**), `[` / `]` (switch month), `i` (toggle inspector), `Esc` (clear selection).
- **Density:** Open the top-right account menu to toggle **Density** between **Comfortable** and **Compact** (persisted in `localStorage` under `shift-planner-density`).
- **Sidebar:** The button next to the app title toggles the left sidebar between an icon rail and full labels (persisted under `shift-planner-sidebar-expanded`).

![Command palette open on /planning showing pages, planning months, and shift group search (English interface)](../assets/workbench-command-palette.png)

*The command palette (**Commands**, `Ctrl/Cmd+K`) on `/planning`.*

## Resizable Panes (`SplitPane`) & Inspector

On `/planning`, the grid and the persistent right-hand inspector share one bordered panel with draggable dividers:

- **Requests tab:** Wishes grid on the left + Inspector on the right.
- **Final roster tab:** Roster grid on the left + **Workload this month** in the middle + Inspector on the right. Below `1280 px` viewport width, the workload pane starts collapsed.
- **Analysis tab:** The Inspector sits beside the analysis cards and displays selected validation findings.

Dividers can be dragged with the mouse, double-clicked to collapse or restore a pane, or moved from the keyboard (`Arrow keys` = `16 px`, `Shift+Arrows` = `64 px`, `Home/End` = minimum/maximum, `Enter` = collapse or restore). Press `i` to toggle the Inspector at any time. Pane widths persist per layout in `localStorage`.

## Narrow-Screen Notice (< 1024 px)

Below `1024 px` wide, the Workbench displays an amber banner at the top (“This area is designed for larger screens.”) with two actions:

- **Open the member area** (shown when your account has a linked team-member profile): navigates to the mobile-first `/my` view.
- **Continue anyway:** dismisses the banner for the current browser session.
