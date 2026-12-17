# Diensttätigkeit & Meine Stunden

[English version](../en/05-member-duty-activity-and-hours.md) · [Übersicht & Rollen](./index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

Hier erfassen Sie tatsächliche Einsätze während eines Rufdienstes oder Tätigkeiten während eines Bereitschaftsdienstes und prüfen Ihr persönliches Stundenkonto unter **Meine Stunden** (`/my-hours`).

## Zweckbestätigung vor der ersten Erfassung

Bevor Sie zum ersten Mal eine Diensttätigkeit erfassen können, müssen Sie die **Zweckbestimmung der Diensttätigkeit** zur Kenntnis nehmen.

- Den Text finden Sie unter **Mein Profil** (`/profile`) im Abschnitt **Zweck der Diensttätigkeit** oder direkt im Live-Banner auf `/my-planning`.
- Klicken Sie einmal auf **Zweck zur Kenntnis genommen**. Danach ist die Erfassung freigeschaltet.

## Diensttätigkeit erfassen (Live-Timer und nachträglich)

Shift Planner unterscheidet zwei Arten der Diensttätigkeit, passend zur Kategorie des jeweiligen Dienstes:

- **Einsatz / Abruf (`call_out`):** Für Dienste der Kategorie **Rufdienst**. Jeder erfasste Einsatz zählt als **gesetzliche Arbeitszeit (ArbZG)** und kann Ruhezeiten unterbrechen.
- **Tätigkeit im Bereitschaftsdienst (`in_duty_activity`):** Für Dienste der Kategorie **Bereitschaftsdienst**. Dokumentiert die tatsächliche Auslastung innerhalb des Dienstes, fügt aber keine zusätzliche gesetzliche Arbeitszeit hinzu (der Bereitschaftsdienst zählt bereits vollständig als gesetzliche Arbeitszeit).

Sie erfassen Episoden auf zwei Wegen:

1. **Live-Timer:** Während ein zugeordneter Dienst läuft, zeigt das Banner auf `/my-planning` eine Schaltfläche zum Starten und Stoppen mit einem Tippen.
2. **Nachträgliche Erfassung:** Im Tab **Meine Schichten** (`/my-planning?tab=shifts`) öffnen Sie den Bereich Diensttätigkeit unterhalb Ihrer Schichten, tragen Startzeit, Endzeit (innerhalb des Dienstzeitraums, ohne Überlappung) und optionale Notizen ein und sehen die berechnete Auslastungsstufe des Dienstes.

![Erfassung der Diensttätigkeit im Tab „Meine Schichten“ auf dem Smartphone (Screenshot in englischer Oberfläche)](../assets/member-duty-activity.png)

*Diensttätigkeit unter `/my-planning?tab=shifts` mit nachträglicher Erfassung und Auslastungsanzeige. Der Screenshot zeigt die englische Oberfläche.*

## Mein Stundenkonto (`/my-hours`)

Unter **Meine Stunden** (`/my-hours`) sehen Sie Ihr monatliches Stundenkonto für den gewählten Planungszeitraum.

### Gesetzliche Arbeitszeit vs. Tarifgutschrift

Shift Planner führt für jeden Dienst **zwei getrennte Werte**, die niemals zu einer Zahl vermischt werden:

- **Gesetzliche Arbeitszeit (ArbZG):** Die tatsächlich vergangene Dienstzeit nach Arbeitszeitgesetz. Ein 24-Stunden-Bereitschaftsdienst zählt zu `100 %` (bei der Herbst-Zeitumstellung real `25 h`, im Frühjahr `23 h`).
- **Tarifgutschrift (TV-Ärzte):** Die vertraglich gutgeschriebene Zeit gemäß Ihrer Vertragsgruppe (zum Beispiel `60 %` in Bereitschaftsdienst-Stufe I, ggf. zuzüglich Feiertagszuschlag).

### Aufbau der Übersicht

- **Eröffnungssaldo:** Übernommener Überstundensaldo aus Ihrem Profil.
- **Soll-Stunden:** Berechnet aus Ihrem Beschäftigungsumfang (`EmploymentPeriod`) und dem Wochenmuster Ihrer Vertragsgruppe.
- **Laufender Saldo:** Eröffnungssaldo plus anrechenbare Tarifgutschrift minus Vertrags-Soll.
- **Datenschutz bei Diensttätigkeit:** Ihre einzelnen Diensttätigkeits-Episoden sind auf `/my-hours` nur für Sie selbst sichtbar. Planer und Administratoren sehen standardmäßig nur aggregierte Auslastungswerte, sofern keine ausdrückliche Zugriffsrichtlinie etwas anderes erlaubt.

![Persönliches Stundenkonto unter „Meine Stunden“ mit getrennter gesetzlicher Arbeitszeit und Tarifgutschrift (Screenshot in englischer Oberfläche)](../assets/member-hours.png)

*Das persönliche Stundenkonto unter `/my-hours` mit gesetzlicher Arbeitszeit (ArbZG) und Tarifgutschrift (TV-Ärzte).*
