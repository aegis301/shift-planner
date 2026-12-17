# Konto, Anmeldung & Onboarding

[English version](../en/01-getting-started.md) · [Übersicht & Rollen](./index.md) · [Begriffsglossar (DE ↔ EN)](../GLOSSARY.md)

Dieses Kapitel erklärt, wie Sie ein Konto anlegen, sich anmelden, einer Organisation beitreten oder eine neue Organisation gründen und zwischen mehreren Organisationen wechseln.

## Globales Konto und Anmeldung

Shift Planner trennt Ihr **globales Konto** (`Account`, identifiziert über E-Mail-Adresse und Passwort) von Ihren **Organisations-Mitgliedschaften** (`User`). Jede Mitgliedschaft hat eine eigene Rolle.

- Öffnen Sie `/login` und melden Sie sich mit **E-Mail** und **Passwort** an.
- Die Anmeldeseite fragt keinen Organisationscode ab.
- Nach der Anmeldung leitet Shift Planner Sie zur Startseite Ihrer aktiven Rolle weiter: **Planungsbereich** (`/` oder `/planning`) für Administratoren und Planer, **Mitgliederbereich** (`/my`) für reine Teammitglieder und `/pending-onboarding` für Bewerber.
- Der Link **Konto erstellen** führt zur Registrierung. Passwort vergessen? Wenden Sie sich an einen Administrator Ihrer Organisation.

![Anmeldeseite von Shift Planner mit den Feldern E-Mail und Passwort (Screenshot in englischer Oberfläche)](../assets/login.png)

*Die Anmeldeseite (`/login`). Der Screenshot zeigt die englische Oberfläche; die deutschen Bezeichnungen entsprechen dem Glossar.*

## Registrierung und Onboarding

Wenn Sie noch kein Konto haben, klicken Sie auf `/login` auf **Konto erstellen** (oder öffnen Sie direkt `/register`).

1. Geben Sie **E-Mail**, **Passwort** (mindestens 8 Zeichen) und **Passwort wiederholen** ein und klicken Sie auf **Konto anlegen und anmelden**.
2. Sie sind danach mit einer Konto-Sitzung angemeldet und werden zu `/onboarding` weitergeleitet.
3. Auf `/onboarding` gibt es zwei Abschnitte:
   - **Neue Organisation:** Geben Sie **Organisationsname** und **Code (URL-freundlich)** ein und klicken Sie auf **Organisation anlegen**. Sie werden sofort Administrator dieser Organisation. Der direkte Weg ist `/register/create`.
   - **Bestehende Organisation:** Geben Sie den **Organisations-Code** ein und klicken Sie auf **Code prüfen**. Bei Treffer erscheint „Gefunden“ mit dem Namen der Organisation. Anschließend tragen Sie **Vorname**, **Nachname** und optional eine **Nachricht an die Admins** ein und klicken auf **Anfrage senden und Konto erstellen**. Der direkte Weg ist `/register/join`.

![Registrierungsseite zum Anlegen eines globalen Kontos (Screenshot in englischer Oberfläche)](../assets/register-onboarding.png)

*Die Registrierungsseite (`/register`). Auf `/onboarding` legen Sie danach eine Organisation an oder beantragen den Beitritt zu einer bestehenden.*

## Wartestatus als Bewerber

Nach einer Beitrittsanfrage hat Ihre Mitgliedschaft in dieser Organisation zunächst die Rolle **Bewerber** (`applicant`). Sie landen auf `/pending-onboarding`.

- Solange die Anfrage offen ist, haben Sie noch keinen Zugriff auf den Planungs- oder Mitgliederbereich.
- Ein Administrator bearbeitet die Anfrage unter **Teamverwaltung** → **Beitrittsanfragen** (`/organization/team/requests`). Er kann ein neues Teammitglied-Profil anlegen oder Ihren Login mit einem bestehenden Teammitglied ohne Login verknüpfen. Danach wechselt Ihre Rolle zu **Teammitglied**.
- Wurde die Anfrage abgelehnt oder haben Sie sie zurückgezogen, können Sie auf `/pending-onboarding` mit **Neue Anfrage senden** erneut einen Antrag stellen. Eine offene Anfrage können Sie dort mit **Anfrage zurückziehen** beenden.

## Einladungen vs. Beitrittsanfragen

Es gibt zwei getrennte Wege, einer Organisation beizutreten:

| Weg | Ausgelöst durch | Ablauf |
|---|---|---|
| **Beitrittsanfrage** | Die Person selbst über `/onboarding`, `/register/join` oder **Einstellungen** | Benötigt den Organisations-Code und wird von einem Administrator unter **Teamverwaltung** → **Beitrittsanfragen** freigegeben. |
| **Einladung** | Ein Administrator unter **Teamverwaltung** → **Organisation** im Abschnitt **Einladungen** | Die eingeladene E-Mail-Adresse sieht die Einladung unter **Einstellungen** im Bereich **Einladungen in Organisationen** und kann sie mit **Annehmen** oder **Ablehnen** beantworten. Fehlen noch Angaben zum Teamprofil, erscheint ein Formular; danach tippen Sie erneut auf **Annehmen**. |

## Mehrere Organisationen nutzen

Mit einer E-Mail-Adresse können Sie Mitglied in beliebig vielen Organisationen sein, zum Beispiel in zwei Abteilungen oder an zwei Standorten.

- **Feste Auswahl beim Anmelden:** Haben Sie mehrere Mitgliedschaften, wählt Shift Planner beim Anmelden immer dieselbe aktive Organisation: alphabetisch nach Organisations-Code, bei Gleichstand nach Mitgliedschafts-ID.
- **Wechseln über die Kopfleiste:** Sobald Sie mehr als einer Organisation angehören, erscheint oben die Schaltfläche **Organisation wechseln** mit dem Namen der aktiven Organisation. Das Menü **Organisation** listet alle Organisationen mit Rolle; die aktive ist als **Aktiv** markiert.
- **Wechseln unter Einstellungen:** Im Abschnitt **Organisationen** klicken Sie bei einer anderen Organisation auf **Wechseln**.
- **Weitere Organisation hinzufügen:** Unter **Einstellungen** können Sie **Eigene Organisation anlegen** (Schaltfläche **Organisation erstellen und wechseln**; Sie werden dort Administrator) oder unter **Weitere Organisation** einen Beitritt beantragen. Dafür geben Sie den Code ein, prüfen ihn mit **Code prüfen** und bestätigen mit Ihrem Passwort. Die Sitzung wechselt dann in die neue Mitgliedschaft als Bewerber, bis ein Administrator freigibt.

![Geöffnetes Menü „Organisation wechseln“ in der Kopfleiste mit zwei Organisationen (Screenshot in englischer Oberfläche)](../assets/org-switcher-menu.png)

*Das Menü **Organisation wechseln** in der Kopfleiste zeigt alle Organisationen Ihres Kontos. Die aktive Organisation ist markiert. Der Screenshot zeigt die englische Oberfläche.*
