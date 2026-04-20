# workspace-tau-bench

`workspace-tau-bench` is a benchmark and Prime Lab workspace for evaluating agents on shared-state knowledge work. It targets the space between short deterministic task boxes and fully open-ended professional-work simulations: agents must inspect local files, update structured workspace state, ask for clarification when appropriate, adapt to user-side changes, and write grounded deliverables.

The project was built as a research environment for agent evaluation and training-readiness experiments.

## What This Measures

- Correct updates to mutable shared state in `backlog.json`
- Evidence-grounded written artifacts
- Clarification behavior under ambiguity
- Adaptation to staged or conditional user events
- Edit precision and recovery after bad intermediate actions
- Runtime reliability under multi-turn tool use

## Current Status

- `51` total tasks in the current task pool
- `3` domains: project ops, analyst ops, document-review ops
- `27` frontier tasks with multi-phase or delayed-consequence structure
- deterministic partial-credit scoring
- train/eval split support through environment arguments
- synthetic task generation, validation, and promotion scripts
- RL smoke config and hosted-training follow-up notes

See [PROJECT_STATUS.md](PROJECT_STATUS.md) for a concise status snapshot and [environments/workspace_tau_bench/RESEARCH_REPORT.md](environments/workspace_tau_bench/RESEARCH_REPORT.md) for the full research report.

## Repository Layout

```text
configs/
  eval/                         # Prime eval configs
  rl/                           # RL training and smoke-test configs
environments/workspace_tau_bench/
  workspace_tau_bench/          # Environment, task pool, scoring, workspace tools
  scripts/                      # Synthetic task generation, validation, promotion, summaries
  generated_tasks/              # Promoted generated task specs and manifests
  RESEARCH_REPORT.md            # Paper-style report and benchmark positioning
  REWARD_HACKING_ANALYSIS.md    # Training reward-hacking observations
tests/
  test_workspace_tau_bench_scoring.py
```

## Setup

```bash
uv sync
prime env install workspace-tau-bench
```

If you do not use `uv`, install the package dependencies with your preferred Python environment manager and then run `prime env install workspace-tau-bench` from this repository root.

## Quick Eval

Small smoke eval:

```bash
prime eval run workspace-tau-bench \
  -m openai/gpt-5.4-mini \
  -a '{"split":"eval","max_examples":3,"max_turns":20}' \
  -n 3 \
  -r 1 \
  -c 1 \
  --max-retries 2 \
  --save-results \
  --abbreviated-summary
```

Full current task pool:

```bash
prime eval run workspace-tau-bench \
  -m openai/gpt-5.4 \
  -a '{"split":"all","max_turns":20}' \
  -n 51 \
  -r 1 \
  -c 1 \
  --max-retries 2 \
  --save-results \
  --abbreviated-summary
```

For unstable provider/model routes during multi-turn tool use, keep one model job running at a time and use low concurrency (`-c 1` or `-c 2`).

## Tests

```bash
.venv/bin/python -m unittest tests/test_workspace_tau_bench_scoring.py
```

The scoring tests cover split integrity, artifact/backlog consistency, clarification quality, submit gating, bad-edit recovery, and reward-hacking regressions.

## Training Smoke Test

```bash
prime rl run configs/rl/workspace-tau-bench-smoke.toml
```

The smoke config is intentionally tiny. It validates that Prime RL can create a run and connect to the benchmark without launching a serious training job.

## Notes For Public Sharing

This repository intentionally ignores local outputs, raw rollouts, logs, caches, endpoint registries, and secret files. The committed source should focus on the environment, configs, tests, scripts, and research documentation.

