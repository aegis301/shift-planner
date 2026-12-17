# Planungsbereich: Oberfläche, Tastatur & Dashboard

[English version](../en/07-workbench-overview.md) · [Übersicht & Rollen](./index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

Der **Planungsbereich** ist die Desktop-Oberfläche für **Administratoren** und **Planer** (`/`, `/planning`, `/hours` sowie die Verwaltungsseiten unter `/organization/*`). Er ist für Bildschirme ab `1440 px` entworfen und ab `1024 px` voll nutzbar.

## Dashboard (`/`)

Das **Dashboard** (`/`) zeigt je nach Berechtigung die Tabs **Administration** (`admin`) und **Planung** (`planner`). Personen mit beiden Rechten wechseln oben zwischen beiden Tabs; reine Teammitglieder landen stattdessen im Mitgliederbereich unter `/my` (Wechsel für Doppelrollen jederzeit über das Kontomenü oben rechts → **Mitgliederbereich**).

- **Jahr & Dienstgruppe:** Oben rechts wählen Sie das **Jahr**. Im Tab **Planung** filtert die **Dienstgruppe** entweder auf **Alle** oder auf eine einzelne zugewiesene Gruppe.
- **Kennzahlen & Diagramme:** Der Planer-Tab fasst Besetzungsquote, offene Slots, bestätigte Rückmeldungen zu Wünschen, den aktuellen Monat nach Dienstart-Kategorien, eine Vorschau der Arbeitslast und die Konfliktübersicht zusammen.
- **Deep-Links:** Die Karten der Planungsmonate und die Schaltfläche **Planung öffnen** springen direkt in `/planning?period=<id>&shiftGroup=<id>`.

![Dashboard im Tab Planung mit Jahreswahl, Dienstgruppen-Filter, Kennzahlen und Diagrammen (Screenshot in englischer Oberfläche)](../assets/workbench-dashboard.png)

*Das **Dashboard** (`/`) im Tab **Planung** (für Administratoren mit sichtbarem Tab-Wechsler zwischen **Administration** und **Planung**). Im Seed-Zustand ist der aktuelle Zielmonat `2026-10` noch unbesetzt (82 offene Slots). Der Screenshot zeigt die englische Oberfläche; die Begriffe entsprechen dem Glossar.*

## Aufbau von `/planning`, Kontextleiste & URL-Links

Oberhalb des eigentlichen Arbeitsbereichs auf `/planning` liegt die **Kontextleiste**:

- **Planungsmonat (`?period=`):** Wechselt den Monat; auch per `[` (vorheriger Monat) und `]` (nächster Monat).
- **Dienstgruppe (`?shiftGroup=`):** Planer wählen eine ihrer zugewiesenen Dienstgruppen; Administratoren können zusätzlich **Alle** auswählen.
- **Planstatus:** Zeigt den Status der gewählten Dienstgruppe (**Entwurf**, **Vorläufig**, **Veröffentlicht**) und öffnet das Statusmenü.
- **Dienstplanansicht (`?rosterView=`):** Schaltet die Spalten des Finalen Dienstplans zwischen **Vorlage** (`template`, Standard), **Tag/Nacht** (`day-night`) und **Variante** (`variant`) um.
- **Versionshinweis & Schreibschutz:** Zeigt die aktuelle Arbeitsversion (z. B. `1.0`) sowie den Hinweis, wenn eine veröffentlichte Dienstgruppe schreibgeschützt ist.

Darunter liegt die Werkzeugleiste mit Aktionen für den Monat (**Export**, **Versionen**, **Dienstplan aus Vorlagen aktualisieren**, **Monatsliste aktualisieren**, **Dienstplan zurücksetzen**, **Dienstplan erzeugen** sowie für Administratoren Monat anlegen/löschen) und dem Umschalter zwischen **Tab-Ansicht** (**Wünsche**, **Finaler Dienstplan**, **Analyse**) und **Gestapelter Ansicht**. Unter **Details** lässt sich die Legende der Tagesstatus aufklappen.

Jede Auswahl steht in der URL (`?period=`, `?shiftGroup=`, `?rosterView=`, `?tab=`, `?slot=`, `?member=`, `?day=`, `?finding=`) und lässt sich direkt als Link teilen oder als Lesezeichen speichern.

## Befehlspalette, Tastenkürzel, Dichte & Seitenleiste

- **Befehlspalette (`Strg/Cmd+K`):** Öffnet **Befehle** zum schnellen Springen zwischen `/planning` und `/hours`, zum Wechseln von Monat, Dienstgruppe, Dienstplanansicht, Person oder Tag sowie für Statuswechsel, Solver, Aktualisieren/Zurücksetzen und Export. Nicht verfügbare Aktionen zeigen direkt den Grund (z. B. „Nur für Administratoren“ oder „Dienstgruppe veröffentlicht“).
- **Tastenkürzel-Hilfe (`?`):** Zeigt alle aktiven Kürzel im Planungsbereich (vollständige Tabelle auch unter [Einstellungen, Tastenkürzel & Fehlerbehebung](./13-settings-and-troubleshooting.md)). Wichtige Navigationskürzel: `g w` (**Wünsche**), `g r` (**Finaler Dienstplan**), `g a` (**Analyse**), `[` / `]` (Monat wechseln), `i` (Detailbereich ein-/ausblenden), `Esc` (Auswahl aufheben).
- **Dichte:** Über das Kontomenü oben rechts wechseln Sie **Dichte** zwischen **Komfortabel** und **Kompakt** (gespeichert im Browser unter `shift-planner-density`).
- **Seitenleiste:** Die Schaltfläche links neben dem App-Namen klappt die Navigation zwischen schmaler Symbolleiste und voller Beschriftung um (gespeichert unter `shift-planner-sidebar-expanded`).

![Geöffnete Befehlspalette auf /planning mit Suche nach Seiten, Monaten, Dienstgruppen und Aktionen (Screenshot in englischer Oberfläche)](../assets/workbench-command-palette.png)

*Die Befehlspalette (**Befehle**, `Strg/Cmd+K`) auf `/planning`.*

## Größenveränderbare Bereiche (`SplitPane`) & Detailbereich

Auf `/planning` teilen sich das Raster und der dauerhafte Detailbereich rechts einen gemeinsamen Rahmen mit verschiebbaren Trennlinien:

- **Tab „Wünsche“:** Wünsche-Raster links + Detailbereich rechts.
- **Tab „Finaler Dienstplan“:** Dienstplan-Raster links + **Arbeitslast diesen Monat** in der Mitte + Detailbereich rechts. Unterhalb von `1280 px` Bildschirmbreite startet die Arbeitslast eingeklappt.
- **Tab „Analyse“:** Der Detailbereich steht rechts neben den Analyse-Karten und zeigt ausgewählte Konflikthinweise.

Die Trennlinien lassen sich per Maus ziehen, per Doppelklick ein- und ausklappen und über die Tastatur steuern (`Pfeiltasten` = `16 px`, `Shift+Pfeiltasten` = `64 px`, `Pos1/Ende` = Minimum/Maximum, `Enter` = Bereich ein- oder ausklappen). Mit `i` blenden Sie den Detailbereich jederzeit ein oder aus. Die gewählten Breiten speichert der Browser je Ansicht in `localStorage`.

## Hinweis auf schmalen Bildschirmen (< 1024 px)

Unterhalb von `1024 px` Breite zeigt der Planungsbereich oben den gelben Hinweis „Dieser Bereich ist für größere Bildschirme gedacht.“ mit zwei Schaltflächen:

- **Zum Mitgliederbereich** (für Konten mit verknüpftem Teammitglied-Profil): wechselt auf die mobil optimierte Ansicht `/my`.
- **Trotzdem weiter:** blendet den Hinweis für die aktuelle Browser-Sitzung aus.
