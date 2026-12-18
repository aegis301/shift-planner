---
title: "Membership invites are on the organization page, not the join requests page"
labels: docs, frontend, admin
type: docs fix
---

## Type

Docs fix (recommended), with an optional small UI pointer on the requests page.

## Current behaviour

- `/organization/team/organization` (`frontend/components/OrganizationManagementPanel.tsx`, section `orgManagementInvites` at line 422) lists membership invites with `GET|POST|DELETE /api/v1/organization/invites`.
- `/organization/team/requests` (`frontend/app/(workbench)/organization/team/requests/page.tsx`, rendering `frontend/components/JoinRequestsAdminPanel.tsx`) shows the organization code (`organizationCodeLabel`, line 139) and pending join requests (`/api/v1/organization/join-requests?status=pending`). It has no invite control.

An admin looking for "invite someone" on the requests page will not find it.

## Expected behaviour

`AGENTS.md` (**Registration and org codes**) says admin membership invites use `POST /api/v1/organization/invites` and that `/api/v1/auth/me/organization-invites` "is separate from `organization_join_requests`". The two flows are intentionally different: an invite is an admin-initiated offer, and a join request is a person-initiated application. Invites therefore belong with organization management, and join requests belong with the requests queue. The placement is correct per the design. What is missing is the explanation for admins.

## Options

**Option A (recommended): docs fix.** Keep invites on `/organization/team/organization` and join requests on `/organization/team/requests`. Document the split in the admin guide, with one sentence per page that explains which flow it covers. Optionally add a link on the requests page to the organization page's invite section. Why: it matches the separation in `AGENTS.md`, it needs no backend change, and it fixes the misunderstanding that caused the report.

**Option B: UI fix.** Move membership invites onto the requests page, so both admission flows sit in one queue. Tradeoff: it contradicts the separation described in `AGENTS.md`, moves a working surface, and changes the route the organization page documents.

## Affected docs

- `docs/user-guide/en/11-admin-team-and-contracts.md` and `docs/user-guide/de/11-admin-team-and-contracts.md` (Team section, join requests and invites; merged in PR #171)
- `docs/user-guide/en/13-settings-and-troubleshooting.md` and `docs/user-guide/de/13-settings-and-troubleshooting.md` (organization code and joining)
