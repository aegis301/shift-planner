# Shift Planner User Guide / Benutzerhandbuch

Choose your language / Sprache wählen:

- **[Deutsch (DE)](./de/index.md)** — Übersicht, Rollen und Handbuch auf Deutsch
- **[English (EN)](./en/index.md)** — Overview, roles, and guide in English

## Shared Resources

- **[Terminology Glossary (DE ↔ EN)](./GLOSSARY.md)** — Canonical German and English UI terms aligned with `packages/i18n/`.

## Screenshots & Validation

Screenshots are captured once in English in [`docs/user-guide/assets/`](./assets/) and shared by both the German and English guides.

```bash
npm run docs:check
```

To regenerate screenshots against a running local Docker Compose stack:

```bash
docker compose exec -e E2E_SEED_PASSWORD=local-e2e-password backend python -m app.scripts.seed_docs
E2E_SEED_PASSWORD=local-e2e-password npm run docs:screenshots
```
