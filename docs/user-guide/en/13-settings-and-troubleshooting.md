# Settings, Shortcuts & Troubleshooting

[Deutsche Version](../de/13-settings-and-troubleshooting.md) · [Overview & Roles](./index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

This chapter covers the account settings on `/settings`, the complete Workbench keyboard shortcut reference, and answers to common questions.

## Settings (`/settings`)

Open **Settings** from the account menu in the top-right corner. The page works at every screen width.

![Settings page showing language, organizations, signed-in devices, password change, and account deletion](../assets/settings.png)

*The **Settings** page (`/settings`).*

### Language (DE / EN)

- On the **Language** card, the button (`DE` / `EN`) switches the interface language.
- The account menu in the top-right corner offers the same switch as **Language: DE** or **Language: EN**.
- Switching language translates application text only. Organization-defined names such as shift groups, shift types, and day-status labels stay as your administrator entered them.

### Organizations and Invitations

- **Organization invitations:** If an administrator invited your email address, a card at the top of `/settings` offers **Accept** and **Decline**.
- **Organizations:** The list shows every membership on your account with its name, organization code, role, and ID. Click **Switch** on another organization to change to it. The active organization is marked **Current**.
- **Create your own organization** and **Join another organization** follow directly below (see [Multi-Organization Accounts](./01-getting-started.md#multi-organization-accounts)).

### Signed-In Devices

- The **Signed-in devices** card lists apps that signed in with a device token. The device you are using is marked **This device**.
- Click **Sign out** next to a device to end its session. The device's next request is rejected immediately.

### Changing Your Password

- Enter **Current password**, **New password** (at least 8 characters), and **Confirm new password**, then click **Save password**.
- The password belongs to your global account, so the change applies to **all** of your organization memberships at once.
- Existing browser sessions stay valid until the cookie expires. All device sessions end immediately.

### Deleting Your Account

- At the bottom of `/settings`, enter your password under **Password to confirm** and click **Delete my account permanently**.
- This removes the global account and **all** organization memberships. Linked team profiles lose their login.
- **Sole-administrator safeguard:** If you are the **only administrator** of an organization, deletion is refused. Make another person an administrator first, or delete the organization under **Team management** → **Organization** in the **Delete organization** section.

## Workbench Keyboard Shortcuts

The shortcuts apply in the Planner Workbench. Press `?` in the app at any time to show them. This table mirrors `frontend/lib/shortcuts.ts`.

| Shortcut | Action |
|---|---|
| `Ctrl/Cmd+K` | Open commands |
| `?` | Show keyboard shortcuts |
| `[` | Previous month |
| `]` | Next month |
| `g w` | Wishes |
| `g r` | Roster |
| `g a` | Analysis |
| `i` | Toggle inspector |
| `Esc` | Clear selection |
| `Arrow keys` | Move in the roster |
| `Shift+Arrows` | Extend the range |
| `Shift+Space` | Select row |
| `Ctrl/Cmd+Space` | Select column |
| `Ctrl/Cmd+A` | Select all |
| `Enter` | Edit cell |
| `Delete` | Clear range |
| `Ctrl/Cmd+D` | Fill down |
| `Ctrl/Cmd+R` | Fill right |
| `Ctrl/Cmd+C` | Copy range |
| `Ctrl/Cmd+V` | Paste range |
| `Ctrl/Cmd+Z` | Undo |
| `Ctrl/Cmd+Y` | Redo |
| `Arrow keys` *(on split divider)* | Move divider by 16 px |
| `Shift+Arrows` *(on split divider)* | Move divider by 64 px |
| `Home/End` *(on split divider)* | Move divider to minimum or maximum |
| `Enter` *(on split divider)* | Collapse or restore the pane at the divider |

## Troubleshooting & FAQ

### Forgot your password: is there an email reset link?

No. Shift Planner does not send reset emails. Contact an administrator of your organization. They open **Team management** → **Team members**, click your row in the staff directory, and choose **Reset password**. The new password applies to every organization on your account, and active device sessions end.

### Why does a notice about screen size appear?

The Workbench is designed for desktop screens and is usable from `1024 px` wide. Below that width, the notice **This area is designed for larger screens.** appears with the buttons **Open the member area** and **Continue anyway**. For planning and administration, use a desktop or a tablet in landscape orientation.

### Why is "Offer swap" disabled?

The swap action names the missing prerequisite, either on the duty itself or in a banner:

- **Plan in draft:** Offers open only once the shift group's plan is **Preliminary** or **Published**.
- **Past duty:** Duties in the past cannot be offered.
- **No shift group selected:** The swap marketplace shows open offers only after you select a shift group.
- **No linked team member:** Your login is not yet linked to a person on the team. An administrator must link it under **Team management**.

### Why can't I edit, sync, or regenerate a published plan?

When a shift group's plan for a month is **Published**, the Requests matrix, the Final roster, template sync, and roster regeneration are locked so the team can rely on the schedule. To make changes, set that shift group's plan back to **Preliminary**. Approved swaps can still be applied to a published plan; this creates a new plan version automatically.

### Why do statutory working time (ArbZG) and tariff credit (TV-Ärzte) differ for the same duty?

Statutory working time and tariff credit are deliberately **two separate numbers** and are never added together. For example, a 24-hour on-call duty (*Bereitschaftsdienst*) counts **100%** (24 h) toward the ArbZG limits, but at Stufe I it earns **60%** (14.4 h) on the hours ledger. Both numbers appear separately in the Hours ledger and the Compliance report.

### I was removed from an organization. How do I get back in?

After removal, you can no longer sign in to that organization. If it was your only membership, your global account was removed too. Register again under **Create account** and choose **Existing organization**. If you still have memberships elsewhere, sign in normally and submit a new join request under **Settings**.
