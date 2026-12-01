# Full-Stack Applications Catalog (`apps/`)

This directory hosts standalone, production-hardened web and Progressive Web Applications (PWAs) built using AI Spec-Driven Development workflows, designed for local `uv` development and scale-to-zero **Google Cloud Run** deployment.

## Applications Index

Each application below runs offline-first locally with `uv` and deploys to scale-to-zero Cloud Run with Cloud Firestore persistence:

| Application | Path | Local Port & Stack | Key Capabilities |
| :--- | :--- | :--- | :--- |
| **Stride — Goal Execution, Consistency & Selective Accountability PWA** | [`stride/`](stride/README.md) | `127.0.0.1:8086` • Python `3.12`, FastAPI BFF, Vanilla ES-Module PWA, SQLite & Cloud Firestore, Cloud Run | Phone-first **Calm Daylight** PWA for breaking mid/long-term goals into staged phases, 5 measure kinds, flexible habits (`fixed_days`, `times_per_week`, `every_n_days`, `times_per_month`), scheduled Checkpoints with 2×2 execution-vs-outcome diagnosis, 7-day Recovery Resets, If-Then obstacle plans, soft weekly capacity guardrails, `0`–`100` discipline score, optional Vertex AI plan drafter (`ENABLE_AI_PLANNER=false`), IndexedDB FIFO offline outbox, quiet-hours VAPID Web Push & Sunday digest cron, stateless Calendar links, OAuth 2.0 + PKCE + CSRF/CSP security, selective household accountability, and [Cloud Run deployment](stride/deploy/deploy_cloud_run.sh). |

## Local Quickstart

```bash
# Sync dependencies, launch Stride on http://127.0.0.1:8086, and run backend + frontend tests
uv sync --directory apps/stride --group dev
uv run --directory apps/stride python -m stride.main

# Run automated pytest and Node.js ES-module test suites
uv run --directory apps/stride pytest -v
node --test "apps/stride/static/js/tests/*.test.mjs"
```

## License

Copyright 2026 [Eri Santos](https://www.linkedin.com/in/eri-santos-mba-pmp-71a24b14/). All applications in `apps/` are licensed under the [Apache License, Version 2.0](../LICENSE) (`Apache-2.0`).

```text
Copyright 2026 Eri Santos (https://www.linkedin.com/in/eri-santos-mba-pmp-71a24b14/)
SPDX-License-Identifier: Apache-2.0
```
