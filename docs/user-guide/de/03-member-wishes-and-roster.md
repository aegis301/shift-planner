# Wünsche, Dienstplan & Kalender-Export

[English version](../en/03-member-wishes-and-roster.md) · [Übersicht & Rollen](./index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

Unter **Meine Planung** (`/my-planning`) pflegen Sie Ihre monatlichen Wünsche, lesen den Dienstplan Ihrer Dienstgruppe und exportieren Ihre Schichten als Kalender-Feed oder `.ics`-Datei.

Wählen Sie oben zunächst **Planungszeitraum** und **Dienstgruppe**. Darunter wechseln Sie zwischen den drei Tabs **Wünsche**, **Finaler Dienstplan** und **Meine Schichten**.

## Wünsche eintragen (Tab „Wünsche“)

Im Tab **Wünsche** sehen Sie Ihre eigene Spalte für alle Tage des gewählten Monats sowie die Legende der in Ihrer Organisation definierten **Tagesstatus** (standardmäßig zum Beispiel *Urlaub*, *Forschung*, *Lehre*, *Frei*).

- **Tagesstatus und Tageskommentar:** Tippen Sie auf einen Tag, um den Tages-Editor zu öffnen. Wählen Sie einen Tagesstatus und ergänzen Sie bei Bedarf einen Kommentar für die Planer. Ein Status mit Planungs-Sperre blockiert eine Diensteinteilung an jedem Kalendertag, den ein Dienst überlappt.
- **Zeitraum auf einmal füllen:** Mit der Intervall-Leiste oberhalb der Tabs tragen Sie einen Tagesstatus für einen zusammenhängenden Datumsbereich (Start- bis Enddatum) in einem Schritt ein.
- **Monatsnotiz:** Zusätzlich zu Tageskommentaren können Sie eine allgemeine Notiz für den gesamten Monat hinterlegen.
- **Dienstwünsche und No-Gos:** Für jede Dienstart, die an diesem Tag tatsächlich einen Slot erzeugt, können Sie einen **Wunsch** oder ein **No-Go** setzen. Läuft eine Dienstart an diesem Tag sowohl als Tag- als auch als Nachtdienst (ab `14:00` Ortszeit oder über Nacht), wählen Sie gezielt das Band (**Tag** oder **Nacht**). Mit der Auswahl **Jeder Dienst** setzen Sie ein No-Go für alle Dienstarten dieses Tages auf einmal.

![Mitglieder-Ansicht „Meine Planung“ im Tab Wünsche auf dem Smartphone (Screenshot in englischer Oberfläche)](../assets/member-wishes.png)

*Der Tab **Wünsche** auf `/my-planning`. Der Screenshot zeigt die englische Oberfläche; die deutschen Bezeichnungen entsprechen dem Glossar.*

![Geöffneter Tages-Editor zum Setzen von Tagesstatus, Kommentar und Dienstwünschen/No-Gos (Screenshot in englischer Oberfläche)](../assets/member-wishes-day-sheet.png)

*Der Tages-Editor für einen einzelnen Tag mit Tagesstatus, Kommentar und Wunsch/No-Go-Auswahl.*

## Wann Wünsche bearbeitbar sind

Die Bearbeitbarkeit richtet sich nach dem Planungsstatus der gewählten Dienstgruppe in diesem Monat:

| Planungsstatus | Wünsche & Notizen | Finaler Dienstplan |
|---|---|---|
| **Entwurf** | Bearbeitbar | Noch nicht sichtbar |
| **Vorläufig** | Bearbeitbar (Rückmeldung möglich) | Lesbar |
| **Veröffentlicht** | Schreibgeschützt | Lesbar |

Sobald der Plan für Ihre Dienstgruppe **veröffentlicht** ist, bleiben Ihre Einträge sichtbar, können aber nicht mehr geändert werden.

## Dienstplan lesen (Tab „Finaler Dienstplan“)

Im Tab **Finaler Dienstplan** (`/my-planning?tab=roster`) sehen Sie den kompletten Dienstplan Ihrer Dienstgruppe, sobald dieser den Status **Vorläufig** oder **Veröffentlicht** erreicht hat.

- Ihre eigenen Dienste sind farblich hervorgehoben, damit Sie sie schnell erkennen.
- Im Status **Entwurf** erscheint der Hinweis, dass der Dienstplan noch nicht sichtbar ist.
- Aus einer eigenen Schichtzelle heraus können Sie bei freigegebenem Status direkt einen Diensttausch anbieten (siehe [Diensttausch & Dienstabgabe](./04-member-swaps.md)).

![Tab „Finaler Dienstplan“ im Mitgliederbereich mit hervorgehobenen eigenen Diensten (Screenshot in englischer Oberfläche)](../assets/member-roster.png)

*Der Tab **Finaler Dienstplan** (`/my-planning?tab=roster`) im Status „Vorläufig“ oder „Veröffentlicht“.*

## Eigene Schichten und Kalender-Export

Der Tab **Meine Schichten** (`/my-planning?tab=shifts`) listet Ihre anstehenden und vergangenen Dienste des Jahres, die Erfassung der Diensttätigkeit sowie den Diensttausch-Marktplatz.

Über das Download-Symbol rechts neben der Dienstgruppen-Auswahl öffnen Sie den Dialog **Exporte**:

- Shift Planner erzeugt für Ihr Profil einen persönlichen Kalender-Token (`/api/v1/me/calendar.ics?token=...`).
- Über **Alle meine Schichten (.ics)** laden Sie Ihre sichtbaren Dienste als `.ics`-Datei herunter oder abonnieren den Link direkt in Ihrer Kalender-App.
- Der Kalender-Feed enthält ausschließlich Dienstart-Namen und Uhrzeiten, keine sensiblen Zusatzdaten.

![Tab „Meine Schichten“ mit Download-Schaltfläche für den persönlichen Kalender-Export (Screenshot in englischer Oberfläche)](../assets/member-my-shifts-ics.png)

*Der Tab **Meine Schichten** (`/my-planning?tab=shifts`) und der Kalender-Export über die Download-Schaltfläche.*
