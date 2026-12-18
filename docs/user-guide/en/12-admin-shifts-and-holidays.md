# Shift Groups, Shift Types & Organization Holidays

[Deutsche Version](../de/12-admin-shifts-and-holidays.md) · [Overview & Roles](./index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

**Administrators** (`admin`) configure shift groups, dated membership stints, shift templates and variants, template/variant constraints, and organization holidays under `/organization/shifts/*` (`/shift-groups` and `/shift-types` redirect to the corresponding tabs).

## Shift Groups & Dated Membership Stints (`/organization/shifts/groups`)

Under **Shift groups** (`/organization/shifts/groups`), administrators create shift groups and manage which team members and shift templates belong to each group:

- **Single membership editor:** Shift groups are the only place where team-member group memberships are edited. Each person belongs to a group through one or more non-overlapping **dated stints** (`start_date` and optional `end_date`), enabling rotation tracking. Removing someone end-dates their active stint rather than erasing history.
- **Status badges:** Each stint displays whether it is active, planned (starts in the future), or ended.
- **Period roster snapshots & slot-date coverage:** When a planning month is created, its per-group roster is snapshotted from stints overlapping that month (and can be refreshed via **Refresh month roster** on `/planning`). Assigning a slot checks that the team member is on a covering group's period roster and has an active stint on the **slot date**.

![Shift groups page showing Anaesthesie and Intensiv cards with team member counts, template counts, and dated membership stints (English interface)](../assets/admin-shift-groups.png)

*The **Shift groups** tab (`/organization/shifts/groups`) listing each group's templates and dated membership stints.*

## Shift Templates & Variants (`/organization/shifts/types`)

Under **Shift types** (`/organization/shifts/types`), administrators define **Shift templates** and their **Variants**, plus open **Monthly preview** to inspect generated slot examples for a chosen month:

- **Template basics:** Each template has a code, an organization-defined name (not translated by the UI language switch), an active toggle, and a duty category: **On-call duty** (*Bereitschaftsdienst*), **Stand-by duty** (*Rufdienst*), **Late duty** (*Spätdienst*), or **Other** (*Andere*).
- **Optional valuation override (`valuation_override`):** Overrides the member's contract-group category rule for this template (for example, to attach a specific *Bereitschaftsdienst*-Stufe directly to a shift template).
- **Variants:** Each variant controls when slots are generated:
  - Coarse **start/end day classes** (`any`, `weekday`, `weekend`, `holiday`) or explicit **weekday allowlists** (`Mon`–`Sun`; when set, day-class matching on that side is ignored).
  - **Include holidays (`include_holidays`):** Controls whether a public or organization holiday falling on an allowed weekday still generates a slot.
  - **Time & count:** Start and end wall-clock time (with inferred overnight `+1` day offset) and required slot count per day.
- **Deleting a template:** Destructive action behind explicit confirmation; removes the template's variants, generated roster slots, and assignments tied to those slots.

![Shift templates page showing Create shift templates, Monthly preview, and cards for Bereitschaft 24h and Rufdienst with their variants (English interface)](../assets/admin-shift-types.png)

*The **Shift types** tab (`/organization/shifts/types`) showing configured shift templates and their variants.*

## Template & Variant Constraints

Templates and individual variants can store constraints evaluated by the shared rule engine and the CP-SAT solver. Each constraint has a **severity** (`info`, `warning`, or `error`; `error` blocks assignment in preflight):

- `no_additional_same_day`: Prevents assigning the same person to another shift on the same day.
- `min_rest_hours`: Enforces a minimum rest interval around the shift.
- `unavailable_overlap_policy`: Overrides the global unavailable-day overlap check (`allow`, `warn`, or `block`).
- `max_assignments_per_month`: Limits how many times one person may hold this template/variant in a month.
- `requires_coupled_shift`: Unidirectional coupling requiring the same person to hold a chosen partner variant on `slot_date + partner_day_offset` within the same month (add a second rule on the partner variant for bidirectional coupling).
- `team_member_property_requirement`: Boolean rule builder (`all`, `any`, and `atom` nodes) over organization custom properties (`ROSTER_CONSTRAINT_TEAM_MEMBER_PROPERTIES` on mismatch).

## Organization Holidays (`/organization/shifts/holidays`)

Under **Holidays** (`/organization/shifts/holidays`), administrators add organization-specific dates (for example clinic-wide training days or congresses) that are treated like public holidays on top of the North Rhine-Westphalia (NRW) calendar:

- **Effect on planning & valuation:** Organization holidays trigger holiday shift variants, apply the holiday credit bonus in derived time entries, and count as weekend/holiday duties in fairness and workload accounts.
- **Automatic roster replanning:** Adding, editing, or deleting an organization holiday immediately updates the affected date (and preceding days whose overnight variants end on it) across existing unpublished planning months. Existing assignments are preserved whenever the same template and position still exist under the new variant; shift groups that are already **Published** in a month are left unchanged.

![Organization holidays page showing the add-holiday form and the seeded entry Fri, 30/10/2026 Klinik-Brückentag (English interface)](../assets/admin-holidays.png)

*The **Holidays** tab (`/organization/shifts/holidays`) with an organization holiday configured.*
