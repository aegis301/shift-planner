# Diensttätigkeit & Meine Stunden

[English version](../en/05-member-duty-activity-and-hours.md) · [Übersicht & Rollen](./index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

Dieses Kapitel erklärt, wie Sie Diensttätigkeit im Rufdienst oder im Bereitschaftsdienst erfassen und Ihr persönliches Stundenkonto unter **Meine Stunden** (`/my-hours`) lesen.

## Zweck bestätigen vor der ersten Erfassung

Bevor Sie zum ersten Mal Diensttätigkeit erfassen, müssen Sie den **Zweck der Diensttätigkeit** bestätigen.

- Den Text finden Sie unter **Mein Profil** (`/profile`) im Abschnitt **Zweck der Diensttätigkeit**. Auf `/my-planning` weist das Banner ebenfalls darauf hin.
- Klicken Sie auf **Zweck zur Kenntnis genommen**. Danach ist die Erfassung freigeschaltet. Bis dahin ist die erste Erfassung gesperrt.

## Diensttätigkeit erfassen

Shift Planner unterscheidet zwei Arten von Diensttätigkeit, je nach Kategorie des Dienstes:

- **Einsatz (`call_out`):** Für Dienste der Kategorie **Rufdienst**. Ein Einsatz zählt zur **gesetzlichen Arbeitszeit (ArbZG)** und kann Ruhezeiten unterbrechen.
- **Tätigkeit im Bereitschaftsdienst (`in_duty_activity`):** Für Dienste der Kategorie **Bereitschaftsdienst**. Sie dokumentiert die Auslastung innerhalb des Dienstes, fügt aber keine zusätzliche gesetzliche Arbeitszeit hinzu, weil der Bereitschaftsdienst bereits vollständig zählt.

Sie erfassen Diensttätigkeit auf zwei Wegen:

1. **Live-Timer:** Während ein Dienst läuft, zeigt das Banner **Dienst läuft** auf `/my-planning` die Erfassung. „Ein Tipp startet die Erfassung, ein Tipp beendet sie.“ Pflichtfelder gibt es nicht.
2. **Nachträgliche Erfassung:** Auf dem Tab **Meine Schichten** (`/my-planning?tab=shifts`) hat jeder Dienst eine Karte mit den Feldern **Beginn** und Ende sowie der Schaltfläche **Tätigkeit speichern**. Die Karte zeigt außerdem die bereits erfasste Zeit, den Anteil am Dienst und die Auslastungsstufe.

Die Erfassung muss innerhalb des Dienstzeitraums liegen und darf sich nicht mit einer anderen Episode desselben Dienstes überschneiden.

![Karten zur nachträglichen Erfassung im Tab „Meine Schichten“ auf dem Smartphone (Screenshot in englischer Oberfläche)](../assets/member-duty-activity.png)

*Nachträgliche Erfassung der Diensttätigkeit auf `/my-planning?tab=shifts`. Der Screenshot zeigt die englische Oberfläche und Beispieldaten der Testumgebung.*

## Mein Stundenkonto (`/my-hours`)

Unter **Meine Stunden** sehen Sie Ihre Stunden für den gewählten Planungsmonat.

### Gesetzlich und Angerechnet sind getrennte Spalten

Shift Planner führt für jeden Dienst **zwei getrennte Werte**, die nie zu einer Zahl addiert werden:

- **Gesetzlich (ArbZG):** Die tatsächlich vergangene Dienstzeit nach dem Arbeitszeitgesetz. Ein 24-Stunden-Bereitschaftsdienst zählt vollständig, bei der Zeitumstellung im Herbst also 25 Stunden und im Frühjahr 23 Stunden.
- **Angerechnet (TV-Ärzte):** Die tarifliche Anrechnung nach Ihrer Vertragsgruppe, zum Beispiel 60 % im Bereitschaftsdienst der Stufe I, gegebenenfalls mit Feiertagszuschlag.

Die Hilfe auf der Seite fasst es so zusammen: „Gesetzliche Arbeitszeit und tarifliche Anrechnung sind zwei getrennte Spalten. Sie werden niemals zu einer Zahl addiert.“

### Übersicht

- **Anfangssaldo:** Der Überstundenstand zu Beginn, den Ihre Organisation erfasst hat.
- **Soll (Vertrag):** Ergibt sich aus Ihrem datierten Beschäftigungsumfang und dem Wochenmuster Ihrer Vertragsgruppe.
- **Laufendes Konto:** „Anfangssaldo plus anrechenbare Minuten minus Soll. Gesetzliche Minuten fließen hier nicht ein.“
- **Gesetzlich** und **Angerechnet:** Die Summen des Monats für die beiden getrennten Werte.

Diensttätigkeit wird auf `/my-hours` nur für Sie selbst im Detail angezeigt. Planer und Administratoren sehen standardmäßig nur aggregierte Auslastung, sofern keine ausdrückliche Zugriffsregel etwas anderes erlaubt.

![Stundenkonto unter „Meine Stunden“ auf dem Smartphone mit Anfangssaldo, Soll, Gesetzlich und Angerechnet (Screenshot in englischer Oberfläche)](../assets/member-hours.png)

*Das Stundenkonto unter `/my-hours` mit getrennten Summen für gesetzliche Arbeitszeit (Statutory) und Anrechnung (Credited). Der Screenshot zeigt die englische Oberfläche.*
