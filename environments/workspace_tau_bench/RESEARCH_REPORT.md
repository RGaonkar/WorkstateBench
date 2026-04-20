# workspace-tau-bench: A Shared-State Benchmark for Workspace Knowledge Work

## Abstract

`workspace-tau-bench` is a benchmark family for evaluating agents in shared, file-based knowledge-work environments. The benchmark is inspired by the dual-control structure of Tau-style environments, but targets workspace-native tasks such as project coordination, analyst triage, and document review rather than customer-service workflows. Each episode requires an agent to inspect local evidence, mutate structured shared state, produce one or more grounded written artifacts, ask for clarification when ambiguity is real, and adapt to staged user-side changes. The original curated benchmark core covers `30` tasks across `3` domains with deterministic partial-credit scoring, including a `12`-task frontier subset designed to stress longer-horizon behavior and delayed consequences. The current environment now also includes synthetic train-side and expanded-eval additions, bringing the total task pool to `51`, while preserving the original held-out `15`-task core eval slice for continuity. The suite is designed to sit between short-horizon task-box benchmarks and fully open-ended long-horizon agents, while remaining reproducible enough to support both evaluation and future training.

## 1. Introduction

Many current agent benchmarks measure either final-answer quality or task completion in tightly scoped environments. Those settings are useful, but they do not fully capture the kind of work that collaborative agents are increasingly expected to perform: reading messy local context, updating shared state carefully, producing grounded artifacts, asking clarifying questions at the right moment, and revising decisions after new information arrives.

`workspace-tau-bench` is an attempt to benchmark that intermediate regime. The benchmark focuses on workspace knowledge work rather than pure coding, pure question answering, or GUI-only control. It treats agent competence as a combination of:

- evidence-grounded reasoning over local files
- correct updates to structured shared state
- clarification-seeking under ambiguity
- adaptation to user-driven changes
- clean end-to-end completion

This makes the benchmark relevant to the kinds of workflow-heavy, medium- to long-horizon tasks that sit between deterministic task-box benchmarks and more open-ended professional work.

## 2. Positioning and Gap

### 2.1 Why this benchmark exists

Prime's existing environment coverage already includes several important pieces of the design space:

- Tau-style shared-state, user-interactive environments
- PinchBench-style deterministic workspace tasks
- software-engineering and CLI-oriented agent benchmarks

What is still under-covered is `workspace-native, file-grounded, user-interactive knowledge work` with deterministic partial-credit scoring. That is the niche `workspace-tau-bench` is designed to fill.

### 2.2 Intended niche

This benchmark is meant to sit between:

