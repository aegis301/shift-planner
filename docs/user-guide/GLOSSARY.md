# Terminology Glossary (DE ↔ EN)

This glossary defines the canonical German and English user-interface terms used across the Shift Planner user guide. Every label matches `packages/i18n/de.json` and `packages/i18n/en.json`.

Organization-defined names (shift group names, shift template names, and day-status labels) are entered once by an administrator and are not translated by the UI language switch.

## Roles & Application Areas

| Concept | German (`de.json`) | English (`en.json`) | Notes |
|---|---|---|---|
| Administrator | Administrator | Administrator | Role `admin`: manages team, contracts, shifts, rules, and planning months |
| Planner | Planer | Planner | Role `planner`: plans existing months within assigned shift groups |
| Team member | Teammitglied | Team member | Role `team_member`: linked to a `TeamMember` profile; uses the Member area |
| Applicant | Bewerber | Applicant | Role `applicant`: awaiting admin approval for a join request |
| Workbench | Planungsbereich | Workbench | Desktop-first area (`/`, `/planning`, `/hours`, `/organization/*`) |
| Member area | Mitgliederbereich | Member area | Mobile-first area (`/my`, `/my-planning`, `/my-hours`, `/profile`) |

## Shifts & Planning

| Concept | German (`de.json`) | English (`en.json`) | Notes |
|---|---|---|---|
| Shift group | Dienstgruppe | Shift group | Dated membership stints per team member; org-defined name |
| Shift type / template | Dienstart / Dienstvorlage | Shift type / Shift template | Nav tab: `Dienstarten` / `Shift types` |
| Duty categories | Bereitschaftsdienst, Rufdienst, Spätdienst, Andere | On-call duty, Stand-by duty, Late duty, Other | Keep German tariff term *Bereitschaftsdienst* parenthetically in EN when explaining ArbZG/TV-Ärzte |
| Day status | Tagesstatus | Day status | Org-defined labels (defaults: Urlaub, Forschung, Lehre, Frei) |
| Wishes tab | Wünsche | Requests *(Workbench)* / Wishes *(Member area)* | `wishesSection` is `Requests` on `/planning`; `memberTabWishes` is `Wishes` on `/my-planning` |
| Final roster | Finaler Dienstplan | Final roster | Grid views: Template (`Vorlage`), Day-Night (`Tag/Nacht`), Variant (`Variante`) |
| Plan lifecycle | Entwurf / Vorläufig / Veröffentlicht | Draft / Preliminary / Published | Stored per planning month **and** shift group |
| Generate roster | Dienstplan erzeugen | Generate roster | Asynchronous CP-SAT solver run; always requires explicit confirmation to apply |
| Analysis | Analyse | Analysis | Contains Conflict summary, Compliance report, Fairness, and Swap queues |
| Conflict summary | Konfliktübersicht | Conflict summary | Inline validation findings (`info`, `warning`, `error`) |

## Compliance, Fairness, Swaps & Hours

| Concept | German (`de.json`) | English (`en.json`) | Notes |
|---|---|---|---|
| Compliance report | Arbeitszeit-Bericht | Compliance report | Dual valuation: statutory working time (ArbZG) vs. tariff credit (TV-Ärzte) |
| Fairness | Fairness | Fairness | Rolling 12-month actual / expected / deviation across configured dimensions |
| Shift swaps | Diensttausch | Shift swaps | Giveaway pool (`open`) and direct 1:1 exchanges (`targeted`) |
| Hours ledger | Stundenkonto / Meine Stunden | Hours ledger / My hours | `/hours` (Workbench) vs. `/my-hours` (Member area) |
| Duty activity | Diensttätigkeit | Duty activity | `call_out` (Rufdienst activation) and `in_duty_activity` (work during Bereitschaftsdienst) |
| Working-time rules | Arbeitszeitregeln | Working-time rules | Presets: `ArbZG-Grundmodell`, `TV-Ärzte (TdL)`, `TV-Ärzte (VKA)` |
| Contract groups | Verträge | Contracts | Under Team management (`/organization/team/contract-groups`) |
| Organization holidays | Klinikfeiertage | Holidays | Under Shift management (`/organization/shifts/holidays`) |
