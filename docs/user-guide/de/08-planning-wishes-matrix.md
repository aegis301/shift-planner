# Wünsche-Matrix planen

[English version](../en/08-planning-wishes-matrix.md) · [Übersicht & Rollen](./index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

Der Tab **Wünsche** auf `/planning` bündelt alle Tagesstatus, Kommentare, Monatsnotizen sowie Dienstwünsche und No-Gos der ausgewählten Dienstgruppe in einem gemeinsamen Raster: **Tage als Zeilen**, **Teammitglieder als Spalten**.

## Wünsche-Raster lesen

- **Tagesstatus-Füllung:** Jede Zelle mit gesetztem Tagesstatus wird in der Farbe des Status eingefärbt (dunkle Schrift auf hellem Farbpreset). Status, die Dienstplan-Zuweisungen sperren (`blocks_roster_assignment`), zeigen zusätzlich das Abzeichen **Sperre**.
- **Wunsch- und No-Go-Chips:** Dienstwünsche und No-Gos erscheinen als ausgefüllte Chips direkt in der Zelle. Wenn eine Dienstart am selben Tag sowohl Tag- als auch Nachtdienst anbietet, gelten Wünsche gezielt für das gewählte Band.
- **Spaltenköpfe:** Zeigen Anzeigename (Spitzname, falls gesetzt, sonst Nachname), Beschäftigungsgrad sowie den Füllstand (z. B. `100% · 4/31`) und eine Markierung für Notizen oder bestätigte Rückmeldung.
- **Schreibschutz:** Sobald die Dienstgruppe **Veröffentlicht** ist oder Sie eine gespeicherte Planversion betrachten, ist das Raster schreibgeschützt. Der Grund steht in der Kontextleiste.

![Tab Wünsche auf /planning mit farbigem Wünsche-Raster, geöffneter Tagesstatus-Auswahl und Detailbereich rechts (Screenshot in englischer Oberfläche)](../assets/planning-wishes-grid.png)

*Das Wünsche-Raster auf `/planning` mit geöffnetem Tagesstatus-Menü und dem Detailbereich (**Dienst** / Inspektor) rechts. Der Screenshot zeigt die englische Oberfläche; die Begriffe entsprechen dem Glossar.*

## Monatsliste vs. aktuelle Dienstgruppe & Aktualisieren

Jeder Planungsmonat speichert pro Dienstgruppe eine eigene **Monatsliste** (`planning_period_shift_group_members`). Beim Anlegen des Monats wird sie aus den damals überlappenden Mitgliedschafts-Zeiträumen der Dienstgruppe erzeugt. Spätere Wechsel in der Dienstgruppe verändern vergangene Monate daher nicht automatisch.

Wenn sich die Mitgliedschaft einer unveröffentlichten Dienstgruppe geändert hat, klicken Sie in der Werkzeugleiste auf **Monatsliste aktualisieren** (Personen-Symbol):

1. Der Dialog **Personen im Monat aktualisieren** zeigt eine Vorschau unter **Hinzufügen** und **Entfernen**.
2. Würden beim Entfernen einer Person bereits vorhandene Daten verloren gehen, nennt die Vorschau die genaue Anzahl an Tagesstatus, Wünschen, Notizen und Diensten, die gelöscht würden.
3. Erst nach **Bestätigen** wird die Monatsliste aktualisiert. Zuweisungen auf geteilten Dienstarten bleiben erhalten, wenn die Person noch in einer anderen abdeckenden (oder veröffentlichten) Dienstgruppe steht; abgeleitete Stunden werden in derselben Transaktion abgeglichen.

Bei einer veröffentlichten Dienstgruppe ist **Monatsliste aktualisieren** gesperrt.

![Dialog Personen im Monat aktualisieren nach Klick auf Monatsliste aktualisieren (Screenshot in englischer Oberfläche)](../assets/planning-wishes-roster-refresh.png)

*Der Dialog **Personen im Monat aktualisieren** zur Prüfung von Zugängen und Abgängen gegenüber der aktuellen Dienstgruppe.*

## Tastaturbearbeitung, Bereiche & Rückgängig/Wiederholen

Das Wünsche-Raster unterstützt vollständige Tastatur- und Tabellenbearbeitung:

- **Bewegen & Markieren:** `Pfeiltasten` wechseln die Zelle, `Shift+Pfeiltasten` erweitern den Bereich, `Shift+Leertaste` markiert die Zeile, `Strg/Cmd+Leertaste` die Spalte, `Strg/Cmd+A` das gesamte Raster.
- **Tagesstatus setzen & leeren:** Tippen oder `Enter` öffnet die Tagesstatus-Auswahl direkt in der Zelle; `Entf` leert den markierten Bereich.
- **Zeiträume füllen & Kopieren/Einfügen:** Für zusammenhängende Tage (z. B. Urlaubswoche) markieren Sie den Bereich im Raster und nutzen `Strg/Cmd+D` (**Nach unten ausfüllen**), `Strg/Cmd+R` (**Nach rechts ausfüllen**) oder `Strg/Cmd+C` / `Strg/Cmd+V` (**Bereich kopieren/einfügen**). Eine separate Zeitraum-Leiste wie auf `/my-planning` existiert im Planungsbereich nicht — alle Mehrtages-Einträge laufen direkt über Bereichsauswahl und Sammel-Schreibvorgänge.
- **Rückgängig & Wiederholen:** `Strg/Cmd+Z` und `Strg/Cmd+Y` machen Änderungen clientseitig rückgängig oder stellen sie wieder her. Jede Zelle sendet ihren zuletzt gesehenen Zeitstempel (`expected_updated_at`). Wurde eine Zelle zwischenzeitlich von jemand anderem geändert, wird sie nicht blind überschrieben, sondern mit dem Hinweis „X geänderte Zellen wurden übersprungen.“ gemeldet.

## Detailbereich (Inspektor) für Tag, Wünsche & Monatsnotizen

Ein Klick auf eine Zelle öffnet den gewählten Tag und das Teammitglied im rechten Detailbereich (auch direkt verlinkbar über `?day=...&member=...`):

- **Tagesstatus:** Zeigt den aktuellen Tagesstatus sowie Zeitstempel und Quelle der letzten Änderung (z. B. manuell oder wiederkehrendes Muster).
- **Kommentar:** Bearbeitbares Feld für den Tageskommentar (speichert beim Verlassen des Felds; erfordert einen gesetzten Tagesstatus).
- **Wunsch je Dienst:** Bietet die Schaltfläche **No-Go für alle Dienste** (bzw. **No-Go für alle Dienste aufheben**) sowie Auswahllisten (**Kein Wunsch**, **Wunsch**, **No-Go**) für jede Dienstart, die an diesem Datum tatsächlich stattfindet. Läuft eine Dienstart sowohl tagsüber als auch nachts, erscheinen getrennte Zeilen für **Tag** und **Nacht**.
- **Dieser Monat:** Listet alle Kommentare und Dienstwünsche der Person im gesamten Monat; ein Klick auf einen Eintrag springt direkt zu diesem Tag.
- **Allgemeine Planungspräferenzen, Monats-Kommentar & Rückmeldung:** Unten im Detailbereich bearbeiten Sie die profilweiten **Planungspräferenzen**, den **Monats-Kommentar** für diese Dienstgruppe und die Checkbox **Rückmeldung** (markiert, dass das Teammitglied seine Wünsche abgegeben hat — diese Quote fließt auch ins Dashboard ein). Speichern Sie mit **Speichern**.

## Wünsche als CSV exportieren

Über das **Export**-Symbol in der Werkzeugleiste (oder per Befehlspalette `Strg/Cmd+K` → **Export**) laden Sie **Wünsche CSV Export** herunter. Der Export enthält die Tagesstatus der ausgewählten Dienstgruppe (Administratoren können ohne Gruppenfilter die gesamte Organisation exportieren).
