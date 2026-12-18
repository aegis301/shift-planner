# Team Management, Contracts & Working-Time Rules

[Deutsche Version](../de/11-admin-team-and-contracts.md) · [Overview & Roles](./index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

**Administrators** (`admin`) manage people, custom properties, day statuses, contract groups, statutory working-time rules, duty-activity privacy, join requests, and organization settings under `/organization/team/*`.

## Staff Directory (`/organization/team`)

The **Team members** tab (`/organization/team`; `/organization/users` and `/organization/team/members` redirect here) shows one merged row per normalized email address in the organization, combining login accounts (`User`) and roster profiles (`TeamMember`).

- **Link status:** Shows whether an email has a linked login and team profile, is **Team profile only, no login**, **Login only, no team profile**, or **Team profile linked to another email's login** (highlighted in amber).
- **Row detail modal:** Click any row to edit the team profile (first name, last name, optional **nickname** used in planning matrices and exports, email, active status, contract group, general notes), assign a role (**Administrator**, **Planner** with assigned shift groups, or **Team member**), link or unlink a login, reset another user's password (not your own), or remove another membership from the organization (cannot remove yourself or demote/remove the sole administrator).
- **Shift-group stints (read-only):** A person's shift-group membership periods are displayed read-only inside the member editor with a link to **Shift groups** (`/organization/shifts/groups`), which is the single place where membership stints are edited.
- **Add team member:** Creates a new roster profile without shift-group checkboxes; assign shift-group stints afterwards under **Shift groups**.

![Staff directory under Team members showing merged rows per email, link statuses, roles, and Add team member button (English interface)](../assets/admin-staff-directory.png)

*The **Team members** staff directory (`/organization/team`) showing login accounts, team profiles, and link statuses.*

## Employment Periods, Opening Balances & Opt-Out Consents

Inside a team member's detail modal on `/organization/team`, administrators maintain three dated compliance and hours records:

- **Employment periods:** Non-overlapping dated ranges storing each person's employment percentage (for example `100 %` or `75 %`). All contract targets, pro-rated fairness expectations, and hours-ledger calculations read the active percentage on each date. Overlapping ranges are rejected.
- **Opening balances:** One opening record per team member storing `overtime_minutes` (carried into the running hours ledger) and optional opening fairness balances per dimension.
- **Opt-out consents:** Immutable dated opt-out records that raise a person's applicable weekly working-time cap (for example under TV-Ärzte). Corrections create a new record rather than overwriting history. Revoking a consent lists affected future published plan versions without rewriting them. Linked members see a read-only summary of their consent on `/profile`.

## Custom Properties (`/organization/team/properties`)

Use **Properties** (`/organization/team/properties`) to define organization-specific attributes (for example qualifications or roles) that can also be referenced in shift-template constraints:

- **Definitions (`/organization/team/properties/definitions`):** Create `number`, `date`, `select`, `multi_select`, or `text` fields. Enable **Editable by team member** (`editable_by_team_member`) to allow linked members to update their own value on `/profile`.
- **Values matrix (`/organization/team/properties/values`):** View and edit property values across all team members in one table.

## Day Status Definitions (`/organization/team/day-statuses`)

Under **Day status** (`/organization/team/day-statuses`), administrators configure the statuses available in the wishes matrix (seeded by default with `Urlaub`, `Forschung`, `Lehre`, and `Frei`):

- Each definition has a stable `code`, a single organization-defined **label** (not translated by the UI language switch), a **color preset**, an active toggle, and **Blocks roster assignment** (`blocks_roster_assignment`).
- Blocking statuses add a block mark in the wishes grid and trigger `ROSTER_MATRIX_UNAVAILABLE_OVERLAP` when a shift overlaps that calendar day (unless overridden by a template's `unavailable_overlap_policy`).

## Contract Groups (`/organization/team/contract-groups`)

Under **Contracts** (`/organization/team/contract-groups`), administrators define **Contract groups** that control how duties and day statuses are valued in the hours ledger and compliance report:

- **Full-time baseline:** Weekly hours at `100 %` (for example `40.00 h` or `42.00 h`), vacation days at `100 %`, and the regular weekly work pattern.
- **Category valuation rules:** Per duty category (`On-call duty` / *Bereitschaftsdienst*, `Stand-by duty` / *Rufdienst*, `Late duty` / *Spätdienst*, `Other`), configure tariff credit mode (`duration`, `factor`, or `none`), credit factor, holiday credit bonus (percentage points added on public and organization holidays), **statutory factor**, and whether call-outs count as work. Statutory working time (ArbZG) and tariff credit (TV-Ärzte) always remain two separate numbers.
- **Day-status mappings:** Map day statuses to ledger entries so derived time entries credit vacation or other absences automatically.

![Contract groups page listing Standard, TV-Ärzte (TdL) Stufe I, TV-Ärzte (TdL) Stufe II, and TdL 42h (English interface)](../assets/admin-contract-groups.png)

*The **Contracts** tab (`/organization/team/contract-groups`) listing the organization's contract groups.*

## Working-Time Rules & Presets (`/organization/team/work-time-rules`)

Under **Working-time rules** (`/organization/team/work-time-rules`), administrators manage versioned statutory rule sets (`WorkTimeRuleSet`):

- **Presets:** Adopt **ArbZG-Grundmodell**, **TV-Ärzte (TdL)**, or **TV-Ärzte (VKA)** as a starting point. Adopting a preset copies its rules into your organization (TdL and VKA also seed Bereitschaftsdienst-Stufe contract groups); review all values with legal counsel and the works council before use.
- **Active rule set & versioning:** Only one rule set is active at a time. Its rules evaluate during roster validation, assignment preflight, the Compliance report, and the CP-SAT solver. Editing a rule set already referenced by a saved plan version automatically creates version `N+1` so historical plan snapshots remain auditable.

![Working-time rules page showing the ArbZG-Grundmodell, TV-Ärzte (TdL), and TV-Ärzte (VKA) presets with Adopt buttons (English interface)](../assets/admin-work-time-rules.png)

*The **Working-time rules** tab (`/organization/team/work-time-rules`) with adoptable presets.*

## Duty Activity Privacy & Governance (`/organization/team/duty-activity`)

Under **Duty activity** (`/organization/team/duty-activity`), administrators configure privacy and governance for logged `call_out` and `in_duty_activity` episodes:

- **Individual read access (`individual_read_roles`):** By default, planners and administrators see only aggregated utilization figures and cannot read individual member episodes (`403`). Granting individual read roles here controls access across `/api/v1/duty-activity` and all hours-ledger read paths.
- **Retention purge:** Remove expired duty-activity episodes according to the configured retention period.
- **Works-council export:** Download an aggregate-only utilization export with automatic small-group suppression.

## Join Requests (`/organization/team/requests`)

Under **Join requests** (`/organization/team/requests`), administrators view the public organization code and manage incoming requests:

- **Pending join requests:** Approve an applicant either by creating a new `TeamMember` profile and linking it, or by linking the applicant's login to an existing unlinked `TeamMember` profile (their role becomes `team_member`). You can also reject a request; the applicant can submit a new request afterwards.

## Organization & Invites (`/organization/team/organization`)

Under **Organization** (`/organization/team/organization`), administrators manage organization-wide settings and membership invites:

- **Name, code (`slug`), and time zone:** View the organization code used when joining and set the IANA **time zone** (default `Europe/Berlin`). Roster slot instants, night flags, and exports convert through this zone; a 24 h wall-clock duty spanning the autumn daylight-saving change counts as 25 statutory hours (and 23 hours in spring).
- **Hard pattern rules:** Configure whether recurring member planning patterns may be enforced as blocking (`error`) rules.
- **Organization invites:** Send admin membership invites to add existing or new accounts directly to the organization.
- **Fairness policy & solver configuration:** Configured via API/MCP (`fairness_policy`, default CP-SAT objective weights, and per-run time-budget ceiling, default `120 s`).
- **Delete organization:** Permanently deletes the organization after typing its exact name as confirmation. The default organization (`DEFAULT_ORGANIZATION_ID`) is protected from deletion.
