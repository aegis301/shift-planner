# Mein Profil & Wiederkehrende Muster

[English version](../en/06-member-profile.md) · [Übersicht & Rollen](./index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

Unter **Mein Profil** (`/profile`) pflegen Sie Ihre persönlichen Planungsdaten, eigene Eigenschaften und wiederkehrende Planungsmuster, und sehen Ihre Opt-out-Einwilligungen sowie die Zweckbestätigung für Diensttätigkeit.

## Persönliche Angaben und Planungspräferenzen

Im oberen Formular bearbeiten Sie die Angaben Ihres Teammitglied-Profils:

- **Vorname und Nachname:** Vollständiger Name, wie er im Mitarbeiterverzeichnis und in Auswahllisten für Administratoren erscheint.
- **Spitzname (optional, maximal 64 Zeichen):** Wenn gesetzt, zeigen Wünsche-Matrix, Finaler Dienstplan, Validierung, Auslastung und Exporte diesen Namen statt Ihres Nachnamens.
- **E-Mail und Notizen:** Kontaktadresse und allgemeine Notiz zu Ihrem Profil.
- **Beschäftigungsumfang:** Wird hier nur lesend angezeigt; datierte Beschäftigungszeiträume werden von Administratoren gepflegt.
- **Allgemeine Planungspräferenzen:** Freitext, der Planern in jedem Planungsmonat in der Matrix als Hinweis angezeigt wird (z. B. feste Kinderbetreuungszeiten).

![Profilseite im Mitgliederbereich mit Name, Spitzname, Präferenzen und weiteren Abschnitten (Screenshot in englischer Oberfläche)](../assets/member-profile.png)

*Die Profilseite (`/profile`) auf dem Smartphone. Der Screenshot zeigt die englische Oberfläche; die deutschen Bezeichnungen entsprechen dem Glossar.*

## Eigene Eigenschaften

Wenn Ihre Organisation benutzerdefinierte Eigenschaften für Teammitglieder angelegt hat (z. B. Qualifikationen oder Facharztstatus), sehen Sie den Abschnitt **Eigenschaften**.

- Eigenschaften, die ein Administrator als durch das Teammitglied bearbeitbar freigegeben hat, können Sie hier selbst aktualisieren.
- Nur-lesbare Eigenschaften werden von Administratoren in der Teamverwaltung gepflegt.

## Wiederkehrende Planungsmuster

Im Abschnitt **Wiederkehrende Planungsmuster** hinterlegen Sie Regeln, die sich Monat für Monat wiederholen:

- **Wiederkehrender Wochentags-Status (`recurring_weekday_status`):** Füllt ausgewählte Wochentage automatisch mit einem Tagesstatus in der Wünsche-Matrix (z. B. jeden Mittwoch *Forschung*).
- **Wochenzyklus (`iso_week_cycle`):** Definiert einen mehrwöchigen Ein-/Aus-Zyklus ab einer Ankerwoche (optional nur für Werktage und mit der Option, Wochenenddienste dennoch zuzulassen). Schreibt auf freien Wochen/Tagen automatisch den hinterlegten Tagesstatus in die Wünsche-Matrix und kann — je nach Organisationsrichtlinie — als Hinweis, Warnung oder Fehler bei der Dienstplan-Prüfung wirken.
- **Zeitfenster vermeiden (`avoid_time_window`):** Hinterlegt ein oder mehrere Zeitfenster (z. B. frühe Übergaben), die bei der Dienstplan-Prüfung immer nur als **Info**-Hinweis erscheinen und keinen Dienst blockieren.

## Opt-out-Einwilligungen (nur lesend)

Der Abschnitt **Opt-out-Einwilligungen** zeigt Ihre datierten Arbeitszeit-Opt-out-Erklärungen, wie sie von Administratoren erfasst wurden.

- Einwilligungen sind unveränderliche Einträge mit Gültigkeitszeitraum und Wochenstunden-Obergrenze.
- Änderungen oder Widerrufe erfolgen über einen Administrator; bereits veröffentlichte Planversionen werden bei einem Widerruf nicht rückwirkend umgeschrieben.

## Zweck der Diensttätigkeit

Im Abschnitt **Zweck der Diensttätigkeit** lesen Sie die Zweckbestimmung Ihrer Organisation für die Erfassung von Diensttätigkeits-Episoden und bestätigen sie einmalig mit **Zweck zur Kenntnis genommen**. Erst nach dieser Bestätigung ist die Erfassung von Diensttätigkeit auf `/my-planning` freigeschaltet.
