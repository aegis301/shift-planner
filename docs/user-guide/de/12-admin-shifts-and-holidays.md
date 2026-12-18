# Dienstgruppen, Dienstarten & Klinikfeiertage

[English version](../en/12-admin-shifts-and-holidays.md) · [Übersicht & Rollen](./index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

**Administratoren** (`admin`) konfigurieren Dienstgruppen, datierte Mitgliedschaftszeiträume, Dienstvorlagen und Varianten, Vorlagen-/Variantenregeln sowie Klinikfeiertage unter `/organization/shifts/*` (`/shift-groups` und `/shift-types` leiten auf die jeweiligen Tabs weiter).

## Dienstgruppen & datierte Mitgliedschaftszeiträume (`/organization/shifts/groups`)

Unter **Dienstgruppen** (`/organization/shifts/groups`) legen Administratoren Dienstgruppen an und verwalten, welche Teammitglieder und Dienstvorlagen zu einer Gruppe gehören:

- **Einziger Ort zur Mitgliedschaftspflege:** Dienstgruppen-Mitgliedschaften werden ausschließlich hier bearbeitet. Jede Person gehört über einen oder mehrere nicht überlappende **datierte Zeiträume** (`start_date` und optionales `end_date`) zu einer Gruppe — ideal für Rotationen. Beim Entfernen wird der aktive Zeitraum beendet, statt Historie zu löschen.
- **Status-Badges:** Jeder Zeitraum zeigt an, ob er aktiv, geplant (beginnt in der Zukunft) oder beendet ist.
- **Monatsliste & Deckung am Dienstdatum:** Beim Anlegen eines Planungsmonats wird die Monatsliste je Dienstgruppe aus den Zeiträumen übernommen, die diesen Monat berühren (aktualisierbar über **Monatsliste aktualisieren** auf `/planning`). Bei jeder Diensteinteilung wird geprüft, dass die Person auf der Monatsliste einer zuständigen Gruppe steht und am **Dienstdatum** einen aktiven Zeitraum besitzt.

![Dienstgruppen-Seite mit Karten für Anaesthesie und Intensiv, Anzahl der Teammitglieder und Dienstvorlagen sowie datierten Zeiträumen (Screenshot in englischer Oberfläche)](../assets/admin-shift-groups.png)

*Der Tab **Dienstgruppen** (`/organization/shifts/groups`) mit den Dienstvorlagen und datierten Mitgliedschaftszeiträumen je Gruppe. Der Screenshot zeigt die englische Oberfläche; die Begriffe entsprechen dem Glossar.*

## Dienstarten & Varianten (`/organization/shifts/types`)

Unter **Dienstarten** (`/organization/shifts/types`) definieren Administratoren **Dienstvorlagen** und ihre **Varianten** und können über die **Monatsvorschau** beispielhaft erzeugte Slots für einen ausgewählten Monat prüfen:

- **Grunddaten einer Vorlage:** Jede Vorlage besitzt ein Kürzel, einen organisationsweiten Namen (wird durch den Sprachumschalter nicht übersetzt), einen Aktiv-Schalter sowie eine Dienstkategorie: **Bereitschaftsdienst**, **Rufdienst**, **Spätdienst** oder **Andere**.
- **Optionale Bewertungs-Überschreibung (`valuation_override`):** Überschreibt die Kategorie-Regel der Vertragsgruppe für diese Vorlage (z. B. um eine bestimmte Bereitschaftsdienst-Stufe direkt an eine Dienstvorlage zu binden).
- **Varianten:** Jede Variante steuert, wann Slots erzeugt werden:
  - Grobe **Start-/End-Tagesklassen** (`any`, `weekday`, `weekend`, `holiday`) oder explizite **Wochentags-Auswahl** (`Mo`–`So`; wenn gesetzt, wird die Tagesklasse auf dieser Seite ignoriert).
  - **Feiertage einschließen (`include_holidays`):** Legt fest, ob ein gesetzlicher Feiertag oder Klinikfeiertag an einem erlaubten Wochentag trotzdem einen Slot erzeugt.
  - **Zeit & Anzahl:** Start- und Endzeit (mit automatischem Übernacht-Versatz `+1`) sowie benötigte Besetzungszahl pro Tag.
- **Vorlage löschen:** Destruktive Aktion mit ausdrücklicher Bestätigung; entfernt Varianten, erzeugte Dienstplan-Slots und deren Einteilungen.

![Dienstarten-Seite mit Dienstvorlage anlegen, Monatsvorschau sowie Karten für Bereitschaft 24h und Rufdienst mit ihren Varianten (Screenshot in englischer Oberfläche)](../assets/admin-shift-types.png)

*Der Tab **Dienstarten** (`/organization/shifts/types`) mit den konfigurierten Dienstvorlagen und ihren Varianten.*

## Regeln an Vorlagen & Varianten

Vorlagen und einzelne Varianten können Regeln speichern, die sowohl von der gemeinsamen Regel-Engine als auch vom CP-SAT-Solver ausgewertet werden. Jede Regel besitzt einen **Schweregrad** (`info`, `warning` oder `error`; `error` blockiert die Einteilung bereits in der Vorprüfung):

- `no_additional_same_day`: Verhindert eine weitere Diensteinteilung derselben Person am selben Tag.
- `min_rest_hours`: Erzwingt eine Mindestruhezeit rund um den Dienst.
- `unavailable_overlap_policy`: Überschreibt die globale Sperrprüfung bei nicht verfügbaren Tagen (`allow`, `warn` oder `block`).
- `max_assignments_per_month`: Begrenzt, wie oft eine Person diese Vorlage/Variante pro Monat übernehmen darf.
- `requires_coupled_shift`: Einseitige Kopplung, die dieselbe Person für eine gewählte Partner-Variante am Datum `slot_date + partner_day_offset` im selben Monat verlangt (für beidseitige Kopplung eine zweite Regel an der Partner-Variante anlegen).
- `team_member_property_requirement`: Logischer Regel-Builder (`all`, `any` und `atom`) über organisationsweite Teammitglied-Eigenschaften (`ROSTER_CONSTRAINT_TEAM_MEMBER_PROPERTIES` bei Abweichung).

## Klinikfeiertage (`/organization/shifts/holidays`)

Unter **Klinikfeiertage** (`/organization/shifts/holidays`) pflegen Administratoren eigene Tage (z. B. Klinik-Fortbildungen oder Kongresse), die zusätzlich zum Feiertagskalender von Nordrhein-Westfalen (NRW) wie gesetzliche Feiertage behandelt werden:

- **Auswirkung auf Planung & Bewertung:** Klinikfeiertage aktivieren Feiertags-Varianten, wenden den Feiertags-Bonus bei abgeleiteten Zeiteinträgen an und zählen als Wochenend-/Feiertagsdienste in Fairness und Arbeitslast.
- **Automatische Aktualisierung bestehender Dienstpläne:** Das Anlegen, Verschieben oder Löschen eines Klinikfeiertags aktualisiert den betroffenen Tag (sowie Vortage, deren Übernacht-Varianten an diesem Tag enden) sofort in bestehenden, noch nicht veröffentlichten Planungsmonaten. Bestehende Einteilungen bleiben erhalten, solange dieselbe Vorlage und Position unter der neuen Variante weiterhin existieren; bereits **veröffentlichte** Dienstgruppen bleiben unverändert.

![Klinikfeiertage-Seite mit Formular zum Hinzufügen und dem Eintrag Fr, 30.10.2026 Klinik-Brückentag (Screenshot in englischer Oberfläche)](../assets/admin-holidays.png)

*Der Tab **Klinikfeiertage** (`/organization/shifts/holidays`) mit einem eingetragenen Klinikfeiertag.*
