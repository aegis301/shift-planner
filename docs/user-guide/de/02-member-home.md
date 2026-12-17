# Mitglieder-Startseite

[English version](../en/02-member-home.md) · [Übersicht & Rollen](./index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

Die Mitglieder-Startseite (`/my`) ist die Standard-Startseite für reine Teammitglieder. Sie bündelt die nächsten Dienste, offene Diensttausch-Aktionen und offene Wunschphasen in einer mobiloptimierten Ansicht.

## Aufbau der Startseite

Auf `/my` sehen Sie die wichtigsten Informationen für den aktuellen Planungsstand auf einen Blick:

- **Offene Wunschphase:** Solange ein Planungsmonat in einer Ihrer Dienstgruppen im Status **Entwurf** ist, zeigt eine Karte den Hinweis „Wünsche sind noch offen für YYYY-MM.“ und führt direkt zum Tab **Wünsche** auf `/my-planning`.
- **Offene Tausche:** Wenn Diensttausch-Anfragen Ihre Aufmerksamkeit erfordern (zum Beispiel offene Abgaben oder gezielte Tauschanfragen an Sie), zeigt eine Karte die Anzahl und führt direkt zu `/my-planning?tab=shifts`.
- **Nächste Dienste:** Zeigt Ihre nächsten fünf anstehenden Dienste mit Datum, Dienstart und Zeitraum in der Zeitzone Ihrer Organisation.
- **Meine Stunden:** Am unteren Ende der Seite führt ein Direktlink zu Ihrem persönlichen Stundenkonto (`/my-hours`).

![Mitglieder-Startseite auf dem Smartphone mit Abschnitt „Nächste Dienste“ und unterer Navigationsleiste (Screenshot in englischer Oberfläche)](../assets/member-home.png)

*Die Mitglieder-Startseite (`/my`) auf dem Smartphone. Der Screenshot zeigt den Leerzustand „Keine anstehenden Schichten in den nächsten Wochen“, weil die Testdaten für das aktuelle Datum keine kommenden Dienste enthalten. Er zeigt die englische Oberfläche.*

## Dienstgruppen-Auswahl

Wenn Sie nur einer Dienstgruppe angehören, wird diese automatisch vorausgewählt.

Gehören Sie mehreren Dienstgruppen an, erscheint oben auf `/my` die Auswahl **Dienstgruppe**:

- Wählen Sie eine bestimmte Dienstgruppe, um **Nächste Dienste** und **Offene Tausche** auf diese Gruppe zu filtern.
- Lassen Sie die Auswahl leer, um Einträge aus allen Ihren Dienstgruppen gemeinsam anzuzeigen.
- Die gewählte Dienstgruppe wird beim Wechsel zu `/my-planning` oder `/my-hours` als URL-Parameter (`?shiftGroup=`) mitgenommen.

## Navigation im Mitgliederbereich

Auf Smartphones (`375 px`) steuern Sie den Mitgliederbereich über die feste untere Navigationsleiste mit fünf Bereichen:

| Tab | Ziel | Zweck |
|---|---|---|
| **Start** | `/my` | Übersicht über nächste Dienste, offene Tausche und offene Wunschphasen. |
| **Wünsche** | `/my-planning` | Tagesstatus, Kommentare, Dienstwünsche und No-Gos eintragen. |
| **Dienste** | `/my-planning?tab=roster` | Vorläufigen oder veröffentlichten Dienstplan der Dienstgruppe lesen. |
| **Tausch** | `/my-planning?tab=shifts` | Eigene Schichten, Diensttätigkeit und Diensttausch-Marktplatz. |
| **Profil** | `/profile` | Name, Spitzname, Präferenzen, Eigenschaften, wiederkehrende Muster und Einwilligungen. |

Zusätzlich erreichen Sie **Meine Stunden** (`/my-hours`) auf Smartphones über das Uhr-Symbol in der oberen Kopfleiste (und auf breiteren Bildschirmen über die linke Seitenleiste). Wenn Ihr Konto außerdem Planer- oder Administrator-Rechte besitzt, wechseln Sie über das Kontomenü oben rechts jederzeit in den **Planungsbereich**.
