---
opened: 2026-12-16
landed: 2026-12-16
---

# F001 · The demo-prep changes are committed and live on atlas.ledgestack.com

## Outcome

The demo preparation waiting in the working tree is committed, reviewed and deployed, so the hosted demo at `atlas.ledgestack.com` is the version the GM will see. Nothing about the demo depends on uncommitted local state.

## Scope

- The uncommitted changes on `experiment/limen-init`: the domain move from `atlas.eleadersnetwork.com` to `atlas.ledgestack.com` (render.yaml, DEPLOY, GM_DEMO, ONBOARDING, ARCHITECTURE), the agent model update to `claude-sonnet-5-5`, wording changes across the Partner Sales screens, the login page and the acceptance tests, and the presentation deck.
- Split into commits by concern; the Limen scaffolding (`spec/`, `.agents/limen/`, `.gitignore`) is its own commit.
- Deploy through Render and confirm the custom domain serves the new build.

## Out of scope

- New features or behaviour changes beyond what is already in the working tree.
- Fixing #18; that is F002.
- Office lock files (`docs/~$*.pptx`), `.pi/`, `.omp/` and `.tmp/deck2026/`; they are not committed.

## Acceptance

- `git status` shows no demo-prep changes left uncommitted.
- What CI runs passes: pytest, ruff, mypy and the frontend build.
- `https://atlas.ledgestack.com` loads, both demonstration logins sign in, and the Partner Sales screens show the new wording.
- The deploy happens well before the presentation, since a deploy resets the simulation to its seed.

## Notes

- Removing the on-screen "Fictional" labels is deliberate: docs/adr/0003-demo-without-fictional-labels.md. Commit the ADR with the label changes.
