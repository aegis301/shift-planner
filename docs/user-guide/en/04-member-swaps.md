# Shift Swaps & Giveaways

[Deutsche Version](../de/04-member-swaps.md) · [Overview & Roles](./index.md) · [Terminology Glossary (DE ↔ EN)](../GLOSSARY.md)

Through **Shift swaps** on `/my-planning?tab=shifts` (or directly from one of your own cells on the **Final roster** tab), you can give away a duty to your shift group or propose a direct 1:1 exchange with a specific colleague.

## Giveaway vs. Direct 1:1 Exchange

Shift Planner supports two swap workflows:

| Workflow | Status progression | Typical use |
|---|---|---|
| **Giveaway** | `open` → `claimed` → `approved` → `applied` | Offer a duty to all eligible members of the shift group. Claiming is atomic, so if two colleagues tap at the same time, only one claim succeeds. |
| **Direct 1:1 exchange** | `targeted` → `accepted` → `approved` → `applied` | Pick a specific colleague and offer your duty in exchange for one of theirs. Once they accept, the request moves to planner approval. |

In the **Offer a duty** dialog, choose **Giveaway (pool)** or **Direct proposal** to a named teammate. You can **withdraw** your own request before it is applied. When a planner approves and applies a swap, the roster is updated and a new immutable plan version (`swap_apply`) is recorded — even if the shift group is already **Published**.

![Shift-swap marketplace in the Member area showing open giveaways and own swap requests](../assets/member-swaps.png)

*The **Swap marketplace** on `/my-planning?tab=shifts`, with open giveaways and the **Claim**, **Decline**, and **Withdraw** buttons.*

## Offer Restrictions and Status Notices

Not every duty can be offered at every moment. When offering is unavailable, the interface names the exact reason:

- **Plan still in Draft:** While the shift group is in **Draft** status, offer buttons remain visible but disabled. Swaps open once the plan is **Preliminary** or **Published**.
- **Past shift:** Past duties are not listed, so they cannot be offered.
- **Missing shift group or unlinked account:** Select a shift group first. If your login is not yet linked to a team-member profile, contact an administrator.

## Eligibility and Legality Checks

Before a swap can be opened, claimed, or accepted, Shift Planner automatically evaluates legality across a date window (including across month boundaries):

- **Group and template eligibility:** Only colleagues with an active membership stint on the duty date who satisfy template constraints (such as property requirements and no-gos) appear as eligible candidates.
- **Cross-group statutory working-time rules:** Rest periods, daily caps, and consecutive working days are checked across **every** shift group a person holds duties in, so statutory limits cannot be bypassed across groups.
- **Errors vs. warnings:** Findings with severity **error** block the transition and name the violated rule. **Warning** findings allow the request and are attached for the planner to review in the approval queue.
- **Fairness ranking:** Candidate lists are ranked by slot-relevant fairness deviation (under-served colleagues first).

## Notifications and Automatic Expiry

Shift Planner informs participants through the bell icon in the header (in-app inbox) and optionally by email:

- **Open giveaways:** Eligible members receive a notification (by default in-app immediate, email off or daily digest; urgent duties within 7 days bypass the digest).
- **Direct proposals, claims, approvals, rejections, and applications:** Direct participants — and scoped planners when approval is needed — are notified immediately.
- **Expiry warning and automatic expiry:** Three days before the duty date, participants (and scoped planners when approval is pending) receive an expiry warning. Once the duty date passes, unresolved requests expire automatically.
- **Preferences:** Under **Settings** → **Notifications**, configure in-app, email, and delivery mode (**Immediate** or **Daily digest**) per category. Notifications are strictly recipient-private; administrators cannot browse another person's inbox.
