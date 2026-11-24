# Contributing

Read **[docs/WORKFLOW.md](docs/WORKFLOW.md)** first: branches, Pull Requests, review and merge, timeline.
Your personal task is in **[docs/tasks/](docs/tasks/)**.

Short version:
1. Work in your own branch (`feature/...`), never push to `main`.
2. `pytest -q` must pass before you open a PR; GitHub runs it again automatically.
3. Bayram (team leader) reviews and merges every PR.
4. Never commit `.env`, API keys, data files or model weights.
5. Log every AI use in `docs/ai_usage.md` in the same PR.
6. Every number in the report comes from our own runs (`results/`).
