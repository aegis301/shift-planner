# Account, Sign-In & Onboarding

[Deutsche Version](../de/01-getting-started.md) · [Overview & Roles](./index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

This chapter explains how to create an account, sign in, join or create an organization, and switch between multiple organizations.

## Global Account and Sign-In

Shift Planner separates your **global account** (`Account`, identified by email address and password) from your **organization memberships** (`User`). Each membership has its own role.

- Open `/login` and sign in with **Email** and **Password**.
- The sign-in page does not ask for an organization code.
- After sign-in, Shift Planner takes you to the start page of your active role: the **Workbench** (`/` or `/planning`) for administrators and planners, the **Member area** (`/my`) for team-member-only users, and `/pending-onboarding` for applicants.
- The **Create account** link leads to registration. Forgot your password? Contact an administrator of your organization.

![Shift Planner sign-in page with the Email and Password fields](../assets/login.png)

*The sign-in page (`/login`).*

## Registration and Onboarding

If you do not have an account yet, click **Create account** on `/login` (or open `/register` directly).

1. Enter **Email**, **Password** (at least 8 characters), and **Confirm password**, then click **Create account and sign in**.
2. You are now signed in with an account session and redirected to `/onboarding`.
3. On `/onboarding` there are two sections:
   - **New organization:** Enter **Organization name** and **Code (URL-safe)**, then click **Create organization**. You immediately become an administrator of that organization. The direct path is `/register/create`.
   - **Existing organization:** Enter the **Organization code** and click **Look up code**. On a match, the page shows “Found” with the organization name. Then enter **First name**, **Last name**, and optionally a **Message to admins**, and click **Submit request and create account**. The direct path is `/register/join`.

![Account registration page for creating a global account](../assets/register-onboarding.png)

*The registration page (`/register`). On `/onboarding`, you then create an organization or request to join an existing one.*

## Applicant Waiting State

After a join request, your membership in that organization starts with the **Applicant** (`applicant`) role, and you land on `/pending-onboarding`.

- While the request is pending, you have no access to the Workbench or the Member area.
- An administrator handles the request under **Team management** → **Join requests** (`/organization/team/requests`). They can onboard you as a new team member or link your login to an existing team member who has no login yet. Your role then changes to **Team member**.
- If the request was rejected or withdrawn, use **Send new request** on `/pending-onboarding` to apply again. You can withdraw an open request there with **Withdraw request**.

## Invites vs. Join Requests

There are two separate ways to join an existing organization:

| Path | Initiated by | Flow |
|---|---|---|
| **Join request** | You, via `/onboarding`, `/register/join`, or **Settings** | Requires the organization code and is approved by an administrator under **Team management** → **Join requests**. |
| **Invite** | An administrator under **Team management** → **Organization**, in the **Invites** section | The invited email address sees the invitation under **Settings** in **Organization invitations** and can answer with **Accept** or **Decline**. If team profile details are still missing, a form appears; fill it in and tap **Accept** again. |

## Multi-Organization Accounts

A single email address can belong to any number of organizations, for example two departments or two hospital sites.

- **Fixed selection at sign-in:** With several memberships, sign-in always picks the same active organization: alphabetically by organization code, with ties broken by membership ID.
- **Switching from the header:** Once you belong to more than one organization, the **Switch organization** button appears in the top bar and shows the active organization's name. The **Organization** menu lists all organizations with their roles; the active one is marked **Current**.
- **Switching on Settings:** In the **Organizations** section, click **Switch** next to another organization.
- **Adding an organization:** On **Settings** you can **Create your own organization** (button **Create organization and switch**; you become its administrator) or, under **Join another organization**, request to join an existing one. For the latter, enter the code, confirm it with **Look up code**, and confirm with your password. The session then switches to the new membership as an applicant and waits on `/pending-onboarding` until an administrator approves it.

![Open Switch organization menu in the top header showing two organizations](../assets/org-switcher-menu.png)

*The **Switch organization** menu in the header lists every organization linked to your account. The active organization is marked. The screenshot shows the English interface.*
