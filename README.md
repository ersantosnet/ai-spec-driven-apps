# AI Spec-Driven Apps (`ai-spec-driven-apps`)

Standalone, production-hardened web and Progressive Web Applications (PWAs) built using AI Spec-Driven Development workflows, designed for offline-first local `uv` development and scale-to-zero **Google Cloud Run** deployment.

## Repository Structure

```text
ai-spec-driven-apps/
├── apps/
│   ├── README.md                  # Full catalog of applications
│   └── stride/                    # Stride: goal-execution, habit-consistency & selective-accountability PWA (:8086)
├── tests/
│   └── test_repo_boundary.py      # Public repository hygiene and secret/path boundary guards
├── .github/workflows/ci.yml       # Offline CI (ruff, pytest, Node ES-module tests, deploy lint, boundary guards)
└── LICENSE                        # Apache License, Version 2.0
```

## Applications Catalog ([`apps/README.md`](apps/README.md))

| Application | Path | Local Port & Stack | Highlights |
| :--- | :--- | :--- | :--- |
| **Stride — Goal Execution, Consistency & Selective Accountability PWA** | [`apps/stride/`](apps/stride/README.md) | `127.0.0.1:8086` • Python `3.12`, FastAPI BFF, Vanilla ES-Module PWA, SQLite & Cloud Firestore, Cloud Run | 5-step Objective Architect, staged phases, 5 measure kinds, flexible habit frequencies, scheduled Checkpoints with 2×2 execution-vs-outcome diagnosis, 7-day Recovery Resets, If-Then obstacle plans, `0`–`100` discipline score, optional Vertex AI plan drafter (`ENABLE_AI_PLANNER=false`), IndexedDB offline outbox, OAuth 2.0 + PKCE + CSRF/CSP security, VAPID Web Push & Sunday digest OIDC cron, and selective household accountability. |

## Quickstart

```bash
# Install dependencies and launch Stride locally on http://127.0.0.1:8086
uv sync --directory apps/stride --group dev
uv run --directory apps/stride python -m stride.main

# Run backend + E2E tests, frontend ES-module tests, linter, and boundary checks
uv run --no-sync --directory apps/stride ruff check stride tests e2e_tests
uv run --no-sync --directory apps/stride pytest -q
node --test "apps/stride/static/js/tests/*.test.mjs"
uv run --no-sync --directory apps/stride pytest -q ../../tests/test_repo_boundary.py
```

## License

Copyright 2026 [Eri Santos](https://www.linkedin.com/in/eri-santos-mba-pmp-71a24b14/). Licensed under the [Apache License, Version 2.0](LICENSE) (`Apache-2.0`).