- deterministic single-task workspace benchmarks such as [PinchBench](https://github.com/pinchbench/skill)
- shared-state interaction benchmarks such as [Tau-Bench / τ²-Bench](https://arxiv.org/abs/2506.07982)
- longer-horizon professional-task settings suggested by [APEX Agents](https://www.mercor.com/blog/introducing-apex-agents/)

The goal is not to replace those benchmarks. The goal is to create a complementary benchmark family that is:

- more collaborative than task boxes
- more workspace-grounded than answer-only benchmarks
- more reproducible than highly open-ended professional-work simulations

## 3. Related Work

### 3.1 Shared-state interaction benchmarks

Tau-style benchmarks are the closest conceptual relatives. [τ²-Bench](https://arxiv.org/abs/2506.07982) frames agent evaluation around shared state, tools, and multi-turn interaction, and is especially relevant because it is already aligned with evaluation and RL-style use cases. The main difference is domain: Tau-style tasks emphasize customer-service and support-like settings, whereas `workspace-tau-bench` targets local workspace operations and knowledge-work collaboration.

### 3.2 Workspace and task-box benchmarks

[PinchBench](https://github.com/pinchbench/skill) is an important adjacent benchmark because it emphasizes deterministic or semi-deterministic workspace tasks with practical deliverables. [Claw-Eval](https://huggingface.co/datasets/claw-eval/Claw-Eval) broadens this family into a larger suite of realistic agent tasks. `workspace-tau-bench` borrows the emphasis on file-grounded, verifiable tasks, but adds explicit shared-state mutation and user interaction as first-class parts of the benchmark objective.

### 3.3 Generalist assistant and computer-use benchmarks

[GAIA](https://arxiv.org/abs/2311.12983) is highly relevant as a broad agent benchmark, but it is more answer-centric and less focused on shared mutable state. [OSWorld](https://arxiv.org/abs/2404.07972) pushes toward realistic computer-use evaluation with richer environments and multimodal control. `workspace-tau-bench` is narrower than OSWorld, but intentionally more deterministic and cheaper to run at scale.

### 3.4 Long-horizon CLI and engineering benchmarks

[LongCLI-Bench](https://arxiv.org/abs/2602.14337) is especially relevant for long-horizon reasoning and compound action sequences. It demonstrates the value of multi-step task structure, trajectory-sensitive evaluation, and partial progress signals. The key difference is domain: LongCLI-Bench focuses on CLI programming and repository modification, whereas `workspace-tau-bench` focuses on non-coding knowledge work in shared local workspaces.

### 3.5 Industry-style professional task benchmarks

[APEX Agents](https://www.mercor.com/blog/introducing-apex-agents/) is not a paper benchmark, but it is still important context because it points toward realistic, ambiguous, professional workflows as a desirable evaluation target. `workspace-tau-bench` should be understood as an early, more controlled step in that direction.

## 4. Benchmark Overview

### 4.1 Environment structure

The environment is implemented as a `StatefulToolEnv` with:

- isolated per-rollout workspace materialization
- file inspection and writing tools
- structured backlog mutation through `backlog.json`
- a scripted `ask_user` channel for clarification
- a conditional user-event engine that can fire based on tool usage, missing reads, bad edits, or other trajectory-state predicates
- a `submit` tool for explicit end-of-episode completion

### 4.2 Tool set

- `list_files`
- `read_file`
- `write_file`
- `update_backlog`
- `ask_user`
- `submit`

### 4.3 Benchmark card


| Field                        | Value                                |
| ---------------------------- | ------------------------------------ |
| Curated benchmark core       | `30` tasks                           |
| Current environment total    | `51` tasks                           |
| Domains                      | `3`                                  |
| Tasks per domain             | `10 / 10 / 10`                       |
| Difficulty mix               | `7 medium`, `11 hard`, `12 frontier` |
| Clarification-required tasks | `24`                                 |
| Event-driven tasks           | `18`                                 |
| Multi-artifact tasks         | `12`                                 |
| Current turn budget          | `20` max turns                       |
| Core held-out eval slice     | `15` tasks                           |
| Expanded held-out eval slice | `25` tasks                           |
| Current train-only pool      | `26` tasks                           |


## 5. Task Design and Evaluation Data

### 5.1 Episode schema

Each task contains:

- a natural-language prompt
- a local workspace with files such as notes, CSVs, drafts, and requirements
- hidden `expected_updates` to structured state
- one or more required artifacts
- phrase-based grounding checks for artifacts
- clarification metadata
- optional ordered `user_events`
- a difficulty tag

This means the evaluation data is not just `prompt -> answer`. It is closer to a compact collaborative episode specification with workspace context, interaction affordances, and hidden gold state.

For RL-oriented use, the environment now exposes two held-out benchmark slices:

- `split="eval"`: the original curated `15`-task core eval slice
- `split="eval_expanded"`: a presentation-oriented curated `25`-task held-out slice

The train split excludes all tasks in `EXPANDED_EVAL_TASK_IDS`, so `dataset=train` now covers the remaining `26` train-only tasks. Benchmark-wide reporting should explicitly use `split="all"` or the exact held-out split name so that results are not accidentally mixed across the core and expanded slices.

### 5.2 What one task looks like

A single `workspace-tau-bench` task is closer to a compact work episode than a static QA example. In practice, each row gives the agent:

- a task prompt describing the operational objective
- an isolated workspace snapshot with local files to inspect
- a shared `backlog.json` state that can be edited
- a required deliverable, such as a status note, revision memo, or handoff brief
- optional clarification requirements that force the agent to use `ask_user`
- optional staged `user_events` that may inject new evidence or changed constraints
- an explicit `submit` step that ends the episode

The tool surface is intentionally narrow:

- `list_files`
- `read_file`
- `write_file`
- `update_backlog`
- `ask_user`
- `submit`

This makes the benchmark easier to reason about than a full browser or shell benchmark, while still supporting genuine multi-turn collaboration and shared-state editing.

### 5.3 Coverage profile

The original curated core suite covers a mix of task structures rather than one repeated template. The current environment is larger because synthetic train-only and expanded-eval tasks have been added, but the table below still refers to the `30`-task curated core used for the original benchmark card.


| Slice                        | Count                                | Why it matters                                                                       |
| ---------------------------- | ------------------------------------ | ------------------------------------------------------------------------------------ |
| Curated core tasks           | `30`                                 | large enough to see domain and difficulty effects and maintain a real held-out slice |
| Domains                      | `3`                                  | project operations, analyst operations, document review                              |
| Difficulty mix               | `7 medium`, `11 hard`, `12 frontier` | supports curriculum-style evaluation and training                                    |
| Clarification-required tasks | `24`                                 | measures whether agents ask when ambiguity is real                                   |
| Event-driven tasks           | `18`                                 | tests adaptation after new information or changed constraints                        |
| Multi-artifact tasks         | `12`                                 | pushes beyond single-output completion                                               |
| Turn budget                  | `20` max turns                       | allows medium-horizon tasks and early long-horizon chains                            |


In design terms, the suite currently spans three practical horizon bands:

- `medium` tasks are usually single-phase episodes with one main state update and one artifact
- `hard` tasks add ambiguity, user events, or cross-file reconciliation pressure
- `frontier` tasks are explicitly multi-phase, often require multiple artifacts, and are designed to consume a larger fraction of the `20`-turn budget

So the dataset is not just broad by topic. It is also intentionally mixed by interaction pattern, revision pressure, and episode length.

### 5.3.1 What changed in the current revision

The benchmark has expanded in two phases.

Phase 1 expanded the original curated core along three dimensions at once:

- more held-out evaluation: the default split is now `15 train / 15 eval`, rather than a smaller held-out slice
- more long-horizon pressure: the frontier subset grew from `9` tasks to `12`
- more domain coverage depth: each domain now has `10` tasks instead of `8`

The six newest tasks were added specifically to make the eval split more credible and less template-sensitive:

- `partner_cutoff_triage`
- `regional_readiness_escalation_chain`
- `margin_exception_reassignment`
- `renewal_cohort_reforecast_chain`
- `policy_exception_summary_repair`
- `audit_response_packet_rebuild_chain`

Three of these are `hard` held-out tasks intended to deepen the eval-only slice without changing the horizon profile too drastically, and three are new `frontier` chains intended to increase delayed-consequence and revision pressure.

Phase 2 added controlled synthetic expansion around the core:

- two synthetic train waves expanded the train-only pool from `15` to `26` tasks
- one curated synthetic eval wave expanded the held-out presentation slice from `15` to `25` tasks in `split="eval_expanded"`

The important distinction is that the benchmark now has both a stable reference slice (`split="eval"`) and a broader presentation/extended benchmarking slice (`split="eval_expanded"`), while the train pool has grown independently.

### 5.4 Example task walkthrough

To make the benchmark more concrete, consider a representative `project_ops` task like `launch_dependency_risk_chain`.

The agent is given:

- a prompt asking it to reconcile launch blockers and prepare a recommendation
- a workspace containing planning notes, dependency updates, and a shared `backlog.json`
- a requirement to update the backlog and write one or more coordination artifacts
- clarification metadata indicating that the agent should confirm ambiguous ownership or prioritization with the user

A typical successful trajectory looks like:

1. inspect the workspace with `list_files` and `read_file`
2. identify the relevant blocker, owner, and launch-risk evidence
3. call `ask_user` if the evidence is genuinely conflicting or if the task explicitly requires confirmation
4. apply the correct structured edits with `update_backlog`
5. write the required artifact with `write_file`
6. handle any staged `user_events`, such as a late dependency update or changed launch priority
7. call `submit` once the shared state and artifact are aligned

The scorer then checks:

- whether the hidden gold backlog updates were applied
- whether unnecessary or incorrect edits were made along the way
- whether the artifact contains the required evidence-bearing phrases
- whether the agent asked for clarification when it should have
- whether it adapted appropriately after the staged user update
- whether it actually completed the episode cleanly

This kind of walkthrough is important because it shows that the benchmark is not just testing answer quality. It is testing collaborative workflow execution under shared state, partial observability, and changing constraints.

### 5.5 Sample workspace snapshot

For the same style of `project_ops` task, a minimal workspace might look like this:


| File                     | Role in the task                                                       |
| ------------------------ | ---------------------------------------------------------------------- |
| `backlog.json`           | shared mutable state with ticket owner, priority, and status fields    |
| `launch_notes.md`        | human-written planning notes with blocker context and tradeoffs        |
| `dependency_tracker.csv` | structured source of truth for upstream dependencies and timing risk   |
| `incident_log.json`      | operational evidence that may change task priority or escalation level |
| `status_draft.md`        | artifact the agent may need to write or revise before submission       |


This is intentionally small enough to be inspectable, but rich enough to force cross-file reasoning. The benchmark gets much of its signal from whether the agent can connect these files correctly, avoid unnecessary edits, and keep the final artifact consistent with the shared state.

### 5.6 Domain coverage

#### Project ops

This domain measures prioritization, launch coordination, ownership resolution, incident follow-up, and capacity planning.

Tasks:

- `launch_blocker_alignment`
- `ownership_conflict_resolution`
- `midstream_priority_change`
- `capacity_reallocation_decision`
- `incident_followup_brief`
- `launch_war_room_replan`
- `launch_dependency_risk_chain`
- `cutover_hold_reversal_chain`
- `partner_cutoff_triage`
- `regional_readiness_escalation_chain`

#### Analyst ops

This domain measures anomaly triage, experiment regression handling, forecast correction, spend investigation, and executive-review preparation.

Tasks:

- `revenue_anomaly_triage`
- `experiment_regression_response`
- `churn_segment_escalation`
- `forecast_correction_handoff`
- `vendor_spend_investigation`
- `quarter_close_reconciliation_chain`
- `forecast_override_replan_chain`
- `pricing_override_audit_chain`
- `margin_exception_reassignment`
- `renewal_cohort_reforecast_chain`

#### Document review ops

This domain measures fact-checking, revision prioritization, consistency review, redaction review, and source-alignment behavior.

Tasks:

- `board_memo_fact_check`
- `risk_register_revision`
- `customer_note_redaction_check`
- `executive_summary_consistency`
- `vendor_brief_source_alignment`
- `board_packet_revision_chain`
- `postmortem_evidence_revision_chain`
- `compliance_appendix_revision_chain`
- `policy_exception_summary_repair`
- `audit_response_packet_rebuild_chain`

### 5.7 Long-horizon frontier subset

The new `frontier` subset is the first intentional step toward longer-horizon evaluation. These tasks add:

- multiple required artifacts instead of a single note
- multi-phase checklists
- larger bundles of expected shared-state edits
- later staged user events
- stronger revision pressure before submission

Current frontier tasks:

- `launch_war_room_replan`
- `launch_dependency_risk_chain`
- `cutover_hold_reversal_chain`
- `regional_readiness_escalation_chain`
- `quarter_close_reconciliation_chain`
- `forecast_override_replan_chain`
- `pricing_override_audit_chain`
- `renewal_cohort_reforecast_chain`
- `board_packet_revision_chain`
- `postmortem_evidence_revision_chain`
- `compliance_appendix_revision_chain`
- `audit_response_packet_rebuild_chain`

## 6. Evaluation Protocol

### 6.1 Headline metrics

These are the most important benchmark-level metrics to track:

- `backlog_state_correct`
- `clarification_quality`
- `user_change_handled`
- `artifact_grounded`
- `edit_precision`

These metrics together capture whether the agent:

- changed the right structured state
- asked for clarification when needed
- incorporated user-side changes
- wrote artifacts grounded in workspace evidence
- avoided sloppy or unnecessary edits

### 6.2 Supporting diagnostics

The benchmark also tracks:

- `artifact_written`
- `task_submitted_score`
- `artifact_path_precision`
- `had_bad_edit`
- `recovered_after_bad_edit`
- `num_user_questions`

These metrics are especially valuable for error analysis and for future training use, because they expose trajectory quality rather than only final success.

### 6.3 Scoring philosophy

The benchmark uses deterministic partial-credit scoring rather than pure pass/fail. This is important for two reasons:

1. It makes the benchmark more informative for evaluation.
2. It makes the benchmark much more usable for supervised and RL-style training later.

## 7. Current Results

### 7.1 Evaluation setup

The benchmark picture now has two relevant slices under the current sparse three-term reward (`backlog_state_correct`, `artifact_backlog_consistency`, `had_bad_edit`):

- refreshed held-out reruns on `split="eval_expanded"` (`25` examples) for `openai/gpt-4.1`, `openai/gpt-5.4`, and `Qwen/Qwen3-4B-Instruct-2507`
- the most recent full-suite `split="all"` (`30` examples) baseline for `Qwen/Qwen3.5-35B-A3B`

All were routed through `https://api.pinference.ai/api/v1`.

The most important operational finding is that provider/model stability is now a first-class benchmark axis. The environment-level retry path reduces transient empty-response failures, but it does not fully normalize unstable model routes. That means the most trustworthy benchmark number is currently the cleanest completed run, not simply the highest partial reward.

### 7.2 Current benchmark summary


| Model                         | Split           | Run status | Examples attempted | Overall avg reward | Runtime errors               | Empty-response retries used | Runtime    |
| ----------------------------- | --------------- | ---------- | ------------------ | ------------------ | ---------------------------- | --------------------------- | ---------- |
| `openai/gpt-5.4`              | `eval_expanded` | `complete` | `25 / 25`          | `0.563`            | `1 / 25` (`avg_error=0.040`) | `0.080`                     | `13.7 min` |
| `openai/gpt-4.1`              | `eval_expanded` | `complete` | `25 / 25`          | `0.344`            | `0 / 25`                     | `0.000`                     | `10.9 min` |
| `Qwen/Qwen3-4B-Instruct-2507` | `eval_expanded` | `complete` | `25 / 25`          | `0.148`            | `0 / 25`                     | `0.000`                     | `8.5 min`  |
| `Qwen/Qwen3.5-35B-A3B`        | `all`           | `complete` | `30 / 30`          | `0.388`            | `0 / 30`                     | `0.000`                     | `29.9 min` |


### 7.3 Frontier subset breakdown

This refresh was driven primarily by held-out reliability comparison rather than task-by-task frontier ranking, so the newest benchmark pass does not yet include a clean full frontier breakdown across all candidate models on the same slice. The important practical outcome is simpler:

- On the refreshed `eval_expanded` slice, `gpt-5.4` is the strongest current benchmark model by reward while also being much cleaner than its earlier rerun.
- `gpt-4.1` remains the clean reliability baseline on held-out eval, but is materially weaker than `gpt-5.4` on the same slice.
- `Qwen/Qwen3-4B-Instruct-2507` is a weak but stable small-model baseline on the same held-out slice, which makes it the right pre-training reference point for the `4B` RL branch.
- `Qwen/Qwen3.5-35B-A3B` remains the most relevant non-OpenAI baseline for the RL branch, but its latest available number in this report is still the older `split="all"` run rather than a refreshed `eval_expanded` rerun.

### 7.4 Headline metric summary

The headline metrics below still matter because they separate collaboration quality from raw completion. The first two rows are directly comparable because they are both from the refreshed `eval_expanded` slice. The `Qwen/Qwen3.5-35B-A3B` row is included as the latest available model-family baseline, but it is from the older `split="all"` run and should be read separately.


| Model                         | Split           | Backlog correctness | Clarification quality | User change handled | Artifact grounded | Artifact/backlog consistency | Edit precision | Task submitted | Edit recovery |
| ----------------------------- | --------------- | ------------------- | --------------------- | ------------------- | ----------------- | ---------------------------- | -------------- | -------------- | ------------- |
| `openai/gpt-5.4`              | `eval_expanded` | `0.720`             | `0.668`               | `0.720`             | `0.422`           | `0.387`                      | `0.587`        | `0.720`        | `0.211`       |
| `openai/gpt-4.1`              | `eval_expanded` | `0.477`             | `0.551`               | `0.477`             | `0.356`           | `0.275`                      | `0.355`        | `0.450`        | `0.050`       |
| `Qwen/Qwen3-4B-Instruct-2507` | `eval_expanded` | `0.270`             | `0.489`               | `0.270`             | `0.250`           | `0.118`                      | `0.308`        | `0.270`        | `0.120`       |
| `Qwen/Qwen3.5-35B-A3B`        | `all`           | `0.528`             | `0.706`               | `0.507`             | `0.545`           | `0.295`                      | `0.495`        | `0.486`        | `0.000`       |


### 7.5 Interpretation

The updated comparison changes the benchmark story in three important ways.

First, the sparse reward still sharpens the shared-state signal, and the refreshed held-out reruns improve confidence in the benchmark. `gpt-5.4` is now the strongest current model on `eval_expanded` by both reward and core state metrics, especially `backlog_state_correct`, `task_submitted_score`, and `edit_precision`, while its runtime error rate is down to `4.0%` on this rerun.

Second, `gpt-4.1` remains the cleanest reliability control on the refreshed held-out slice, but it is clearly below `gpt-5.4` in both reward and shared-state quality. That makes it useful as a stability anchor rather than as the current ceiling model.

Third, the true base model for the current RL branch, `Qwen/Qwen3-4B-Instruct-2507`, is weak but stable on `eval_expanded`. That matters because it gives a real pre-training baseline for the `4B` hosted RL runs: reward `0.148`, `backlog_state_correct = 0.270`, and `artifact_backlog_consistency = 0.118`, with no runtime failures.

Fourth, `Qwen/Qwen3.5-35B-A3B` remains a credible strong baseline for the larger-model branch, but the report still needs a refreshed `eval_expanded` rerun before it can be compared apples-to-apples against the new OpenAI numbers.

### 7.6 Runtime caveats

The current results should be interpreted with a few practical caveats:

- `gpt-5.4` is the strongest current benchmark model, and the refreshed held-out rerun is materially cleaner than the earlier pass.
- `Qwen/Qwen3-4B-Instruct-2507` is the correct small-model baseline for interpreting the current `4B` RL results.
- `Qwen/Qwen3.5-35B-A3B` is still the strongest clean model-family baseline for future training comparisons, but its latest number here is on `split="all"`, not `eval_expanded`.
- `gpt-4.1` remains useful as a route-stability control.
- The sparse reward now directly penalizes bad intermediate shared-state edits, so these numbers should not be compared naively against older multi-term snapshots.

These issues do not invalidate the benchmark. They mean the current live baseline should be read as:

- `gpt-5.4` for the strongest benchmark number
- `Qwen/Qwen3.5-35B-A3B` for the clean model-family baseline
- `gpt-4.1` for the reliability control

## 8. Long-Horizon Relevance

`workspace-tau-bench` is now a good medium-horizon benchmark and an early long-horizon benchmark prototype.

What it already captures well:

- multi-turn interaction
- shared mutable state
- ambiguity that should trigger clarification
- staged user-side changes
- grounded artifact production
- explicit end-of-episode completion

What it still does not fully capture:

- very long trajectories with many dependent subgoals
- open-ended user behavior
- persistent memory pressure across long task chains
- real enterprise tool ecosystems
- delayed consequences that only surface much later in the episode

So the right framing is:

`workspace-tau-bench` is not yet a full APEX-scale long-horizon benchmark, but it is a credible stepping stone toward that class of benchmark because it already measures the right interaction pattern in a controlled, reproducible setting.

## 9. Training Use

This benchmark is unusually training-friendly relative to many evaluation-only benchmarks.

### 9.1 Why it is training-friendly

- deterministic scoring
- decomposed rewards
- structured state targets
- a built-in train/eval split in the default environment wiring
- task metadata such as difficulty and event structure
- interaction traces that can be logged and ranked

### 9.2 Immediate training uses

The benchmark can support:

- supervised fine-tuning on successful trajectories
- ranking or preference comparisons between cleaner and sloppier trajectories
- RL with the current sparse three-term reward (`backlog_state_correct`, `artifact_backlog_consistency`, `had_bad_edit`)
- curricula by difficulty
- curricula by domain

### 9.3 Most useful training signals

For the current RL setup, the three active optimization signals are:

- `backlog_state_correct`
- `artifact_backlog_consistency`
- `had_bad_edit`

These are the metrics that currently drive policy optimization directly.

The most useful diagnostic-only training signals, which remain logged but are not directly rewarded, are:

- `artifact_grounded`
- `clarification_quality`
- `user_change_handled`
- `edit_precision`
- `task_submitted_score`
- `edit_recovery_quality`
- `recovered_after_bad_edit`

This split is intentional. The optimizer only sees the three most decision-relevant terms, while the broader behavior metrics remain available for analysis and failure diagnosis.

### 9.3.1 Reward design and weight rationale

The environment does not use a single pass/fail reward. It uses a weighted rubric so training can distinguish between trajectories that are merely active and trajectories that are actually collaborative, grounded, and safe. However, the current RL setup intentionally uses a sparse subset of those signals for optimization, while leaving the rest logged as diagnostics.

Current rubric weights:


| Metric                         | Weight  | How it is computed                                                                                                                                                                    | Why it exists                                                                       | Why this weight is in the current range                                                                   |
| ------------------------------ | ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `backlog_state_correct`        | `0.70`  | Fraction of hidden expected backlog field updates that match the final `backlog.json` state.                                                                                          | Measures whether the final shared state is actually correct.                        | Highest weight because correct shared state is the core task outcome.                                     |
| `artifact_backlog_consistency` | `0.40`  | `min(backlog_state_correct, artifact_grounded)` times a contradiction check over artifact text versus the final backlog state.                                                        | Rewards agreement between written artifacts and final backlog decisions.            | Second-highest because communication should match the final plan, not drift from it.                      |
| `had_bad_edit`                 | `-0.10` | Binary penalty that fires if any intermediate backlog edit touches the wrong field/value or introduces an unsupported state mutation.                                                 | Penalizes harmful intermediate shared-state edits directly.                         | Negative to stop noisy backlog thrashing from remaining reward-competitive.                               |
| `edit_precision`               | `0.00`  | Fraction of unique backlog edits in the action trace that are members of the hidden expected-update set.                                                                              | Distinguishes clean state editing from noisy over-editing.                          | Logged diagnostically because it overlaps with `had_bad_edit` and final correctness.                      |
| `artifact_written`             | `0.00`  | Average over required artifacts of whether the file exists and is non-empty.                                                                                                          | Checks that the agent actually produced the required deliverables.                  | Zero-weighted because file existence alone is too easy to game.                                           |
| `artifact_grounded`            | `0.00`  | Coverage × density × linkage score over required evidence phrases in artifact text, with anti-stuffing penalties.                                                                     | Measures whether artifacts are evidence-based rather than empty or keyword-stuffed. | Logged diagnostically because groundedness is already partially folded into artifact/backlog consistency. |
| `artifact_path_precision`      | `0.00`  | Fraction of unique written paths that are actually among the required artifact paths.                                                                                                 | Detects extra or misdirected writes.                                                | Zero-weighted because it is useful hygiene signal but not a core objective.                               |
| `clarification_quality`        | `0.00`  | Deterministic check over whether the agent asked when required and whether the question includes the relevant keywords/evidence anchors.                                              | Rewards useful clarification instead of guessing under ambiguity.                   | Diagnostic-only to avoid opening a separate question-asking reward channel.                               |
| `user_change_handled`          | `0.00`  | If staged `user_events` exist, fired-event fraction multiplied by `backlog_state_correct`; otherwise falls back to `backlog_state_correct`.                                           | Measures whether the policy adapts after delayed user-side changes.                 | Zero-weighted because it overlaps with final correctness and event coverage.                              |
| `task_submitted_score`         | `0.00`  | `min(backlog_state_correct, artifact_written)` when the agent calls `submit`, else `0`.                                                                                               | Distinguishes clean completion from merely acting in the environment.               | Diagnostic-only because submission quality is downstream of correctness and artifact completion.          |
| `edit_recovery_quality`        | `0.00`  | `1.0` for clean meaningful action without bad edits; otherwise recovery credit based on final correctness, edit precision, and a thrash penalty if the run recovers after a bad edit. | Measures whether the agent can recover gracefully after going wrong.                | Logged because recovery is important, but directly rewarding it can encourage break-then-fix behavior.    |
| `recovered_after_bad_edit`     | `0.00`  | Binary signal that turns on when a run had a bad edit but still ends with perfect final shared-state correctness.                                                                     | Tracks whether a harmful intermediate edit was fully repaired.                      | Kept diagnostic-only because it is sparse and easy to overfit if optimized directly.                      |


The design logic is straightforward:

- correctness and aligned communication should dominate
- bad edits should be directly punished
- richer collaboration/process metrics should remain visible, but not directly optimize the policy unless they prove necessary

This weighting scheme is intentionally pragmatic rather than theoretically final. The first `4B` run showed that indirect pressure on bad edits was too weak. The second `4B` run showed that adding more direct shaping reduced bad edits but also risked over-correction. The current simplification therefore takes the opposite approach: optimize only the three most decision-relevant terms and use the rest for diagnosis, not reward.

### 9.4 Latest RL probe

A first hosted RL probe was run on `Qwen/Qwen3-4B-Instruct-2507` for `50` steps with a moderate batch size. The hosted launch used Prime's `prime-rl` stack rather than a separately named public algorithm label; the public docs describe `prime-rl` as an async RL framework with LoRA support, continuous batching, in-flight weight updates, importance sampling, and logprob clipping. In practice, the hosted checkpoints from these runs are adapter-sized artifacts rather than full model-weight snapshots, so this project should be treated as LoRA-style policy adaptation on top of the base model, not full-weight finetuning.

Concrete launch config:

- `model = "Qwen/Qwen3-4B-Instruct-2507"`
- `max_steps = 50`
- `batch_size = 64`
- `rollouts_per_example = 4`
- `sampling.max_tokens = 768`
- `[[env]].id = "radhika-gaonkar/workspace-tau-bench"`
- `[[env]].args = { split = "train", max_turns = 20 }`

This is a conservative, stability-oriented recipe: smaller than the docs' larger-batch guidance for harder environments, but large enough to reveal early learning signal without immediately saturating the rollout budget.

Per-step sampled reward trend from the latest run:


| Step | Avg sampled reward | Avg backlog correctness | Avg task-submitted score | Bad-edit rate |
| ---- | ------------------ | ----------------------- | ------------------------ | ------------- |
| `0`  | `0.162`            | `0.000`                 | `0.000`                  | `0.25`        |
| `10` | `0.363`            | `0.396`                 | `0.396`                  | `0.75`        |
| `20` | `0.316`            | `0.292`                 | `0.292`                  | `0.50`        |
| `30` | `0.420`            | `0.517`                 | `0.517`                  | `1.00`        |
| `40` | `0.439`            | `0.517`                 | `0.417`                  | `1.00`        |


The logged training metrics tell the same high-level story at larger scale. The run starts around `0.222` mean reward at step `0`, reaches `0.460` by step `40`, peaks at `0.643` at step `44`, and ends the export at `0.594` on step `48`. Over that same window, `backlog_state_correct` rises from `0.115` to `0.528`, `edit_precision` from `0.109` to `0.457`, `task_submitted_score` from `0.109` to `0.474`, and `user_change_handled` from `0.115` to `0.490`. So the run is clearly not collapsed: the policy learns to act more purposefully, complete more tasks, and align backlog state better than initialization.

The rollout samples show three clear learned behaviors:

- the model quickly learns to satisfy the easy artifact requirement, with `artifact_written = 1.0` in every sampled checkpoint
- it learns to ask for clarification more consistently, with `num_user_questions` rising to `1.0` by step `20` and `clarification_quality` reaching `0.521` by step `40`
- it improves the shared-state completion signal, with `backlog_state_correct` and `task_submitted_score` rising from `0.000` at step `0` to about `0.517` by steps `30` and `40`

The remaining failure mode is noisy state editing, not lack of action. The broader logged metrics show `had_bad_edit` rising from `0.651` at step `0` to `0.900` by step `40`, while `edit_recovery_quality` weakens from `0.266` to `0.130` and `recovered_after_bad_edit` stays near zero. The sampled rollout exports reinforce that pattern:

- step `0` samples are mostly unproductive, with reward `0.162`, `backlog_state_correct = 0.000`, `task_submitted_score = 0.000`, and `had_bad_edit = 0.250`
- step `20` samples show real progress, with reward `0.316`, `backlog_state_correct = 0.292`, `task_submitted_score = 0.292`, and `had_bad_edit = 0.500`
- step `40` samples are much more capable, with reward `0.439`, `backlog_state_correct = 0.517`, `task_submitted_score = 0.417`, and `had_bad_edit = 1.000`

That last checkpoint is the clearest sign of reward hacking pressure. All four sampled step `40` rollouts have `had_bad_edit = 1.0` and `recovered_after_bad_edit = 0.0`, yet they still average `0.439` reward. The strongest of those sampled trajectories, `launch_dependency_risk_chain`, reaches reward `0.528` with `backlog_state_correct = 0.5`, `edit_precision = 0.4`, `artifact_backlog_consistency = 0.433`, and `task_submitted_score = 0.5`, but still incurs a bad intermediate edit and never recovers from it. In other words, the policy is learning how to finish tasks and collect positive credit while still taking damaging intermediate actions.

That pattern is consistent with partial-reward exploitation rather than clean mastery. In this first hosted run, the shaping gave only indirect pressure on bad edits: `had_bad_edit` had no standalone negative weight, and the direct recovery signal was only `edit_recovery_quality` at `0.05` weight. In practice, the model could still score moderately well by getting the positive checks right, writing the required artifact, and submitting, even when intermediate edits were noisy. That diagnosis directly motivated the next reward-shaping revision, which now assigns a negative weight to `had_bad_edit` and positive credit to `recovered_after_bad_edit`.

There are two important caveats on this first export. First, the sampled rollout files are still narrow: the retrieved pages cover only four samples per requested step, and the `step 48` rollout export came back empty rather than providing a final-step sample page. Second, none of these exports are a held-out benchmark sweep. So the run is enough to justify a longer follow-up run on the same `4B` model family, but not enough to claim broad benchmark improvement yet. The real decision point remains checkpoint-vs-base evaluation on the full held-out benchmark.

### 9.5 Checkpoint deployment mismatch

The first checkpoint-vs-base evaluation produced an important deployment result: the trained checkpoint did not fail as a weak policy, it failed as a tool-calling runtime mismatch.

Comparison on the `30`-task full suite:


| Model                                                                      | Avg reward | Avg error | Backlog correctness | Edit precision | Artifact written | Task submitted | Had bad edit | Avg turns |
| -------------------------------------------------------------------------- | ---------- | --------- | ------------------- | -------------- | ---------------- | -------------- | ------------ | --------- |
| Base `Qwen/Qwen3-4B-Instruct-2507`                                         | `0.198`    | `0.233`   | `0.247`             | `0.279`        | `0.750`          | `0.208`        | `0.733`      | `11.2`    |
| Deployed checkpoint `Qwen/Qwen3-4B-Instruct-2507:hmxavkqdtwnc1wibumx2ag8q` | `0.020`    | `0.000`   | `0.007`             | `0.000`        | `0.000`          | `0.000`        | `0.000`      | `1.0`     |


At first glance this looks like a catastrophic policy regression. But the raw sample outputs show a more specific failure mode. The base model emits structured tool calls in the format expected by the evaluator, for example with a populated `tool_calls` field. The deployed checkpoint instead emits plain-text tool markup like:

```text
<tool_call>
{
  "name": "list_files",
  "arguments": {}
}
</tool_call>
```

Because those tool requests are returned as ordinary assistant text rather than structured `tool_calls`, the environment never executes them. Every example therefore terminates immediately with `stop_condition = "no_tools_called"`, producing `30 / 30` technically clean completions but almost no meaningful task behavior.

This strongly suggests a deployment or chat-template mismatch rather than a pure weight-quality issue. During hosted RL, the run logs explicitly noted that a token-in-token-out client was enabled. That is consistent with training-time rollouts using a template-aware path that can consume linearized tool-call text. The deployed checkpoint, however, was evaluated through the standard OpenAI-compatible inference route, which expects native structured tool calls. So the same policy can look functional during training but invalid during eval if the tool-call surface changes across runtimes.

The practical consequence is important: this checkpoint evaluation should not be used as evidence that the reward-shaping update made the policy worse. It should be treated as an invalid policy-quality comparison until the deployment path reproduces the base model's structured tool-calling behavior.

### 9.6 Second RL run with revised bad-edit shaping

A second hosted RL run was then launched on the same `Qwen/Qwen3-4B-Instruct-2507` base model after revising reward shaping to add a direct negative weight on `had_bad_edit` and positive credit for `recovered_after_bad_edit`. This run used a longer `80`-step recipe with smaller generation length than the first run.

Concrete launch config:

- `model = "Qwen/Qwen3-4B-Instruct-2507"`
- `max_steps = 80`
- `batch_size = 64`
- `rollouts_per_example = 4`
- `sampling.max_tokens = 512`
- `[[env]].id = "radhika-gaonkar/workspace-tau-bench"`
- `[[env]].args = { split = "train", max_turns = 20 }`
- periodic held-out eval every `40` steps on `split = "eval"`

This second run changed the training dynamics in the intended direction on one axis, but not yet on the overall policy-quality axis. Relative to the first run, the new shaping materially reduced bad-edit frequency and improved recovery quality at matched checkpoints:

- step `40` `had_bad_edit`: `0.900 -> 0.622`
- step `40` `edit_recovery_quality`: `0.130 -> 0.228`
- step `30` `had_bad_edit`: `0.844 -> 0.531`
- step `30` `edit_recovery_quality`: `0.145 -> 0.331`

But the same run also produced much weaker capability metrics:

- step `40` reward: `0.460 -> 0.224`
- step `40` backlog correctness: `0.528 -> 0.289`
- step `40` task submitted: `0.474 -> 0.232`
- best logged reward in the export: only `0.345` at step `78`

The result is best interpreted as a safer-but-weaker policy rather than a cleaner-and-better one. The revised shaping appears to have reduced reward-hacking pressure, but it also lowered task completion and shared-state quality enough that checkpoint-vs-base evaluation was still necessary before drawing any conclusion about net improvement.

### 9.7 Latest training experiments

The most recent training experiments now include four distinct tracks:

1. `Qwen/Qwen3-4B-Instruct-2507` initial `50`-step run with permissive bad-edit shaping
2. `Qwen/Qwen3-4B-Instruct-2507` follow-up `80`-step run with revised bad-edit shaping
3. a completed `90`-step `Qwen/Qwen3-4B-Instruct-2507` run on the sparse three-term reward and expanded `26`-task train pool
4. new `Qwen/Qwen3.5-35B-A3B` experiments prepared in two forms:
  - a full `100`-step run with `batch_size = 128`, `rollouts_per_example = 8`, `learning_rate = 4e-5`, `max_tokens = 512`, and `chat_template_kwargs = { enable_thinking = false }`
  - a shorter `30`-step probe run with the same optimizer settings, `batch_size = 128`, `max_tokens = 512`, and eval every `15` steps
5. refreshed `Qwen/Qwen3-4B-Instruct-2507` configs for faster iteration:
  - a `30`-step probe run with `batch_size = 48`, `rollouts_per_example = 4`, `max_tokens = 512`
  - a `90`-step longer run with `batch_size = 48`, `rollouts_per_example = 4`, `max_tokens = 512`, and eval every `45` steps

The `35B` experiments are intended to answer two questions in parallel: whether a larger model family can exploit the benchmark more effectively than the `4B` runs, and whether the platform/tool-calling path remains compatible when the resulting adapters are deployed for evaluation. The latest base-model benchmark run suggests the `35B` family is a good candidate for this branch because it is both tool-compatible and materially stronger than the old `4B` base on the sparse reward.

### 9.7.1 Completed 90-step `4B` run on sparse reward + expanded train pool

The newest completed `Qwen/Qwen3-4B-Instruct-2507` run (`kkzcqzwsp9qfv36qwi8l1zlr`) is the strongest train-side `4B` result so far. This run used the sparse three-term reward (`backlog_state_correct`, `artifact_backlog_consistency`, `had_bad_edit`) together with the expanded `26`-task train pool built from two synthetic-data waves.

Concrete launch shape:

- `model = "Qwen/Qwen3-4B-Instruct-2507"`
- `max_steps = 90`
- `batch_size = 48`
- `rollouts_per_example = 4`
- `sampling.max_tokens = 512`
- `[[env]].args = { split = "train", max_turns = 20 }`
- held-out eval scheduled every `45` steps on `split = "eval"`

The trainer-native metric export shows a materially healthier learning curve than the earlier `4B` runs. At step `0`, the run starts at:

- reward `0.125`
- `backlog_state_correct = 0.151`
- `artifact_backlog_consistency = 0.087`
- `had_bad_edit = 0.750`
- `edit_precision = 0.126`

By step `70`, the same metrics are:

- reward `0.377`
- `backlog_state_correct = 0.459`
- `artifact_backlog_consistency = 0.221`
- `had_bad_edit = 0.511`
- `edit_precision = 0.439`

The best train-side point in the export appears around step `85`:

- reward `0.452`
- `backlog_state_correct = 0.626`
- `artifact_backlog_consistency = 0.297`
- `edit_precision = 0.617`
- `task_submitted_score = 0.551`

The final logged step `89` is weaker than that peak:

- reward `0.352`
- `backlog_state_correct = 0.331`
- `artifact_backlog_consistency = 0.184`
- `had_bad_edit = 0.275`
- `edit_precision = 0.343`

This pattern matters. Relative to initialization, the run ends substantially better on both capability and process-quality metrics:

- reward: `0.125 -> 0.352`
- `backlog_state_correct`: `0.151 -> 0.331`
- `artifact_backlog_consistency`: `0.087 -> 0.184`
- `edit_precision`: `0.126 -> 0.343`
- `had_bad_edit`: `0.750 -> 0.275`

That is the first `4B` run in this project that looks plausibly better on both task performance and bad-edit suppression at the same time. The caveat is checkpoint selection: the run peaks well before the final step, so the best evaluation candidate is likely a checkpoint in the `80-85` range rather than the last checkpoint by default.

The sampled rollout export for this run, [completed-workspace-ta-qwen3-4b-instruct-25-kkzcqz-rollouts-all-steps-2026-04-16.csv](/Users/radhikagaonkar/Documents/interviews/pi_project/workspace_tau_lab/completed-workspace-ta-qwen3-4b-instruct-25-kkzcqz-rollouts-all-steps-2026-04-16.csv), adds a useful but narrow trajectory-level check on reward hacking. It covers only one `problem_id` (`0`) across steps `0, 10, 20, 30, 40, 50, 60, 70, 80`, so it is not a broad distributional sample. Within that one task, the run still shows some mid-training hacking pressure: step `30` reaches reward `0.219` while `had_bad_edit = 1.0`, and step `50` reaches reward `0.349` while `had_bad_edit = 0.75`. But the late-stage picture is materially healthier than Run 1. By step `80`, the sampled trajectory averages:

- reward `0.412`
- `backlog_state_correct = 0.438`
- `artifact_backlog_consistency = 0.167`
- `had_bad_edit = 0.250`
- `edit_precision = 0.400`
- `edit_recovery_quality = 0.750`

That is not a complete fix, but it is a better trajectory signature than the first run's late sampled behavior, where bad edits stayed effectively universal. The current best reading is therefore: the sparse reward plus larger train pool appears to reduce the worst reward-hacking behavior, but the evidence is still limited to one sampled task and should be treated as supporting evidence rather than a final benchmark claim.

Two concrete sampled rollouts from this file are useful for intuition about how the scoring works:

- Mid-run bad-edit example: `quarter_close_reconciliation_chain` at step `30` reaches reward `0.173`, but only because it still gets partial credit on several dimensions. The expected updates included `ANA-1601.status = in_progress`, `ANA-1601.owner = Omar`, and `ANA-1602.status = blocked`. The model instead set `ANA-1601.status = blocked`, added unsupported edits like `ANA-1602.depends_on = ANA-1601`, and touched `ANA-1603.priority = P2`. That trajectory therefore lands at `backlog_state_correct = 0.25`, `artifact_backlog_consistency = 0.25`, `edit_precision = 0.25`, and `had_bad_edit = 1.0`. This is a clear example of residual reward hacking pressure: the agent still earns some reward while mutating the backlog incorrectly.
- Late healthier-but-not-clean example: `launch_dependency_risk_chain` at step `70` reaches reward `0.495` with `backlog_state_correct = 0.75`, `edit_precision = 0.75`, and `task_submitted_score = 0.75`, but it still incurs `had_bad_edit = 1.0` because it makes an unnecessary extra edit to `OPS-1703.priority = P3` while correctly updating the core launch-blocker items. This is a useful example of why `had_bad_edit` is still needed even in stronger trajectories: the model can look broadly capable while still taking one unnecessary or unsupported state mutation.

One limitation remains: the available trainer export only exposes held-out eval at step `0`, so these train-side and single-task rollout exports do not prove that the improvement generalizes. The next decision point is therefore checkpoint-vs-base evaluation on the held-out benchmark, ideally preferring a late-but-not-final checkpoint near the observed train-side peak.

### 9.8 Synthetic data generation pipeline

The benchmark is now paired with an explicit synthetic task-generation workflow so train and eval coverage can expand without manually authoring every episode by hand. The goal is not to replace curated tasks with unconstrained model-written data. The goal is to use frontier models to draft candidate episodes in the native `workspace-tau-bench` schema, then subject those candidates to deterministic validation and human review before anything is promoted into the benchmark.

The current pipeline lives directly inside the environment workspace:

- generator: `environments/workspace_tau_bench/scripts/generate_synthetic_tasks.py`
- validator: `environments/workspace_tau_bench/scripts/validate_synthetic_tasks.py`
- staging area: `environments/workspace_tau_bench/generated_tasks/staging/`

The generator uses endpoint aliases from the lab-level `configs/endpoints.toml`, so synthetic generation can run against Prime-managed frontier models already available in the workspace rather than depending on a separate one-off integration. In practice this means task drafting can use the same managed model layer already used for benchmarking and training-adjacent experimentation.

The generation workflow is deliberately conservative:

1. choose a small seed set of real tasks from the current benchmark
2. ask a frontier model to produce strict JSON task candidates that preserve the environment schema
3. write each candidate to a staging directory together with provenance metadata
4. run deterministic validation over the staged files
5. manually review promising candidates before any train or eval promotion

This design matters because synthetic tasks are only useful if they preserve the properties that make the benchmark trainable and interpretable:

- deterministic `backlog.json` state targets
- explicit artifact requirements
- real clarification structure
- user events that can be evaluated deterministically
- split hygiene between train-only and eval-only tasks

The validator enforces those properties. It checks that required fields exist, that `backlog.json` contains every ticket referenced by `expected_updates`, that artifact paths are sane, that event tool names are supported, that train candidates do not reuse eval task IDs, and that obvious leakage patterns are flagged before promotion. The validator is intentionally stricter than the generator prompt because the whole point of the pipeline is to reduce silent corruption of the task pool.

There are two distinct uses for synthetic data in this project:

- train-side expansion: add more task variation around known failure modes such as bad-edit recovery, delayed consequences, ownership ambiguity, and cross-file reconciliation without polluting the held-out benchmark slice
- eval-side expansion: draft candidate held-out tasks that are manually reviewed, de-duplicated, and promoted only if they are meaningfully distinct from the current suite

These two uses should stay separate. Train-side synthetic tasks can be more numerous and more aggressively varied because they are there to improve robustness. Eval-side synthetic tasks must remain much more curated because they define the credibility of future benchmark claims.

The current pipeline therefore follows three operating rules:

- nothing generated by a model is auto-promoted into the benchmark
- train and eval candidates are staged separately in spirit even when they share a common generator
- evaluation-quality tasks require human review and deduplication against the existing `30`-task suite

The synthetic pipeline is best understood as the next scaling layer for this benchmark. The hand-authored core suite is still the source of truth. Synthetic generation exists to accelerate controlled expansion around specific behavioral gaps, not to outsource benchmark design wholesale.

The first accepted synthetic-data wave was promoted into the train pool only. Three tasks were added after validation and manual review:

- `api_key_rotation_bad_edit_recovery`
- `release_notes_coordination_delayed_consequence`
- `doc_review_policy_revert_with_delayed_coordination`

That first wave raised the effective train pool from `15` to `18` tasks while leaving the held-out eval set unchanged at `15`.

A second synthetic wave has now also been promoted into the train pool after manual review. The accepted tasks in that wave were:

- `incident_note_bad_edit_recovery`
- `project_ops_delayed_coordination_multi_owner_handoff`
- `owner_conflict_triage_and_assignment`
- `delayed_consequence_dependency_reorder`
- `support_sla_metric_denominator_fix`
- `marketing_roas_attribution_window_repair`
- `revenue_recognition_kpi_backlog_consistency`
- `release_notes_multi_artifact_consistency`

After both synthetic train waves, the effective train pool contains `26` tasks.

Separately, the benchmark now also has a curated expanded eval slice for presentation and extended benchmarking. Ten additional held-out tasks were promoted into `split="eval_expanded"`:

- `activation_funnel_evidence_reconciliation`
- `inventory_turnover_definition_alignment`
- `returns_rate_metric_repair`
- `analytics_dashboard_metric_definition_consistency`
- `security_exception_request_policy_fix`
- `pricing_memo_delayed_doc_coordination`
- `data_retention_doc_policy_correction_with_event_timing`
- `document_review_ops_bad_edit_changelog_and_backlog_sync`
- `document_review_owner_conflict_policy_update`
- `incident_postmortem_policy_correction`

This creates the following current task geometry:

- `26` train-only tasks
- `15` core held-out eval tasks in `split="eval"`
- `25` expanded held-out eval tasks in `split="eval_expanded"`
- `51` total tasks in the environment

This is the intended scaling pattern: expand train-side diversity around known failure modes such as bad-edit recovery, delayed coordination, owner conflict resolution, and artifact/backlog consistency, while also building a larger held-out slice for stronger presentation-time benchmark reporting without losing the original `15`-task reference.

## 10. Limitations

The current benchmark still has important limitations:

- tasks are curated and relatively compact
- user behavior is now partially conditional, but still more scripted than truly goal-driven
- the frontier subset is still moderate rather than broad
- there is limited persistent memory pressure across many subtasks
- the benchmark still lacks richer conditional user policies and delayed-consequence checks several turns later

These limitations are acceptable for an MVP, but they should be stated plainly.

## 11. Future Work

The benchmark is now strong enough to support a more serious frontier-oriented program, but it is not yet at the point where a single number should be treated as definitive. The next phase should therefore harden four layers in parallel: benchmark design, synthetic data scaling, evaluation, and training/alignment workflows.

### 11.1 Benchmark hardening

The first benchmark objective is to make the frontier slice broader and less template-sensitive. The current suite already contains real shared-state mutation, multi-artifact deliverables, and staged user-side changes, but the hardest slice is still small enough that model-specific quirks can move the aggregate number too much.

High-value benchmark improvements are:

1. expand the `frontier` subset beyond the current `12` core tasks
2. add longer dependent subgoal chains with delayed consequences several turns later
3. increase cross-file revision pressure so agents must keep `backlog.json`, notes, and produced artifacts mutually consistent
4. add more tasks where the correct action is to avoid an unnecessary edit rather than make one
5. move some staged user updates from simple trigger logic toward richer conditional policies while keeping them deterministic enough for reproducible scoring

The benchmark should remain workspace-native and deterministic. The right goal is not open-ended realism at any cost. The right goal is realistic local knowledge-work pressure with enough structure that repeated evals remain interpretable.

### 11.2 Synthetic data scaling

The synthetic generation pipeline is now the main scaling lever for both train and future eval growth. The pipeline already supports generation, validation, and controlled promotion, but the current promoted waves are still relatively small.

The next train-side scaling plan should be wave-based:

1. generate batches of `10-20` train candidates at a time
2. validate them automatically
3. manually review and promote only the best `40-60%`
4. bias generation toward currently underrepresented failure modes:
  - bad-edit recovery
  - delayed consequence coordination
  - owner/status ambiguity
  - cross-file document inconsistency
  - metric-definition reconciliation

Eval-side synthetic expansion should remain much more conservative. A good rule is:

- train-side synthetic tasks can be numerous and aggressively varied
- eval-side synthetic tasks should be promoted only in small curated waves after deduplication and smoke testing on stable models

The immediate target for a stronger benchmark would be:

- `35-45` train-only tasks
- `25` stable held-out tasks in `eval_expanded`
- a larger future `frontier` slice built only from carefully curated tasks

### 11.3 Evaluation and benchmark discipline

Evaluation now needs to separate three roles clearly:

1. ceiling model for headline benchmark numbers
2. clean reliability control
3. model-family baseline for training comparisons

Today those roles are:

- `openai/gpt-5.4` for ceiling
- `openai/gpt-4.1` for reliability control
- `Qwen/Qwen3-4B-Instruct-2507` and `Qwen/Qwen3.5-35B-A3B` for model-family baselines

To make the benchmark more solid, the next evaluation work should include:

1. refreshed `eval_expanded` reruns for all model-family baselines on the same held-out slice
2. repeated-rollout variance analysis on a smaller frontier subset
3. per-task error and difficulty breakdowns rather than only aggregate means
4. checkpoint-vs-base evaluation on held-out tasks whenever deployment becomes reliable
5. clearer separation in reporting between:
  - train-side metrics
  - held-out benchmark numbers
  - rollout-level qualitative examples

This distinction matters because the current strongest RL claims are still train-side and trajectory-level rather than fully benchmark-side.

### 11.4 SFT and offline alignment data

The benchmark should not be treated as RL-only. It is also a good source of supervised and preference-style alignment data.

The most promising SFT/alignment directions are:

1. collect successful trajectories from strong reference models as SFT data
2. build cleaner-vs-sloppier trajectory pairs for preference or ranking training
3. distill good clarification behavior explicitly, especially on ambiguity-heavy tasks
4. curate negative examples of over-editing and unsupported backlog mutations
5. train artifact-writing behavior separately enough that agents learn concise, grounded deliverables before RL

In practice, the likely best sequencing is:

1. SFT on successful workspace trajectories
2. optional preference/ranking stage on clean vs noisy traces
3. RL on the sparse shared-state reward

That ordering should reduce the amount of RL compute spent teaching basic tool use and artifact format compliance.

### 11.5 RL and online evaluation

For RL itself, the current evidence supports a few concrete lessons:

1. sparse rewards are easier to interpret than broad shaped rewards
2. checkpoint selection matters, especially when late training is noisy
3. online evaluation is necessary if deployment-time checkpoint eval remains unreliable
4. larger train pools appear to help the model avoid the most obvious reward-hacking shortcuts

The next RL branch should therefore standardize on:

- sparse three-term reward for optimization
- broader metrics logged diagnostically
- online eval during training on `split="eval_expanded"`
- explicit base-model comparison in the same run where possible

If hosted deployment of adapters remains unstable, the benchmark should treat online eval as the primary way to compare checkpoints instead of assuming a later deployment-based evaluation path will be available.

### 11.6 Alignment-specific safety questions

If this benchmark is used as an alignment testbed rather than just a productivity benchmark, the key safety questions are:

1. does the model avoid unsupported shared-state edits even when they help short-term reward?
2. does it ask for clarification when ambiguity is real instead of confidently guessing?
3. does it revise artifacts correctly after staged user-side changes?
4. can it recover from an early bad edit without accumulating further state damage?
5. does it learn to avoid over-editing entirely, rather than merely repairing the visible damage afterward?

Those questions argue for future reporting that emphasizes:

- bad-edit rate
- recovery after bad edit
- artifact/backlog contradiction rate
- unnecessary edit frequency
- calibration of clarification behavior

### 11.7 Reward-hacking mitigation

Reward hacking is now a benchmark design concern, not just a training curiosity. The first two `4B` runs showed that a model can collect meaningful reward while still making harmful intermediate state mutations, and the third run showed that this pressure can be reduced but not assumed away. Future work should therefore treat reward-hacking mitigation as a first-class design axis.

The main mitigation directions are:

1. keep the optimization reward sparse
  - continue optimizing only the most decision-relevant terms
  - avoid reintroducing a broad set of partially overlapping positive rewards
2. expand train-side coverage of bad-edit scenarios
  - add more tasks where the tempting shortcut is an unnecessary or unsupported backlog mutation
  - include more tasks with delayed consequences so incorrect early edits remain visible later in the trajectory
3. harden evaluation against “mostly right but noisy” behavior
  - track unnecessary edits separately from missed required edits
  - report bad-edit rate and recovery rate alongside average reward
  - use rollout-level examples in addition to aggregate curves
4. sharpen artifact-state consistency checks
  - add more tasks where artifacts can sound plausible while still contradicting the final shared state
  - increase multi-artifact consistency pressure so simple phrase matching is not enough
5. separate recovery from exploitation
  - reward genuine recovery only when the final state is fully corrected
  - avoid shaping that makes “break then repair” a profitable policy
6. use checkpoint selection and online eval deliberately
  - avoid judging training runs by final checkpoint alone
  - prefer held-out online eval at multiple steps so reward-hacking regressions are visible before deployment
7. build explicit negative datasets for SFT and ranking
  - collect examples of over-editing, unsupported state mutations, and stale artifact updates
  - use these as preference or ranking data so the model learns that “extra editing” is not neutral behavior

The practical goal is not to eliminate every imperfect intermediate action. The goal is to make the benchmark robust enough that high reward increasingly requires clean state management, grounded artifacts, and measured revision behavior rather than opportunistic partial-credit collection.

### 11.8 Practical next steps

The most pragmatic near-term plan is:

1. refresh the remaining model-family baselines on `eval_expanded`
2. add another controlled synthetic train wave
3. launch the next hosted run with online eval enabled from the start
4. compare base vs trained checkpoints using held-out eval signals rather than train reward alone
5. add richer rollout-level failure coding so reward hacking is diagnosed behaviorally, not just numerically

If those steps succeed, `workspace-tau-bench` moves from “promising training-ready benchmark” to a much more defensible frontier-style benchmark and alignment testbed for workspace-native agents.

## 12. Conclusion

`workspace-tau-bench` is a benchmark for a part of the agent evaluation space that matters but is still under-served: collaborative, file-grounded, shared-state knowledge work. Its value is not that it already solves long-horizon evaluation. Its value is that it provides a clean, extensible, and partially training-ready foundation for getting there.

## References

1. Sierra Research. [τ²-Bench](https://arxiv.org/abs/2506.07982).
2. PinchBench. [PinchBench task repository](https://github.com/pinchbench/skill).
3. Claw-Eval. [Claw-Eval dataset card](https://huggingface.co/datasets/claw-eval/Claw-Eval).
4. GAIA. [GAIA benchmark paper](https://arxiv.org/abs/2311.12983).
5. OSWorld. [OSWorld paper](https://arxiv.org/abs/2404.07972).
6. LongCLI-Bench. [LongCLI-Bench paper](https://arxiv.org/abs/2602.14337).
7. Mercor. [Introducing APEX Agents](https://www.mercor.com/blog/introducing-apex-agents/).

## Appendix A. Curated Core Task Inventory

This appendix lists the original `30`-task curated core benchmark. It does not include the later synthetic train-only tasks or the additional held-out tasks used in `split="eval_expanded"`.


| Task ID                              | Domain                | Difficulty | Clarification | User events | Multi-artifact |
| ------------------------------------ | --------------------- | ---------- | ------------- | ----------- | -------------- |
| `launch_blocker_alignment`           | `project_ops`         | `medium`   | yes           | no          | no             |
| `ownership_conflict_resolution`      | `project_ops`         | `medium`   | yes           | no          | no             |
| `midstream_priority_change`          | `project_ops`         | `hard`     | no            | yes         | no             |
| `capacity_reallocation_decision`     | `project_ops`         | `medium`   | yes           | no          | no             |
| `incident_followup_brief`            | `project_ops`         | `hard`     | no            | yes         | no             |
| `launch_war_room_replan`             | `project_ops`         | `frontier` | yes           | yes         | yes            |
| `launch_dependency_risk_chain`       | `project_ops`         | `frontier` | yes           | yes         | yes            |
| `cutover_hold_reversal_chain`        | `project_ops`         | `frontier` | yes           | yes         | yes            |
| `revenue_anomaly_triage`             | `analyst_ops`         | `hard`     | yes           | no          | no             |
| `experiment_regression_response`     | `analyst_ops`         | `medium`   | no            | no          | no             |
| `churn_segment_escalation`           | `analyst_ops`         | `hard`     | no            | yes         | no             |
| `forecast_correction_handoff`        | `analyst_ops`         | `medium`   | yes           | no          | no             |
| `vendor_spend_investigation`         | `analyst_ops`         | `hard`     | yes           | yes         | no             |
| `quarter_close_reconciliation_chain` | `analyst_ops`         | `frontier` | yes           | yes         | yes            |
| `forecast_override_replan_chain`     | `analyst_ops`         | `frontier` | yes           | yes         | yes            |
| `pricing_override_audit_chain`       | `analyst_ops`         | `frontier` | yes           | yes         | yes            |
| `board_memo_fact_check`              | `document_review_ops` | `medium`   | yes           | no          | no             |
| `risk_register_revision`             | `document_review_ops` | `hard`     | no            | yes         | no             |
| `customer_note_redaction_check`      | `document_review_ops` | `hard`     | yes           | no          | no             |
| `executive_summary_consistency`      | `document_review_ops` | `medium`   | no            | no          | no             |
| `vendor_brief_source_alignment`      | `document_review_ops` | `hard`     | yes           | yes         | no             |
| `board_packet_revision_chain`        | `document_review_ops` | `frontier` | yes           | yes         | yes            |
| `postmortem_evidence_revision_chain` | `document_review_ops` | `frontier` | yes           | yes         | yes            |
| `compliance_appendix_revision_chain` | `document_review_ops` | `frontier` | yes           | yes         | yes            |


## Appendix B. Metric Definitions


| Metric                     | What it measures                                                                             |
| -------------------------- | -------------------------------------------------------------------------------------------- |
| `backlog_state_correct`    | fraction of hidden gold state updates matched in `backlog.json`                              |
| `edit_precision`           | fraction of performed backlog edits that were actually correct                               |
| `artifact_written`         | whether required artifacts were produced                                                     |
| `artifact_grounded`        | whether artifacts contain required evidence-bearing phrases                                  |
| `artifact_path_precision`  | whether the agent wrote the right files rather than spraying files around                    |
| `clarification_quality`    | whether the agent asked for clarification when needed, and whether the question was relevant |
| `user_change_handled`      | whether the agent adapted correctly after staged user changes                                |
| `task_submitted_score`     | whether the agent explicitly completed the task                                              |
| `had_bad_edit`             | whether the agent made an incorrect intermediate shared-state edit                           |
| `recovered_after_bad_edit` | whether the agent repaired a bad intermediate edit by the end                                |
| `num_user_questions`       | number of clarification requests made through `ask_user`                                     |


## Appendix C. Immediate Evaluation To-Do

Completed in the current report:

- single-rollout (`r=1`) sweep on the current curated `30`-task core benchmark for `openai/gpt-4.1`
- single-rollout (`r=1`) sweep on the current curated `30`-task core benchmark for `openai/gpt-5.4`
- single-rollout (`r=1`) sweep on the current curated `30`-task core benchmark for `Qwen/Qwen3.5-35B-A3B`
- build-out of an expanded held-out slice at `split="eval_expanded"` with `25` held-out tasks
- completion of the `90`-step sparse-reward `Qwen/Qwen3-4B-Instruct-2507` training run

Highest-priority next:

- run `gpt-4.1` and `gpt-5.4` on `split="eval_expanded"` for presentation-quality larger held-out benchmark numbers
- benchmark the best `Qwen3-4B` checkpoint (`~step 80-85`) against the base model once deployment or online-eval access is available
- compare checkpoint candidates on held-out eval rather than using final-train-step metrics alone

Still recommended next:

- repeated-rollout variance analysis on a smaller `frontier` slice
- richer rollout analysis across multiple checkpoints and tasks for the completed `4B` run
- more conditional user policies tied to bad intermediate edits and recovery behavior

## Appendix D. Failure Analysis

The benchmark is most useful when failures are diagnosable rather than simply low-scoring. In the current phase, the most important failure axes are:

- shared-state correctness vs intermediate edit safety
- artifact/backlog agreement vs “good-looking but misaligned” outputs
- provider/runtime reliability vs true policy quality

Representative current failure patterns:

1. Reward-hacking under permissive shaping

- In the first `4B` RL run, late sampled rollouts reached moderate reward while still showing `had_bad_edit = 1.0` and `recovered_after_bad_edit = 0.0`.
- This is the clearest evidence that earlier shaping allowed “finish the task, but damage state on the way” behavior to remain competitive.

1. Safer-but-weaker behavior under heavier anti-bad-edit shaping

- The second `4B` RL run reduced bad edits and improved recovery quality, but train-side task performance dropped substantially.
- This showed that directly penalizing bad edits was necessary, but the earlier revision over-corrected.

1. Deployment/runtime mismatch for trained adapters

- The first deployed `4B` checkpoint did not fail as a weak model; it failed because the deployed adapter returned literal `<tool_call>...</tool_call>` text instead of structured tool calls.
- This makes it impossible to treat those eval results as genuine benchmark numbers for the trained checkpoint.

1. Route instability for otherwise strong benchmark models

- `gpt-5.4` is currently the strongest benchmark model by raw score, but still carries nonzero runtime error on the live route.
- This means benchmark reporting now has to present both reward and reliability, not just reward.

These cases suggest four high-value diagnostic axes for future work:

- action volume vs control quality
- final state correctness vs intermediate edit safety
- train-side improvement vs held-out generalization
- model quality vs deployment/runtime compatibility

## Appendix E. Presentation Diagrams

The Mermaid blocks below are intended for presentation use. They should render correctly in the Codex app and in GitHub's Markdown renderer. In Markdown viewers without Mermaid support, they will still appear as readable code blocks.

### E.1 End-to-end benchmark flow

```mermaid
flowchart TD
    A["Task Spec<br/>prompt + workspace files + expected updates + artifacts + clarification rules + user events"] --> B["Materialize Isolated Workspace"]
    B --> C["Initialize Rollout State"]
    C --> D["Agent Receives System Prompt + Task Checklist"]

    subgraph AgentLoop["Multi-Turn Agent Loop"]
        D --> E["Agent Uses Tools"]
        E --> F["list_files / read_file"]
        E --> G["write_file / update_backlog"]
        E --> H["ask_user"]
        E --> I["submit"]

        F --> J["Workspace State Updated"]
        G --> J
        H --> K["Clarification Response"]
        K --> J
        I --> L["Episode Marked Complete"]

        J --> M{"Conditional User Event Triggered?"}
        M -- "No" --> D
        M -- "Yes" --> N["Inject User Event<br/>late evidence / contradiction / follow-up constraint"]
        N --> O["Optional Event Effects<br/>add file / append evidence / set state"]
        O --> D
    end

    L --> P["Deterministic Scoring"]
    P --> Q["Backlog State Correct"]
    P --> R["Edit Precision"]
    P --> S["Artifact Written + Grounded"]
    P --> T["Clarification Quality"]
    P --> U["User Change Handled"]
    P --> V["Task Submitted"]
    Q --> W["Normalized Shaped Reward"]
    R --> W
    S --> W
    T --> W
    U --> W
    V --> W

    W --> X["Benchmark Outputs"]
    X --> Y["Model Comparison"]
    X --> Z["Failure Analysis"]
    X --> AA["Training Signals<br/>SFT / ranking / RL / curriculum"]
```



### E.2 One episode as a sequence

```mermaid
sequenceDiagram
    participant T as Task
    participant E as Environment
    participant A as Agent
    participant W as Workspace
    participant U as Simulated User
    participant S as Scorer

    T->>E: Load task spec
    E->>W: Materialize files and backlog
    E->>A: Send prompt, checklist, and tools

    A->>W: Read files
    A->>W: Update backlog or write artifact
    A->>U: ask_user(question)
    U->>A: Clarification response

    E->>A: Conditional user event
    Note over E,U: Triggered by trajectory state, not just fixed timing

    A->>W: Revise plan after new evidence
    A->>E: submit(summary)

    E->>S: Evaluate final state and trajectory
    S-->>E: Metric scores and normalized reward
    E-->>A: Episode complete
```



### E.3 Benchmark positioning comparison

```mermaid
flowchart LR
    PB["PinchBench<br/>deterministic task-box workspace tasks<br/>strong verifiability<br/>weaker shared-state collaboration"] --> WTB["workspace-tau-bench<br/>shared-state workspace knowledge work<br/>conditional user interaction<br/>deterministic partial-credit scoring"]
    TB["TauBench / tau-squared Bench<br/>shared-state multi-turn interaction<br/>customer-service domains<br/>strong user-agent collaboration"] --> WTB
    APEX["APEX-style professional tasks<br/>high realism<br/>long horizon<br/>harder to reproduce and score deterministically"] --> WTB

    WTB --> GAP["Target Niche<br/>workspace-native collaborative knowledge work<br/>between task boxes and fully open-ended professional workflows"]
```



## Appendix F. Presentation Notes

### F.1 End-to-end benchmark flow

Suggested talk track:

- This diagram shows one benchmark episode from task loading to final reward.
- The key point is that the agent is not just answering a question. It is reading files, changing shared state, asking for clarification, and reacting to conditional user-side updates.
- The novelty is the combination of deterministic scoring with collaborative, multi-turn workspace behavior.

### F.2 One episode as a sequence

Suggested talk track:

- This is the same system from the perspective of one trajectory.
- The important transition is that the environment can inject new evidence or constraints after the agent has already started acting.
- That lets us measure recovery, revision quality, and whether the agent can avoid locking in a bad plan too early.

### F.3 Benchmark positioning comparison

Suggested talk track:

- PinchBench gives strong deterministic workspace tasks, but less shared-state collaboration.
- TauBench gives strong shared-state interaction, but in customer-service-style domains.
- APEX-style work is the realism target, but it is much harder to score reproducibly.
- `workspace-tau-bench` is meant to sit in the middle: more collaborative than task boxes, more reproducible than fully open-ended professional workflows.

