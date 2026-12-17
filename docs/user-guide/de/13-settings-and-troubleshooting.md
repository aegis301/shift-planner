# Einstellungen, Tastenkürzel & Fehlerbehebung

[English version](../en/13-settings-and-troubleshooting.md) · [Übersicht & Rollen](./index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

Dieses Kapitel beschreibt die Kontoeinstellungen auf `/settings`, die vollständige Tastenkürzel-Referenz für den Planungsbereich und Antworten auf häufige Fragen.

## Einstellungen (`/settings`)

Öffnen Sie **Einstellungen** über das Kontomenü oben rechts. Die Seite funktioniert auf allen Bildschirmgrößen.

![Einstellungsseite mit Sprache, Organisationen, angemeldeten Geräten, Passwortwechsel und Kontolöschung (Screenshot in englischer Oberfläche)](../assets/settings.png)

*Die Seite **Einstellungen** (`/settings`). Der Screenshot zeigt die englische Oberfläche; die deutschen Bezeichnungen entsprechen dem Glossar.*

### Sprache (DE / EN)

- Auf der Karte **Sprache** wechselt die Schaltfläche (`DE` / `EN`) die Oberflächensprache.
- Dasselbe finden Sie im Kontomenü oben rechts unter **Sprache: DE** bzw. **Sprache: EN**.
- Der Sprachwechsel übersetzt nur Texte der Anwendung. Organisationsspezifische Namen wie Dienstgruppen, Dienstarten und Tagesstatus bleiben so, wie der Administrator sie eingetragen hat.

### Organisationen und Einladungen

- **Einladungen in Organisationen:** Hat ein Administrator Ihre E-Mail-Adresse eingeladen, erscheint oben auf `/settings` eine Karte mit **Annehmen** und **Ablehnen**.
- **Organisationen:** Die Liste zeigt alle Ihre Mitgliedschaften mit Name, Organisations-Code, Rolle und ID. Bei einer anderen Organisation wechseln Sie mit **Wechseln**. Die aktive Organisation ist mit **Aktiv** markiert.
- **Eigene Organisation anlegen** und **Weitere Organisation** stehen direkt darunter (siehe [Mehrere Organisationen nutzen](./01-getting-started.md#mehrere-organisationen-nutzen)).

### Angemeldete Geräte

- Die Karte **Angemeldete Geräte** listet die Apps, die sich mit einem Geräte-Token angemeldet haben. Das Gerät, das Sie gerade verwenden, ist mit **Dieses Gerät** markiert.
- Mit **Abmelden** beenden Sie die Sitzung eines Geräts. Der nächste Zugriff dieses Geräts wird sofort abgewiesen.

### Passwort ändern

- Geben Sie **Aktuelles Passwort**, **Neues Passwort** (mindestens 8 Zeichen) und **Neues Passwort bestätigen** ein und klicken Sie auf **Passwort speichern**.
- Das Passwort gehört zum globalen Konto. Die Änderung gilt daher sofort für **alle** Ihre Organisations-Mitgliedschaften.
- Bestehende Browser-Sitzungen bleiben bis zum Ablauf des Cookies gültig. Alle Geräte-Sitzungen werden dagegen sofort beendet.

### Konto löschen

- Ganz unten auf `/settings` löschen Sie Ihr globales Konto mit **Konto endgültig löschen**, nachdem Sie Ihr Passwort unter **Passwort zur Bestätigung** eingegeben haben.
- Dabei werden das globale Konto und **alle** Organisations-Mitgliedschaften entfernt. Verknüpfte Teamprofile verlieren nur ihren Login.
- **Schutz für die letzte Administration:** Sind Sie der **einzige Administrator** einer Organisation, wird die Löschung verweigert. Machen Sie zuerst eine andere Person zum Administrator oder löschen Sie die Organisation unter **Teamverwaltung** → **Organisation** im Abschnitt **Organisation löschen**.

## Tastenkürzel im Planungsbereich

Die Tastenkürzel gelten im Planungsbereich und lassen sich jederzeit mit `?` in der Anwendung anzeigen. Die Tabelle entspricht `frontend/lib/shortcuts.ts`.

| Tastenkürzel | Aktion |
|---|---|
| `Ctrl/Cmd+K` | Befehle öffnen |
| `?` | Tastenkürzel anzeigen |
| `[` | Vorheriger Monat |
| `]` | Nächster Monat |
| `g w` | Wünsche |
| `g r` | Dienstplan |
| `g a` | Analyse |
| `i` | Detailbereich umschalten |
| `Esc` | Auswahl aufheben |
| `Arrow keys` | Im Dienstplan bewegen |
| `Shift+Arrows` | Bereich erweitern |
| `Shift+Space` | Zeile auswählen |
| `Ctrl/Cmd+Space` | Spalte auswählen |
| `Ctrl/Cmd+A` | Alles auswählen |
| `Enter` | Zelle bearbeiten |
| `Delete` | Bereich leeren |
| `Ctrl/Cmd+D` | Nach unten ausfüllen |
| `Ctrl/Cmd+R` | Nach rechts ausfüllen |
| `Ctrl/Cmd+C` | Bereich kopieren |
| `Ctrl/Cmd+V` | Bereich einfügen |
| `Ctrl/Cmd+Z` | Rückgängig |
| `Ctrl/Cmd+Y` | Wiederholen |
| `Arrow keys` *(an der Trennlinie)* | Trennlinie um 16 px verschieben |
| `Shift+Arrows` *(an der Trennlinie)* | Trennlinie um 64 px verschieben |
| `Home/End` *(an der Trennlinie)* | Trennlinie auf Minimum oder Maximum |
| `Enter` *(an der Trennlinie)* | Bereich an der Trennlinie ein- oder ausklappen |

## Fehlerbehebung & häufige Fragen

### Passwort vergessen: Gibt es einen E-Mail-Link zum Zurücksetzen?

Nein. Shift Planner versendet keine Reset-E-Mails. Wenden Sie sich an einen Administrator Ihrer Organisation. Er öffnet **Teamverwaltung** → **Teammitglieder**, klickt Ihre Zeile im Personalverzeichnis an und wählt **Passwort zurücksetzen**. Das neue Passwort gilt für alle Organisationen dieses Kontos. Aktive Geräte-Sitzungen werden dabei beendet.

### Warum erscheint ein Hinweis zur Bildschirmgröße?

Der Planungsbereich ist für Desktop-Bildschirme gedacht und ab `1024 px` Breite nutzbar. Unterhalb dieser Breite erscheint der Hinweis **Dieser Bereich ist für größere Bildschirme gedacht.** mit den Schaltflächen **Zum Mitgliederbereich** und **Trotzdem weiter**. Für Planungs- und Verwaltungsaufgaben nutzen Sie am besten einen Desktop oder ein Tablet im Querformat.

### Warum ist „Tauschen anbieten“ deaktiviert?

Der Tausch zeigt den fehlenden Grund direkt an dem Dienst oder als Banner:

- **Plan im Entwurf:** Angebote sind erst möglich, wenn der Plan der Dienstgruppe **Vorläufig** oder **Veröffentlicht** ist.
- **Vergangener Dienst:** Vergangene Dienste können nicht mehr zum Tausch angeboten werden.
- **Keine Dienstgruppe ausgewählt:** Der Tauschmarkt zeigt offene Angebote erst, wenn eine Dienstgruppe gewählt ist.
- **Kein verknüpftes Teammitglied:** Ihr Login ist noch keiner Person im Team zugeordnet. Ein Administrator muss die Verknüpfung unter **Teamverwaltung** herstellen.

### Warum lässt sich ein veröffentlichter Plan nicht bearbeiten, synchronisieren oder neu erzeugen?

Ist der Plan einer Dienstgruppe für einen Monat **Veröffentlicht**, sind Wünsche-Matrix, Finaler Dienstplan, Vorlagen-Synchronisation und Neuerzeugung gesperrt, damit sich das Team auf den Plan verlassen kann. Setzen Sie den Status dieser Dienstgruppe zuerst auf **Vorläufig** zurück, dann lässt sich der Plan wieder bearbeiten. Genehmigte Tauschvorgänge können auch auf einem veröffentlichten Plan angewendet werden; dabei entsteht automatisch eine neue Planversion.

### Warum unterscheiden sich gesetzliche Arbeitszeit (ArbZG) und Tarifgutschrift (TV-Ärzte) bei demselben Dienst?

Gesetzliche Arbeitszeit und Tarifgutschrift sind bewusst **zwei getrennte Zahlen** und werden nie zu einer Zahl addiert. Ein 24-Stunden-Bereitschaftsdienst zählt zum Beispiel mit **100 %** (24 h) auf die ArbZG-Grenzen, wird aber nach Stufe I mit **60 %** (14,4 h) auf dem Stundenkonto gutgeschrieben. Beide Werte stehen im Stundenkonto und im Arbeitszeit-Bericht getrennt.

### Ich wurde aus einer Organisation entfernt. Wie komme ich wieder hinein?

Nach dem Entfernen können Sie sich für diese Organisation nicht mehr anmelden. War es Ihre einzige Mitgliedschaft, wurde auch das globale Konto entfernt. Registrieren Sie sich dann unter **Konto erstellen** neu und wählen Sie **Bestehende Organisation**. Haben Sie noch Mitgliedschaften in anderen Organisationen, melden Sie sich normal an und stellen unter **Einstellungen** einen neuen Beitrittsantrag.
