# Wünsche, Dienstplan & Kalender-Export

[English version](../en/03-member-wishes-and-roster.md) · [Übersicht & Rollen](./index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

Unter **Meine Planung** (`/my-planning`) tragen Sie Ihre Wünsche für einen Planungsmonat ein, lesen den Dienstplan Ihrer Dienstgruppe und exportieren Ihre Dienste als Kalenderdatei.

Oben wählen Sie den **Planungsmonat** und die **Dienstgruppe**. Darunter stehen drei Tabs: **Wünsche**, **Finaler Dienstplan** und **Meine Schichten**. Auf dem Smartphone erreichen Sie dieselben Bereiche über die untere Navigationsleiste; dort heißt der erste Bereich ebenfalls „Wünsche“.

## Wünsche eintragen (Tab „Wünsche“)

Der Tab zeigt zuerst die Legende der Tagesstatus Ihrer Organisation (Beispiele: Urlaub, Forschung, Lehre, Frei). Darunter gibt es den Abschnitt **Tagesstatus für Zeitraum** und für jeden Tag eine Karte mit dem Datum und der Schaltfläche **Tag bearbeiten**.

- **Einen Zeitraum auf einmal eintragen:** Im Abschnitt **Tagesstatus für Zeitraum** wählen Sie **Von** und **Bis**, einen **Tagesstatus** und optional einen **Kommentar**. Der Tagesstatus gilt für jeden Tag im Zeitraum. Ein Bestätigungsdialog erscheint, bevor bereits gesetzte Tagesstatus überschrieben werden.
- **Einen einzelnen Tag bearbeiten:** Tippen Sie auf **Tag bearbeiten**. Im Fenster **Tag bearbeiten** stellen Sie den Tagesstatus ein, setzen Wünsche oder No-Gos für die Dienstarten dieses Tages und schreiben bei Bedarf einen Kommentar.
- **Tages-Feedback:** Unter jedem Datum steht das Feld **Tages-Feedback** für Rückmeldungen an die Planung.
- **Monats-Kommentar:** Oberhalb der Matrix steht **Monats-Kommentar** für Anmerkungen zum ganzen Monat.

Läuft eine Dienstart an einem Tag sowohl als Tagdienst als auch als Nachtdienst (Beginn ab 14:00 Uhr oder über Mitternacht), setzen Sie Ihren Wunsch oder No-Go gezielt für das jeweilige Band. Dienstarten, die an diesem Tag keinen Dienst erzeugen, lassen sich nicht auswählen.

![Tab „Wünsche“ auf dem Smartphone mit Legende der Tagesstatus und dem Abschnitt „Tagesstatus für Zeitraum“ (Screenshot in englischer Oberfläche)](../assets/member-wishes.png)

*Der Tab **Wünsche** auf `/my-planning`. Der Screenshot zeigt die englische Oberfläche; die deutschen Bezeichnungen entsprechen dem Glossar.*

![Geöffnetes Fenster „Tag bearbeiten“ mit Tagesstatus, Kommentar sowie Wunsch- und No-Go-Auswahl (Screenshot in englischer Oberfläche)](../assets/member-wishes-day-sheet.png)

*Das Fenster **Tag bearbeiten** für einen Tag mit Tagesstatus, Kommentar und Wunsch-/No-Go-Auswahl.*

## Wann Wünsche bearbeitbar sind

Die Bearbeitbarkeit richtet sich nach dem Planungsstatus der gewählten Dienstgruppe in diesem Monat:

| Planungsstatus | Wünsche & Notizen | Finaler Dienstplan |
|---|---|---|
| **Entwurf** | Bearbeitbar | Noch nicht sichtbar |
| **Vorläufig** | Bearbeitbar | Lesbar |
| **Veröffentlicht** | Schreibgeschützt | Lesbar |

Ist der Plan Ihrer Dienstgruppe **veröffentlicht**, bleiben Ihre Einträge sichtbar, lassen sich aber nicht mehr ändern. Ändern lässt sich das nur, wenn die Planung den Monat wieder auf **Vorläufig** setzt.

## Dienstplan lesen (Tab „Finaler Dienstplan“)

Der Tab **Finaler Dienstplan** zeigt den Dienstplan Ihrer Dienstgruppe, sobald der Monat den Status **Vorläufig** oder **Veröffentlicht** hat. Ihre eigenen Zuordnungen sind mit einem farbigen Rahmen hervorgehoben.

Im Status **Entwurf** erscheint stattdessen der Hinweis „Der finale Dienstplan erscheint, sobald der Monat auf vorläufig oder veröffentlicht steht.“

Aus einer eigenen Dienstzelle können Sie bei geöffnetem Tausch **Tauschen anbieten** wählen. Details finden Sie unter [Diensttausch & Dienstabgabe](./04-member-swaps.md).

![Tab „Finaler Dienstplan“ mit hervorgehobener eigener Zuordnung (Screenshot in englischer Oberfläche)](../assets/member-roster.png)

*Der Tab **Finaler Dienstplan** (`/my-planning?tab=roster`). Die eigene Zuordnung ist mit grünem Rahmen markiert.*

## Meine Schichten und Kalender-Export

Der Tab **Meine Schichten** (`/my-planning?tab=shifts`) zeigt Ihre kommenden und vergangenen Dienste, die Erfassung der Diensttätigkeit (siehe [Diensttätigkeit & Meine Stunden](./05-member-duty-activity-and-hours.md)) und den Tauschmarkt (siehe [Diensttausch & Dienstabgabe](./04-member-swaps.md)).

Über das Download-Symbol neben der Dienstgruppe öffnen Sie den Dialog **Export** mit der Schaltfläche **Alle meine Schichten (.ics)**:

- Der Link listet nur Ihre Dienste.
- Jedes Öffnen des Dialogs erzeugt einen neuen Link. Ältere Links funktionieren danach nicht mehr.
- Im Kalender erscheinen nur Namen der Dienstarten und Zeiten.

![Tab „Meine Schichten“ mit geöffnetem Dialog „Export“ und der Schaltfläche für den .ics-Download (Screenshot in englischer Oberfläche)](../assets/member-my-shifts-ics.png)

*Der Dialog **Export** auf dem Tab **Meine Schichten** (`/my-planning?tab=shifts`).*
