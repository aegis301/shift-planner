# Shift Planner — Übersicht & Rollen

[English version](../en/index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

Shift Planner ist ein Dienstplanungs-Werkzeug für medizinische Teams. Es verbindet monatliche Wunsch- und Dienstplan-Matrizen mit gesetzlichen Arbeitszeitregeln (ArbZG und TV-Ärzte), rollierender 12-Monats-Fairness, automatischer Planerzeugung (CP-SAT-Solver), Diensttausch und einem getrennten Stundenkonto.

## Rollen und Berechtigungen

Jede Person meldet sich mit einer globalen E-Mail-Adresse (`Account`) an und kann Mitglied in einer oder mehreren Organisationen sein. Innerhalb einer Organisation bestimmt die Rolle den Zugriff:

| Rolle | Typische Aufgaben | Typische Startseite |
|---|---|---|
| **Administrator** (`admin`) | Verwaltet Teammitglieder, Verträge, Beschäftigungszeiträume, Arbeitszeitregeln, Dienstgruppen, Dienstarten, Klinikfeiertage sowie das Anlegen und Löschen von Planungsmonaten. | `/` (Dashboard) |
| **Planer** (`planner`) | Plant bestehende Monate innerhalb der zugewiesenen Dienstgruppen: Wünsche-Matrix, Finaler Dienstplan, Statuswechsel (`Entwurf` → `Vorläufig` → `Veröffentlicht`), Solver, Analyse, Fairness, Arbeitszeit-Bericht, Diensttausch-Freigabe und Stundenkonto. | `/` oder `/planning` |
| **Teammitglied** (`team_member`) | Trägt eigene Wünsche, No-Gos und Tagesstatus ein, liest vorläufige und veröffentlichte Dienstpläne, bietet oder übernimmt Dienste im Diensttausch, erfasst Diensttätigkeit und sieht das eigene Stundenkonto. | `/my` |
| **Bewerber** (`applicant`) | Hat eine Beitrittsanfrage für eine Organisation gestellt und wartet auf die Freigabe durch einen Administrator. | `/pending-onboarding` |

Eine Person kann mehrere Fähigkeiten gleichzeitig besitzen — zum Beispiel ein **Planer** oder **Administrator**, dessen Login zusätzlich mit einem Teammitglied-Profil verknüpft ist. In diesem Fall stehen sowohl der **Planungsbereich** als auch der **Mitgliederbereich** zur Verfügung.

## Planungsbereich vs. Mitgliederbereich

Shift Planner trennt die Oberfläche bewusst nach Arbeitsweise:

- **Planungsbereich (Desktop-first):** Entwickelt für Bildschirme ab `1440 px` (nutzbar ab `1024 px`). Bietet kompakte Matrizen, größenveränderbare Bereiche, einen dauerhaften Inspektor rechts sowie Tastatursteuerung und Befehlspalette (`Strg/Cmd+K`). Umfasst `/`, `/planning`, `/hours` und `/organization/*`.
- **Mitgliederbereich (Mobile-first):** Entwickelt für Smartphones ab `375 px` mit großer Touch-Bedienung und unterer Navigationsleiste. Umfasst `/my`, `/my-planning`, `/my-hours` und `/profile`.
- **Gemeinsame Seiten:** Anmeldung (`/login`), Registrierung (`/register`), Onboarding (`/onboarding`) und Einstellungen (`/settings`) funktionieren auf allen Bildschirmgrößen.

Wenn Ihr Konto sowohl Planungs- als auch Teammitglied-Rechte hat, wechseln Sie jederzeit über das Kontomenü oben rechts zwischen **Planungsbereich** und **Mitgliederbereich**.

![Planungsbereich: Wünsche-Raster eines Planungsmonats mit Inspektor rechts (Screenshot in englischer Oberfläche)](../assets/workbench-planning-wishes.png)

*Der Planungsbereich am Desktop: das Wünsche-Raster des Monats (Tage als Zeilen, je eine Spalte pro Teammitglied) mit dem Inspektor rechts. Der Screenshot zeigt die englische Oberfläche; die Begriffe entsprechen dem Glossar.*

![Mitgliederbereich auf dem Smartphone mit den nächsten Diensten und der unteren Navigation](../assets/member-home.png)

*Der Mitgliederbereich auf dem Smartphone: Startseite mit den nächsten Diensten und der unteren Navigationsleiste. Der Screenshot zeigt die englische Oberfläche.*

## Aufbau dieses Handbuchs

Dieses Handbuch wird schrittweise um die folgenden Kapitel erweitert:

1. **[Konto, Anmeldung & Onboarding](./01-getting-started.md):** Anmeldung, Registrierung, Onboarding, Wartestatus, Einladungen vs. Beitrittsanfragen und mehrere Organisationen.
2. **Mitgliederbereich:**
   - [Mitglieder-Startseite](./02-member-home.md) (`/my`)
   - [Wünsche, Dienstplan & Kalender-Export](./03-member-wishes-and-roster.md) (`/my-planning`)
   - [Diensttausch & Dienstabgabe](./04-member-swaps.md) (`/my-planning?tab=shifts`)
   - [Diensttätigkeit & Meine Stunden](./05-member-duty-activity-and-hours.md) (`/my-planning`, `/my-hours`)
   - [Mein Profil & Wiederkehrende Muster](./06-member-profile.md) (`/profile`)
3. **Planungsbereich:**
   - [Planungsbereich: Oberfläche, Tastatur & Dashboard](./07-workbench-overview.md) (`/`, `/planning`)
   - [Wünsche-Matrix planen](./08-planning-wishes-matrix.md) (`/planning`, Tab „Wünsche“)
   - [Finaler Dienstplan, Änderungssätze & Solver](./09-planning-roster-and-solver.md) (`/planning`, Tab „Finaler Dienstplan“)
   - [Analyse, Compliance, Fairness, Tausch & Stundenkonto](./10-planning-analysis-swaps-and-hours.md) (`/planning`, Tab „Analyse“, `/hours`)
4. **Administration:**
   - [Teamverwaltung, Verträge & Arbeitszeitregeln](./11-admin-team-and-contracts.md) (`/organization/team/*`)
   - [Dienstgruppen, Dienstarten & Klinikfeiertage](./12-admin-shifts-and-holidays.md) (`/organization/shifts/*`)
5. **[Einstellungen, Tastenkürzel & Fehlerbehebung](./13-settings-and-troubleshooting.md):** Sprache, Organisationen, angemeldete Geräte, Passwortwechsel, Kontolöschung, Tastenkürzel-Referenz und häufige Fragen.
