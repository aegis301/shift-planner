# Teamverwaltung, Verträge & Arbeitszeitregeln

[English version](../en/11-admin-team-and-contracts.md) · [Übersicht & Rollen](./index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

**Administratoren** (`admin`) verwalten Personen, eigene Eigenschaften, Tagesstatus, Verträge, gesetzliche Arbeitszeitregeln, Datenschutz für Diensttätigkeit, Beitrittsanfragen und Organisationseinstellungen unter `/organization/team/*`.

## Teammitglieder & Personalverzeichnis (`/organization/team`)

Der Tab **Teammitglieder** (`/organization/team`; `/organization/users` und `/organization/team/members` leiten hierher weiter) zeigt eine zusammengeführte Zeile je normalisierter E-Mail-Adresse in der Organisation — aus Login-Konto (`User`) und Dienstplan-Profil (`TeamMember`).

- **Verknüpfungsstatus:** Zeigt an, ob Login und Teamprofil verknüpft sind, ob nur ein Teamprofil ohne Login vorliegt, nur ein Login ohne Teamprofil, oder ob ein Teamprofil mit dem Login einer anderen E-Mail-Adresse verknüpft ist (gelb hervorgehoben).
- **Detaildialog je Zeile:** Klicken Sie auf eine Zeile, um das Teamprofil zu bearbeiten (Vorname, Nachname, optionaler **Spitzname** für Planungsmatrizen und Exporte, E-Mail, Aktiv-Status, Vertragsgruppe, allgemeine Hinweise), Rollen zuzuweisen (**Administrator**, **Planer** mit Dienstgruppen-Auswahl oder **Teammitglied**), einen Login zu verknüpfen oder zu trennen, das Passwort einer anderen Person zurückzusetzen (nicht das eigene) oder eine andere Mitgliedschaft aus der Organisation zu entfernen (nicht sich selbst und nicht den einzigen Administrator).
- **Dienstgruppen-Zeiträume (schreibgeschützt):** Die Mitgliedschaftszeiträume einer Person erscheinen im Bearbeitungsdialog schreibgeschützt mit einem Link zu **Dienstgruppen** (`/organization/shifts/groups`), dem einzigen Ort zur Bearbeitung dieser Zeiträume.
- **Teammitglied hinzufügen:** Legt ein neues Teamprofil ohne Dienstgruppen-Auswahl an; die Zuordnung zu Dienstgruppen erfolgt anschließend unter **Dienstgruppen**.

![Personalverzeichnis unter Teammitglieder mit zusammengeführten Zeilen je E-Mail, Verknüpfungsstatus, Rollen und Schaltfläche Teammitglied hinzufügen (Screenshot in englischer Oberfläche)](../assets/admin-staff-directory.png)

*Das Personalverzeichnis **Teammitglieder** (`/organization/team`) mit Login-Konten, Teamprofilen und Verknüpfungsstatus. Der Screenshot zeigt die englische Oberfläche; die Begriffe entsprechen dem Glossar.*

## Beschäftigungszeiträume, Eröffnungssalden & Opt-out-Einwilligungen

Im Detaildialog eines Teammitglieds auf `/organization/team` pflegen Administratoren drei datierte Nachweise für Arbeitszeit und Stundenkonto:

- **Beschäftigungszeiträume:** Nicht überlappende Zeiträume mit dem jeweiligen Stellenanteil in Prozent (z. B. `100 %` oder `75 %`). Sollstunden, anteilige Fairness-Erwartungswerte und das Stundenkonto lesen den am jeweiligen Datum gültigen Stellenanteil. Überlappungen werden abgewiesen.
- **Eröffnungssalden:** Ein Eröffnungseintrag je Teammitglied für den Überstunden-Anfangssaldo (`overtime_minutes`) im laufenden Stundenkonto sowie optionale Fairness-Anfangswerte je Dimension.
- **Opt-out-Einwilligungen:** Unveränderliche datierte Einwilligungen, die die zulässige wöchentliche Höchstarbeitszeit erhöhen (z. B. nach TV-Ärzte). Korrekturen legen einen neuen Eintrag an, ohne die Historie zu überschreiben. Ein Widerruf listet betroffene zukünftige veröffentlichte Planversionen auf, ohne sie umzuschreiben. Verknüpfte Teammitglieder sehen eine schreibgeschützte Übersicht unter `/profile`.

## Eigenschaften (`/organization/team/properties`)

Unter **Eigenschaften** (`/organization/team/properties`) definieren Administratoren organisationsspezifische Felder (z. B. Qualifikationen oder Funktionen), die auch in Dienstart-Regeln verwendet werden können:

- **Definitionen (`/organization/team/properties/definitions`):** Legen Sie Felder vom Typ `number`, `date`, `select`, `multi_select` oder `text` an. Mit **Durch Teammitglied bearbeitbar** (`editable_by_team_member`) dürfen verknüpfte Personen ihren eigenen Wert unter `/profile` pflegen.
- **Werte-Matrix (`/organization/team/properties/values`):** Zeigt und bearbeitet Eigenschaftswerte für alle Teammitglieder in einer Tabelle.

## Tagesstatus (`/organization/team/day-statuses`)

Unter **Tagesstatus** (`/organization/team/day-statuses`) verwalten Administratoren die in der Wünsche-Matrix verfügbaren Status (standardmäßig angelegt mit `Urlaub`, `Forschung`, `Lehre` und `Frei`):

- Jeder Eintrag hat einen stabilen `code`, eine einzelne organisationsweite **Bezeichnung** (wird durch den Sprachumschalter nicht übersetzt), eine **Farbvorlage**, einen Aktiv-Schalter und **Blockiert Dienstplaneinteilung** (`blocks_roster_assignment`).
- Blockierende Status zeigen im Wünsche-Raster eine Blockiermarkierung und lösen `ROSTER_MATRIX_UNAVAILABLE_OVERLAP` aus, wenn ein Dienst diesen Kalendertag überlappt (sofern keine Vorlage dies über `unavailable_overlap_policy` überschreibt).

## Verträge (`/organization/team/contract-groups`)

Unter **Verträge** (`/organization/team/contract-groups`) legen Administratoren **Vertragsgruppen** fest, die die Bewertung von Diensten und Tagesstatus im Stundenkonto und Arbeitszeit-Bericht steuern:

- **Vollzeit-Basis:** Wochenstunden bei `100 %` (z. B. `40,00 h` oder `42,00 h`), Urlaubstage bei `100 %` sowie das reguläre Wochenmuster.
- **Bewertungsregeln je Kategorie:** Für jede Dienstkategorie (`Bereitschaftsdienst`, `Rufdienst`, `Spätdienst`, `Andere`) konfigurieren Sie den Anrechnungsmodus (`duration`, `factor` oder `none`), den Anrechnungsfaktor, den Feiertags-Bonus (Prozentpunkte zusätzlich an gesetzlichen Feiertagen und Klinikfeiertagen), den **gesetzlichen Faktor** sowie ob Einsätze im Rufdienst als Arbeitszeit zählen. Gesetzliche Arbeitszeit (ArbZG) und tarifliche Anrechnung (TV-Ärzte) bleiben dabei immer zwei getrennte Werte.
- **Tagesstatus-Zuordnungen:** Ordnen Tagesstatus im Stundenkonto zu, damit abgeleitete Zeiteinträge Urlaub oder andere Abwesenheiten automatisch anrechnen.

![Vertragsgruppen-Seite mit Standard, TV-Ärzte (TdL) Stufe I, TV-Ärzte (TdL) Stufe II und TdL 42h (Screenshot in englischer Oberfläche)](../assets/admin-contract-groups.png)

*Der Tab **Verträge** (`/organization/team/contract-groups`) mit den Vertragsgruppen der Organisation.*

## Arbeitszeitregeln & Vorlagen (`/organization/team/work-time-rules`)

Unter **Arbeitszeitregeln** (`/organization/team/work-time-rules`) verwalten Administratoren versionierte gesetzliche Regelwerke (`WorkTimeRuleSet`):

- **Vorlagen:** Übernehmen Sie **ArbZG-Grundmodell**, **TV-Ärzte (TdL)** oder **TV-Ärzte (VKA)** als Ausgangspunkt. Beim Übernehmen werden die Regeln in die eigene Organisation kopiert (TdL und VKA legen zusätzlich Vertragsgruppen für Bereitschaftsdienst-Stufen an). Prüfen Sie alle Werte vor dem Einsatz mit Betriebsrat und Rechtsabteilung.
- **Aktives Regelwerk & Versionierung:** Es ist immer genau ein Regelwerk aktiv. Seine Regeln gelten für Dienstplan-Validierung, Einteilungs-Vorprüfung, Arbeitszeit-Bericht und CP-SAT-Solver. Wird ein Regelwerk bearbeitet, das bereits von einer gespeicherten Planversion referenziert wird, entsteht automatisch Version `N+1`, damit ältere Planstände nachvollziehbar bleiben.

![Arbeitszeitregeln-Seite mit den Vorlagen ArbZG-Grundmodell, TV-Ärzte (TdL) und TV-Ärzte (VKA) und Schaltflächen zum Übernehmen (Screenshot in englischer Oberfläche)](../assets/admin-work-time-rules.png)

*Der Tab **Arbeitszeitregeln** (`/organization/team/work-time-rules`) mit übernehmbaren Vorlagen.*

## Datenschutz & Governance für Diensttätigkeit (`/organization/team/duty-activity`)

Unter **Diensttätigkeit** (`/organization/team/duty-activity`) steuern Administratoren Datenschutz und Auswertung für erfasste `call_out`- und `in_duty_activity`-Einträge:

- **Einzelzugriff (`individual_read_roles`):** Standardmäßig sehen Planer und Administratoren nur aggregierte Auslastungswerte und können keine Einzeleinträge von Teammitgliedern lesen (`403`). Die hier freigegebenen Rollen gelten für `/api/v1/duty-activity` sowie alle Lesewege des Stundenkontos.
- **Aufbewahrungs-Bereinigung:** Entfernt abgelaufene Diensttätigkeits-Einträge gemäß der eingestellten Aufbewahrungsfrist.
- **Betriebsrats-Export:** Lädt eine rein aggregierte Auslastungsauswertung mit automatischer Kleingruppen-Unterdrückung herunter.

## Beitrittsanfragen (`/organization/team/requests`)

Unter **Beitrittsanfragen** (`/organization/team/requests`) sehen Administratoren den öffentlichen Organisations-Code und bearbeiten offene Anfragen:

- **Offene Beitrittsanfragen:** Genehmigen Sie eine Bewerbung entweder durch Anlegen und Verknüpfen eines neuen `TeamMember`-Profils oder durch Verknüpfen mit einem bestehenden, unverknüpften Profil (die Rolle wechselt zu `team_member`). Abgelehnte Bewerber können später eine neue Anfrage stellen.

## Organisation & Einladungen (`/organization/team/organization`)

Unter **Organisation** (`/organization/team/organization`) pflegen Administratoren organisationsweite Einstellungen und Mitgliedschafts-Einladungen:

- **Name, Code (`slug`) & Zeitzone:** Zeigt den Organisationscode für den Beitritt und setzt die IANA-**Zeitzone** (Standard `Europe/Berlin`). Alle Dienst-Zeitpunkte, Nachtkennzeichen und Exporte rechnen in dieser Zeitzone; ein 24-Stunden-Dienst über die Herbst-Zeitumstellung zählt als 25 gesetzliche Stunden (im Frühjahr als 23 Stunden).
- **Harte Musterregeln:** Steuert, ob wiederkehrende Planungsmuster von Teammitgliedern als blockierende Regeln (`error`) durchgesetzt werden dürfen.
- **Organisationseinladungen:** Laden Sie bestehende oder neue Konten direkt in die Organisation ein.
- **Fairness-Richtlinie & Solver-Konfiguration:** Werden über API/MCP konfiguriert (`fairness_policy`, Standard-Zielgewichte für den CP-SAT-Solver sowie Obergrenze für das Zeitbudget je Lauf, Standard `120 s`).
- **Organisation löschen:** Löscht die Organisation dauerhaft nach Eingabe des exakten Namens. Die Standard-Organisation (`DEFAULT_ORGANIZATION_ID`) ist vor dem Löschen geschützt.
