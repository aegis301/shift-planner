# My Profile & Recurring Patterns

[Deutsche Version](../de/06-member-profile.md) · [Overview & Roles](./index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

Under **My profile** (`/profile`), you maintain your personal planning details, self-editable custom properties, and recurring planning patterns, and review your opt-out consents and duty-activity purpose acknowledgement.

## Personal Details and Planning Preferences

In the top form, you can edit your team-member profile fields:

- **First name and Last name:** Full name as shown in the staff directory and admin pickers.
- **Nickname (optional, up to 64 characters):** When set, the wishes matrix, final roster, validation, workload table, and exports display your nickname instead of your last name.
- **Email and Notes:** Contact email and general profile note.
- **Employment percentage:** Shown read-only here; dated employment periods are managed by administrators.
- **Planning preferences:** Free-text preferences shown to planners in every month's matrix (for example, regular childcare commitments).

![Member profile page on a phone showing name, nickname, preferences, and profile sections](../assets/member-profile.png)

*The profile page (`/profile`) on a phone.*

## Custom Properties

If your organization defines custom team-member properties (such as qualifications or board certification), they appear in the **Properties** section.

- Properties marked as editable by team members can be updated directly here.
- Read-only properties are maintained by administrators in Team management.

## Recurring Planning Patterns

In the **Recurring planning patterns** section, you configure rules that repeat every month:

- **Recurring weekday status (`recurring_weekday_status`):** Automatically fills chosen weekdays with a day status in the wishes matrix (for example, *Forschung* every Wednesday).
- **ISO week cycle (`iso_week_cycle`):** Defines a multi-week on/off cycle anchored to a start week (optionally weekday-only and with an option to allow weekend roster assignments). Writes the configured day status on off weeks/days in the wishes matrix and can act as info, warning, or error during roster validation depending on organization policy.
- **Avoid time window (`avoid_time_window`):** Lists one or more time windows that appear purely as **info** hints on the roster and never block an assignment.

## Opt-Out Consents (Read-Only)

The **Opt-out consents** section displays your dated working-time opt-out records as entered by administrators.

- Consents are immutable records with effective dates and a weekly cap.
- Updates or revocations are handled by an administrator; revoking a consent never rewrites already published plan versions.

## Duty Activity Purpose

In the **Duty activity purpose** section, you read your organization's purpose statement for recording duty-activity episodes and confirm it once with **I acknowledge the purpose**. Capture on `/my-planning` is enabled once you have acknowledged it.
