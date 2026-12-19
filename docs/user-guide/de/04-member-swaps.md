# Diensttausch & Dienstabgabe

[English version](../en/04-member-swaps.md) · [Übersicht & Rollen](./index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

Über den **Diensttausch** auf `/my-planning?tab=shifts` (oder direkt aus einer eigenen Zelle im Tab **Finaler Dienstplan**) können Sie Dienste an die Gruppe abgeben oder 1:1 mit einer bestimmten Kollegin bzw. einem bestimmten Kollegen tauschen.

## Dienstabgabe vs. direkter 1:1-Tausch

Shift Planner unterstützt zwei Abläufe:

| Ablauf | Statuskette | Typischer Einsatz |
|---|---|---|
| **Dienstabgabe (Giveaway)** | `offen` → `beansprucht` → `freigegeben` → `angewendet` | Sie bieten einen Dienst allen berechtigten Mitgliedern der Dienstgruppe an. Wer zuerst übernimmt, reserviert den Dienst atomar (es kann immer nur eine Person übernehmen). |
| **Direkter 1:1-Tausch** | `gezielt` → `angenommen` → `freigegeben` → `angewendet` | Sie wählen eine bestimmte Kollegin bzw. einen bestimmten Kollegen und bieten Ihren Dienst gegen einen ihrer Dienste an. Nach deren Annahme geht der Tausch in die Planer-Freigabe. |

Im Dialog **Dienst anbieten** wählen Sie zwischen **Abgabe (Pool)** und **Direktvorschlag** an einen benannten Kollegen. Solange ein Tausch noch nicht angewendet wurde, können Sie eigene Angebote jederzeit **zurückziehen**. Nach der Planer-Freigabe und Anwendung wird der Dienstplan aktualisiert und eine neue Planversion (`swap_apply`) gespeichert — auch wenn die Dienstgruppe bereits **veröffentlicht** ist.

![Diensttausch-Marktplatz im Mitgliederbereich mit offenen Abgaben und eigenen Tauschanfragen (Screenshot in englischer Oberfläche)](../assets/member-swaps.png)

*Der Tauschmarkt auf `/my-planning?tab=shifts` mit offenen Abgaben und den Schaltflächen **Übernehmen**, **Ablehnen** und **Zurückziehen**. Der Screenshot zeigt die englische Oberfläche; die deutschen Bezeichnungen entsprechen dem Glossar.*

## Voraussetzungen und Hinweise

Nicht jeder Dienst kann jederzeit angeboten werden. Wenn ein Angebot nicht möglich ist, zeigt die Oberfläche den genauen Grund:

- **Plan noch im Entwurf:** Solange der Planungsstatus der Dienstgruppe **Entwurf** ist, bleiben die Angebot-Schaltflächen sichtbar, aber deaktiviert. Erst ab **Vorläufig** oder **Veröffentlicht** sind Tauschangebote möglich.
- **Vergangener Dienst:** Vergangene Dienste werden im Tauschmarkt nicht angezeigt und können daher nicht angeboten werden.
- **Fehlende Dienstgruppe oder unverknüpftes Konto:** Wählen Sie eine Dienstgruppe aus. Falls Ihr Login noch nicht mit einem Teammitglied-Profil verknüpft ist, wenden Sie sich an einen Administrator.

## Zulässigkeit und Prüfregeln

Bevor ein Tausch angeboten, übernommen oder angenommen werden kann, prüft Shift Planner automatisch die Zulässigkeit über ein Datumsfenster (auch über Monatsgrenzen hinweg):

- **Dienstgruppen- und Vorlagen-Berechtigung:** Nur Personen, die zum Dienstdatum eine aktive Mitgliedschaft in einer abdeckenden Dienstgruppe haben und die Vorlagen-Regeln (z. B. Eigenschaften, No-Gos) erfüllen, erscheinen als mögliche Übernehmende.
- **Gesetzliche Arbeitszeitregeln über alle Dienstgruppen:** Ruhezeiten, tägliche Höchstgrenzen und aufeinanderfolgende Arbeitstage werden über **alle** Dienstgruppen geprüft, in denen die Person eingeteilt ist. Dadurch können Ruhezeiten nicht durch einen Tausch zwischen zwei Gruppen umgangen werden.
- **Fehler vs. Warnungen:** Verstöße mit Schweregrad **Fehler** (`error`) blockieren den Schritt und nennen die konkrete Regel. **Warnungen** (`warning`) erlauben den Antrag und werden dem Planer zur Prüfung in der Freigabe-Warteschlange angezeigt.
- **Sortierung nach Fairness:** Vorschlagslisten für mögliche Übernehmende werden anhand der dienstspezifischen Fairness-Abweichung sortiert (unterversorgte Personen zuerst).

## Benachrichtigungen und automatischer Ablauf

Shift Planner informiert Beteiligte direkt über das Glockensymbol in der Kopfzeile (In-App-Postfach) sowie optional per E-Mail:

- **Offene Dienstabgaben:** Berechtigte Mitglieder erhalten eine Benachrichtigung (standardmäßig In-App sofort, E-Mail deaktiviert oder als Tagesübersicht; innerhalb von 7 Tagen vor dem Dienst sofort).
- **Direkte Tauschanfragen, Übernahmen, Freigaben, Ablehnungen und Anwendungen:** Direkt Beteiligte sowie zuständige Planerinnen und Planer bei Freigabeanfragen werden sofort informiert.
- **Ablaufwarnung und automatischer Ablauf:** Drei Tage vor dem Dienstdatum erhalten Beteiligte (und bei offener Freigabe die Planung) eine Ablaufwarnung. Nach Verstreichen des Dienstdatums laufen offene Tauschanfragen automatisch ab.
- **Einstellungen:** Unter **Einstellungen** → **Benachrichtigungen** legen Sie pro Kategorie In-App, E-Mail und Zustellart (**Sofort** oder **Tagesübersicht**) fest. Benachrichtigungen sind streng empfängerprivat; Administratoren können fremde Postfächer nicht einsehen.
