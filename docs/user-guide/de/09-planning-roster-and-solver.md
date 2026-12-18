# Finaler Dienstplan, Änderungssätze & Solver

[English version](../en/09-planning-roster-and-solver.md) · [Übersicht & Rollen](./index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

Der Tab **Finaler Dienstplan** auf `/planning` (direkt erreichbar über `?tab=roster` oder `g r`) dient der konkreten Besetzung der aus den Dienstarten erzeugten Slots. Oberhalb des Rasters steht die **Konfliktübersicht** für den gewählten Monat.

## Dienstplanansichten & Arbeitslast-Bereich

Über **Dienstplanansicht** in der Kontextleiste (oder `?rosterView=` bzw. Befehlspalette `Strg/Cmd+K`) wählen Sie die Spaltenaufteilung:

- **Vorlage (`template`, Standard):** Eine Spalte je Dienstart und Position; mehrere Slots desselben Tages stapeln sich vertikal in der Zelle.
- **Tag/Nacht (`day-night`):** Trennt eine Dienstart nur dann in getrennte Spalten für **Tag** und **Nacht**, wenn sie am selben Tag beide Bänder erzeugt (Nacht = Ende an einem späteren lokalen Datum oder Beginn ab 14:00 Uhr Ortszeit).
- **Variante (`variant`):** Eine eigene Spalte je Dienstart, Variante und Position.

Direkt neben dem Raster liegt der größenveränderbare Bereich **Arbeitslast diesen Monat** mit unbesetzten Diensten, Beschäftigungsgrad, Gesamtdiensten und Zählungen je Kategorie (auf Bildschirmen unter `1280 px` standardmäßig eingeklappt; sortierbar per Klick auf die Spaltenköpfe). Beachten Sie den Hinweis im Bereich: Diese Zahlen gelten nur für den ausgewählten Monat und sind getrennt von den rollierenden 12-Monats-Fairness-Werten zu betrachten.

![Tab Finaler Dienstplan auf /planning mit SplitPane aus Dienstplan-Raster, Arbeitslast diesen Monat und Dienst-Inspektor rechts (Screenshot in englischer Oberfläche)](../assets/planning-roster-grid.png)

*Der Tab **Finaler Dienstplan** (`/planning?tab=roster`) im dreiteiligen `SplitPane`: Dienstplan-Raster links, **Arbeitslast diesen Monat** in der Mitte und der Detailbereich (**Dienst**) rechts. Der Screenshot zeigt die englische Oberfläche; die Begriffe entsprechen dem Glossar.*

## Dienste zuweisen: Auswahlmenü & Detailbereich

Sie weisen Personen entweder direkt im Raster oder über den rechten Detailbereich zu:

- **Auswahlmenü in der Zelle:** Klicken Sie auf eine Zelle oder drücken Sie `Enter` (oder tippen Sie einen Namen), um das Auswahlmenü zu öffnen. Jeder Eintrag zeigt Status-Hinweise, Wunsch/No-Go und Konflikthinweise. Mit der Option **No-Go übersteuern** (`manual_override`) lassen sich bei Bedarf gezielt No-Go-Hinweise umgehen; `—` leert den Slot.
- **Detailbereich (Slot-Inspektor):** Ein Klick auf einen Slot (`?slot=<id>`) zeigt Dienstart, Datum, Variante, Tagesklasse und Zeiten (in der Zeitzone der Organisation) sowie alle Kandidaten in vier Gruppen:
  - **Kann den Dienst übernehmen** (`ok`) — direkt mit **Zuweisen** besetzbar.
  - **Kann übernehmen, mit Hinweisen** (`warning`) — zeigt die jeweiligen Warnungen, bleibt aber zuweisbar.
  - **Blockiert** (`blocked`) und **Nicht zulässig** (`ineligible`) — nennen direkt neben dem Namen den konkreten Ablehnungsgrund (z. B. fehlende Monatsliste, fehlende Dienstgruppen-Abdeckung am Dienstdatum, Sperr-Tagesstatus, No-Go oder blockierende Regel).
  - Rechts neben jedem Namen steht die slot-relevante rollierende Fairness-Abweichung (`Δ`, negative Werte liegen unter dem Soll).
  - Darunter zeigt der Detailbereich **Tag dieser Person** (Tagesstatus, Kommentar und Wünsche/No-Gos der aktuell zugewiesenen Person), die **Zuweisungshistorie** und eventuelle **Tauschanfragen** für diesen Slot.

![Geöffnetes Auswahlmenü in einer Dienstplan-Zelle auf /planning mit Namenssuche und Option No-Go übersteuern (Screenshot in englischer Oberfläche)](../assets/planning-roster-picker.png)

*Das Inline-Auswahlmenü einer offenen Zelle im **Finalen Dienstplan** (`2026-10`, Entwurf) mit Namensfilter und der Option **No-Go übersteuern**.*

## Sammeländerungen (Änderungssätze) & Rückgängig/Wiederholen

Kopieren, Einfügen, Ausfüllen (`Strg/Cmd+C`, `Strg/Cmd+V`, `Strg/Cmd+D`, `Strg/Cmd+R`) und Bereich-Leeren (`Entf`) schreiben alle betroffenen Zellen als einen gemeinsamen **Änderungssatz** (`roster_change_sets`):

- Die gesamte Datumsperiode wird einmalig gegen alle Regeln geprüft.
- Verletzt eine einzelne Zelle eine harte Regel (`error`) oder ist ein Name unbekannt, wird der Satz zunächst abgelehnt und der Detailbereich zeigt **Änderung abgelehnt** mit dem Grund je Slot.
- Mit **Nur das Zulässige übernehmen** (`best_effort`) schreiben Sie alle regelkonformen Zellen des Bereichs und überspringen nur die abgelehnten.
- **Rückgängig (`Strg/Cmd+Z`) & Wiederholen (`Strg/Cmd+Y`):** Servergestützte Rücknahme des letzten Änderungssatzes. Ein Slot wird nur zurückgesetzt, solange er noch denselben Stand trägt; zwischenzeitlich geänderte Zellen bleiben geschützt („Der Dienst wurde inzwischen geändert.“).

## Automatische Planerzeugung (CP-SAT-Solver)

Über das Funken-Symbol **Dienstplan erzeugen** in der Werkzeugleiste (oder `Strg/Cmd+K` → **Dienstplan erzeugen**) öffnen Sie den Solver-Dialog (bei veröffentlichten Dienstgruppen gesperrt):

1. **Zeitbudget (Sekunden):** Begrenzt durch die Organisations-Obergrenze (Standard `120 s`). Der Zufalls-Seed (`random_seed`) und `num_search_workers = 1` werden pro Lauf automatisch serverseitig erzeugt und für reproduzierbare Ergebnisse gespeichert.
2. **Bestehende Zuweisungen überschreiben:** Ist das Häkchen aus, bleiben bereits besetzte Zellen fest fixiert.
3. **Zielgewichte:** Standardmäßig mit den Organisations-Gewichten vorbelegt (**Unbesetzte Slots**, **Dienstanzahl**, **Fairness**, **Unerfüllte Wünsche**, **Zu vermeidende Zeitfenster**) und pro Lauf anpassbar. No-Gos sind harte Ausschlussregeln und kein Gewicht.
4. **Erzeugen & Status prüfen:** Der Lauf läuft asynchron im Hintergrund (**In Warteschlange** → **Läuft** → **Fertig** / **Fehlgeschlagen** / **Abgebrochen**) und kann jederzeit über **Lauf abbrechen** gestoppt werden.
5. **Prüfen & bestätigen:** Sobald der Lauf fertig ist, sehen Sie im Dialog (und später im Tab **Analyse** unter **Solver**) die Anzahl vorgeschlagener Zuweisungen, die **Zielbeiträge**, eventuelle **Unbesetzte Slots** samt **Bindenden Regeln** sowie **Prüfung nach dem Lösen**. Der Solver schreibt niemals automatisch: erst nach **Vorschlag übernehmen** und Bestätigung wird der Vorschlag als ein Änderungssatz eingetragen. Jede Zelle bleibt danach manuell bearbeitbar.

![Dialog Dienstplan erzeugen mit Zeitbudget, Option zum Überschreiben bestehender Zuweisungen und Zielgewichten (Screenshot in englischer Oberfläche)](../assets/planning-solver-dialog.png)

*Der Dialog **Dienstplan erzeugen** auf `/planning` mit Zeitbudget (Obergrenze 120 s) und den Zielgewichten des CP-SAT-Solvers.*

## Aktualisieren aus Vorlagen vs. Dienstplan zurücksetzen

In der Werkzeugleiste gibt es zwei unterschiedliche Aktionen für die erzeugten Slots (beide sind bei **Veröffentlicht** gesperrt):

- **Dienstplan aus Vorlagen aktualisieren** (Kreispfeile-Symbol, nicht-destruktiv): Ergänzt fehlende Slots aus geänderten Dienstvorlagen, entfernt veraltete und aktualisiert Metadaten. **Bestehende Zuweisungen auf unveränderten Slots bleiben erhalten.**
- **Dienstplan zurücksetzen** (bernsteinfarbenes Symbol, destruktiv): Erzeugt alle Slots der gewählten Dienstgruppe komplett neu und **löscht alle bestehenden Zuweisungen** im gewählten Bereich. Erfordert eine explizite Bestätigung.

## Planstatus-Lebenszyklus & Planversionen

Der Planungsstatus gilt je **Monat und Dienstgruppe** und wird über **Planstatus** in der Kontextleiste gewechselt:

| Status | Bedeutung |
|---|---|
| **Entwurf** (`draft`) | Planer bearbeiten Wünsche und Dienstplan; Teammitglieder bearbeiten Wünsche, sehen den Finalen Dienstplan aber noch nicht. |
| **Vorläufig** (`preliminary`) | Teammitglieder sehen den Finalen Dienstplan und können Wünsche sowie Tauschanfragen nutzen. Erster Wechsel erzeugt standardmäßig Version `0.1`. |
| **Veröffentlicht** (`published`) | Schreibschutz für Wünsche und Dienstplan (Ausnahme: freigegebene Diensttausche). Erster Wechsel erzeugt standardmäßig Version `1.0`. Zum späteren Bearbeiten über das Statusmenü zurück auf **Vorläufig** setzen (auf Wunsch mit **Hauptupdate (z. B. 2.0)**). |

Neben dem Status-Abzeichen in der Werkzeugleiste liegt die Versionsverwaltung:

- **Version speichern** (im Status **Vorläufig**): Erstellt einen unveränderlichen Snapshot von Dienstplan und Wünsche-Matrix mit Haupt-/Nebenversion und optionaler Notiz.
- **Versionen:** Öffnet die Historie aller gespeicherten Versionen. Jede Version lässt sich schreibgeschützt ansehen (**Version ansehen** / **Zurück zum aktuellen Plan**) oder direkt exportieren.

![Geöffnete Versionshistorie auf /planning mit den gespeicherten Versionen v1.0 Published und v0.1 Preliminary (Screenshot in englischer Oberfläche)](../assets/planning-status-versions.png)

*Die Seitenleiste **Versionen** auf `/planning` (`2026-09`, Veröffentlicht) mit unveränderlichen Snapshots (`v0.1` Vorläufig, `v1.0` Veröffentlicht).*

## Dienstplan-Exporte (CSV, Excel, PDF)

Über **Export** in der Werkzeugleiste (oder `Strg/Cmd+K` → **Export**) laden Sie den Finalen Dienstplan herunter:

- **Dienstplan CSV Export:** In jedem Planstatus verfügbar.
- **Dienstplan Excel Export (`.xlsx`)** und **Dienstplan PDF Export (`.pdf`):** Verfügbar, sobald die gewählte Dienstgruppe **Vorläufig** oder **Veröffentlicht** ist (mit farbig markierten Teammitgliedern und Kopfzeilen).
