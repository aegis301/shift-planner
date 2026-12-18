# Analyse, Compliance, Fairness, Tausch & Stundenkonto

[English version](../en/10-planning-analysis-swaps-and-hours.md) · [Übersicht & Rollen](./index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

Der Tab **Analyse** auf `/planning` (`?tab=analysis` oder `g a`) und das **Stundenkonto** (`/hours`) bündeln Regelprüfung, Arbeitszeit-Bericht, rollierende Fairness, Diensttausch-Freigaben und Zeiteinträge.

## Konfliktübersicht & Regelprüfung

Die **Konfliktübersicht** erscheint sowohl im Tab **Finaler Dienstplan** als auch im Tab **Analyse**. Ein Klick auf einen Befund öffnet den Code, die Meldung und einen Sprung zum Teammitglied im rechten Detailbereich (`?finding=...`).

Die Prüfung wertet immer ein **Datumsfenster** über Monatsgrenzen hinweg aus — Ruhezeiten, gekoppelte Dienste und aufeinanderfolgende Wochenenden erkennen daher auch Konflikte zum Vormonat. Befunde tragen drei Stufen:

- **Info (`info`):** Hinweise ohne Sperrwirkung, z. B. `avoid_time_window` (zu vermeidende Zeitfenster).
- **Warnung (`warning`):** Erlaubt die Zuweisung, markiert aber Risiken — z. B. aufeinanderfolgende Kalenderwochenenden (`ROSTER_CONSECUTIVE_WEEKENDS`), doppelte Dienste am selben Tag oder weiche Vorlagen-/Arbeitszeitregeln.
- **Fehler (`error`):** Blockiert die Zuweisung bereits beim Speichern — z. B. Überlappung mit einem Sperr-Tagesstatus (`ROSTER_MATRIX_UNAVAILABLE_OVERLAP`), No-Go ohne Übersteuerung, fehlende gekoppelte Partnerschicht, nicht erfüllte Teammitglied-Eigenschaften oder harte ArbZG-/TV-Ärzte-Regeln (tägliche Höchstarbeitszeit, Mindestruhezeit, Wochenmittel, maximale Bereitschaftsdienste).

## Arbeitszeit-Bericht (Compliance)

Die Karte **Arbeitszeit-Bericht** im Tab **Analyse** bewertet jede Person des Monats gegen die **aktive Arbeitszeitregelwerk-Version** (z. B. `Regelwerk TV-Ärzte (TdL) Version 1`):

- **Gesetzlich** vs. **Tarifgutschrift:** Beide Minutenwerte stehen getrennt nebeneinander und werden niemals zu einer Zahl vermischt (ein 24-Stunden-Bereitschaftsdienst zählt z. B. voll als `1.440 min` gesetzliche Arbeitszeit und nach Stufe I als `864 min` Tarifgutschrift).
- **Wochenmittel / Kappe:** Rollierender Wochendurchschnitt gegen die geltende Kappe samt Quelle (**Grundkappe** oder **Opt-out** inklusive Stufe).
- **Folgetage**, **Dienste** (zählt nur die im Regelwerk konfigurierten Kategorien, standardmäßig Bereitschaftsdienste), **Dokumentation** (erfasste vs. schwellenüberschreitende Tage) und **Ruhezeit** (inkl. **Ausgleich offen**).
- **Exporte:** Über **XLSX herunterladen** und **PDF herunterladen** exportieren Sie den Bericht inklusive Regelwerk-Version und Erstellungszeitstempel.

![Arbeitszeit-Bericht auf dem Tab Analyse mit getrennten Spalten für gesetzliche Arbeitszeit und Tarifgutschrift sowie XLSX/PDF-Export (Screenshot in englischer Oberfläche)](../assets/planning-analysis-compliance.png)

*Der **Arbeitszeit-Bericht** (`/planning?tab=analysis`, `2026-09`) mit dem aktiven Regelwerk `TV-Ärzte (TdL) Version 1` und den Export-Schaltflächen **XLSX herunterladen** / **PDF herunterladen**. Der Screenshot zeigt die englische Oberfläche; die Begriffe entsprechen dem Glossar.*

## Rollierende 12-Monats-Fairness

Die Karte **Fairness** zeigt pro Person und Dimension (**Dienste**, **Wochenende / Feiertag**, **Nacht**, **Gesetzliche Stunden**) über das konfigurierte rollierende Fenster (Standard: **12 Monate**, z. B. `2025-11 – 2026-10`):

- **Ist:** Tatsächlich geleistete Dienste bzw. gesetzliche Stunden (inklusive Anfangssalden).
- **Soll:** Erwarteter Anteil, monatsweise gewichtet nach Beschäftigungsgrad, Vertragsgruppe und Anwesenheit auf der Monatsliste (Neueinsteiger werden nur für Monate gezählt, in denen sie im Plan stehen).
- **Abweichung:** `Ist − Soll`. Positive Werte (bernsteinfarben) liegen über dem erwarteten Anteil, negative Werte (türkis) darunter. Alle Spalten sind per Klick auf die Kopfzeile sortierbar.

![Rollierende 12-Monats-Fairness auf dem Tab Analyse mit Ist, Soll und Abweichung je Dimension (Screenshot in englischer Oberfläche)](../assets/planning-analysis-fairness.png)

*Die Karte **Fairness** (`/planning?tab=analysis`, `2026-10`) über das rollierende 12-Monats-Fenster `2025-11 – 2026-10`.*

## Diensttausch-Verwaltung (Tauschbörse)

Die Karte **Tauschbörse** im Tab **Analyse** setzt voraus, dass Monat und Dienstgruppe gewählt sind. Planer mit verknüpftem Teammitglied-Profil erhalten hier zusätzlich den Link **Dienste anbieten oder übernehmen in Meine Planung**. Die Ansicht gliedert sich in zwei Listen:

- **Offen und unbeantwortet:** Zeigt offene Abgaben (`Offen`) und unbeantwortete Direktvorschläge (`Vorgeschlagen`), sortiert nach Dienstdatum mit Dringlichkeits-Abzeichen (**Dringend**, **Bald**, **Diese Woche**, **Später**), Abstand zum Dienst und Alter der Anfrage. Veraltete Angebote ziehen Planer direkt über **Zurückziehen** zurück.
- **Tausch-Freigaben:** Zeigt angenommene/beanspruchte Anfragen mit Vorher/Nachher-Übersicht für **Angebotener Dienst** und ggf. **Gegendienst** sowie eventuellen **Warnungen**. Mit **Freigeben und anwenden** (bzw. **Anwenden**) wird der Dienstplan sofort aktualisiert — auch bei **veröffentlichten** Dienstgruppen, wobei automatisch eine neue Planversion (`swap_apply`) gespeichert wird. **Ablehnen** weist die Anfrage ab.

![Tauschbörse auf dem Tab Analyse mit Offen und unbeantwortet sowie Tausch-Freigaben (Screenshot in englischer Oberfläche)](../assets/planning-analysis-swaps.png)

*Die **Tauschbörse** (`/planning?tab=analysis`, `2026-09`) mit einer offenen Abgabe unter **Offen und unbeantwortet** und einem angenommenen Direkttausch unter **Tausch-Freigaben**.*

## Stundenkonto für Planer & Administratoren (`/hours`)

Das **Stundenkonto** (`/hours`) zeigt für den gewählten **Planungsmonat**, die **Dienstgruppe** (für Planer Pflicht; Administratoren können auch **Alle** wählen) und das ausgewählte **Teammitglied** die komplette Monatsabrechnung:

- **Kennzahlen:** **Anfangssaldo**, **Soll (Vertrag)**, **Gesetzlich**, **Angerechnet**, **Laufendes Konto** (`Anfangssaldo + anrechenbare Minuten − Soll`, ohne gesetzliche Minuten) und **Abwesenheiten** (inkl. verbrauchter/restlicher Urlaubstage).
- **Eintragstabelle & Korrekturen:** Zeigt alle Zeiteinträge mit Datum, Art, Quelle (**Dienstplan**, **Tagesstatus**, **Manuell**) sowie getrennten Spalten **Gesetzlich** und **Angerechnet**. Dienstplan- und Tagesstatus-Einträge werden automatisch aus der Planung abgeleitet. Über **Korrigieren** passen Sie Minuten und Kommentar eines Eintrags an; der ursprünglich abgeleitete Wert bleibt als Hinweis sichtbar.
- **Abgleich abgeleitet / wirksam:** Listet gezielt alle Zeilen, bei denen manuelle Korrekturen vom automatisch abgeleiteten Wert abweichen.
- **Manuellen Eintrag hinzufügen:** Legt zusätzliche Arbeits- oder Abwesenheitseinträge an, die bei späteren Neuberechnungen nie überschrieben werden.
- **Datenschutz bei Diensttätigkeit:** Einzelne Diensttätigkeits-Episoden (`Einsatz` / `Tätigkeit im Dienst`) sind für Planer und Administratoren standardmäßig ausgeblendet, solange die Datenschutz-Richtlinie der Organisation keinen Einzelzugriff freigibt; ihre Minuten fließen dennoch korrekt in die Summen ein.

![Stundenkonto auf /hours mit Teammitglied-Auswahl, Kennzahlen-Karten und Detailbereich rechts (Screenshot in englischer Oberfläche)](../assets/workbench-hours-ledger.png)

*Das **Stundenkonto** (`/hours`, `2026-09`) mit den getrennten Kennzahlen für **Gesetzlich** und **Angerechnet**, dem **Laufenden Konto** und dem Detailbereich rechts.*
