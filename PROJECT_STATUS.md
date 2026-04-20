# Project Status

Last updated: 2026-04-20

## Summary

`workspace-tau-bench` is a Prime `verifiers` environment for shared-state knowledge-work agents. It evaluates whether agents can inspect a local workspace, update structured state, ask the right clarification questions, adapt to staged user updates, and produce grounded artifacts.

The project is now GitHub-ready as a research portfolio artifact: it includes the benchmark implementation, task pool, scoring tests, synthetic task tooling, RL configs, reward-hacking analysis, and a paper-style research report.

## Current Benchmark Shape

- Total task pool: `51`
- Domains:
  - `project_ops`: `16`
  - `analyst_ops`: `17`
  - `document_review_ops`: `18`
- Difficulty mix:
  - `medium`: `7`
  - `hard`: `17`
  - `frontier`: `27`
- Clarification-required tasks: `39`
- Event-driven tasks: `36`
- Multi-artifact tasks: `17`

## What Is Implemented

- `StatefulToolEnv` benchmark runtime
- isolated per-rollout workspace materialization
- file tools: `list_files`, `read_file`, `write_file`
- state tool: `update_backlog`
- user tool: `ask_user`
- explicit completion tool: `submit`
- deterministic scoring over state, artifacts, clarification, adaptation, and recovery
- scoring regression tests for reward-hacking failure modes
- synthetic task generation, validation, and promotion scripts
- Prime eval and RL starter configs
- RL smoke config for training-loop validation

## Current Evaluation Status

The latest output directory contains multiple benchmark runs across evolving task-pool sizes. Treat the paper/report tables as the source of curated results, not every raw output directory.

Recent observations:

- OpenAI and Anthropic baselines run end-to-end locally through `prime eval run`.
- Runtime reliability remains a key axis because some provider/model routes return empty responses during multi-turn tool use.
- Low eval concurrency and `--max-retries 2` are recommended for unstable routes.
- A tiny Prime RL smoke run successfully created a hosted training job, validating the basic training launch path.

## Best Next Steps

1. Run one clean curated eval matrix on a fixed named slice, such as the original `30`-task core or the current `51`-task pool.
2. Update `RESEARCH_REPORT.md` with that fixed-slice result table.
3. Add a small benchmark-card section for public readers who do not use Prime.
4. Optionally create a public GitHub repository and push this cleaned local repo.

