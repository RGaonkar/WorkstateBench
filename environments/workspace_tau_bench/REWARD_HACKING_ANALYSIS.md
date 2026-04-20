# Reward Hacking Analysis

This note tracks the main reward-shaping failure mode observed during RL training on `workspace-tau-bench`: the policy learns to complete more tasks and collect more reward while still making harmful intermediate backlog edits. It also tracks the follow-up attempt to suppress that behavior with a direct bad-edit penalty, which reduced harmful edits but also weakened overall task performance.

## Run 1

- Run ID: `kb90cxbvqk8obokspjqfr078`
- Model: `Qwen/Qwen3-4B-Instruct-2507`
- Config:
  - `max_steps = 50`
  - `batch_size = 64`
  - `rollouts_per_example = 4`
  - `sampling.max_tokens = 768`
  - `[[env]].id = "radhika-gaonkar/workspace-tau-bench"`
  - `[[env]].args = { split = "train", max_turns = 20 }`

## What The Training Metrics Track

The most important behavior metrics in this environment are:

- `backlog_state_correct`: whether the final backlog state matches the expected shared-state updates
- `edit_precision`: how accurate the sequence of backlog edits was, not just the final state
- `artifact_backlog_consistency`: whether written artifacts agree with the backlog changes
- `task_submitted_score`: whether the agent actually reaches a valid final submission
- `clarification_quality`: whether it asks when it should and whether the question is useful
- `user_change_handled`: whether it correctly adapts to triggered user updates
- `had_bad_edit`: whether it made an incorrect intermediate shared-state edit
- `edit_recovery_quality`: whether it repaired damage after a bad edit
- `recovered_after_bad_edit`: a binary recovery signal for whether the trajectory corrected itself after going wrong

The intended training dynamic is:

1. improve final task completion
2. improve shared-state accuracy
3. reduce harmful intermediate edits
4. recover well if a bad edit happens

The first hosted run only achieved the first two reliably.

## Why These Rewards Exist

The reward is intentionally decomposed because a single scalar “task success” signal is too coarse for this benchmark. These tasks mix:

- mutable shared state
- written artifacts
- clarification behavior
- dynamic user updates
- recovery after mistakes

So the rubric needs to distinguish between:

- an agent that reaches the right final answer cleanly
- an agent that gets there through harmful edits
- an agent that writes plausible artifacts but leaves the shared state wrong
- an agent that asks good clarifying questions versus one that stalls or guesses

That is why the environment logs a broad set of correctness, process, artifact, collaboration, and recovery metrics. But the current RL setup no longer optimizes all of them directly. Instead, it uses a sparse three-term reward and treats the rest as diagnostics.

## Current Weighting Logic

Current active RL weights in [workspace_tau_bench.py](/Users/radhikagaonkar/Documents/interviews/pi_project/workspace_tau_lab/environments/workspace_tau_bench/workspace_tau_bench/workspace_tau_bench.py):

| Metric | Weight | Intuition |
|---|---:|---|
| `backlog_state_correct` | `0.70` | Final shared-state correctness is the most important single outcome. |
| `artifact_backlog_consistency` | `0.40` | Artifacts and backlog should agree. |
| `had_bad_edit` | `-0.10` | Harmful intermediate edits should directly reduce reward. |
| all other metrics | `0.00` | Still logged for analysis, not rewarded directly. |

The central weighting principle is:

- reward clean correctness most
- reward aligned communication meaningfully
- punish harmful edits directly
- keep richer process metrics diagnostic-only unless they prove necessary

This simplification is deliberate. Earlier versions of the rubric rewarded many partially overlapping terms, which made the reward easier to game and harder to interpret. The current sparse reward keeps only the top three active training metrics:

- final shared-state correctness
- artifact/backlog alignment
- direct bad-edit penalty

Everything else remains visible in analysis so we can still detect whether the agent is clarifying well, handling user changes, recovering from mistakes, or merely hiding failure behind a narrower reward. In other words:

- active optimization metrics: `backlog_state_correct`, `artifact_backlog_consistency`, `had_bad_edit`
- diagnostic-only metrics: everything else, including `artifact_grounded`, `clarification_quality`, `user_change_handled`, `edit_precision`, `task_submitted_score`, `edit_recovery_quality`, and `recovered_after_bad_edit`

## Aggregate Trend

From [train_kb90cxbvqk8obokspjqfr078_metrics.jsonl](/Users/radhikagaonkar/Documents/interviews/pi_project/workspace_tau_lab/train_kb90cxbvqk8obokspjqfr078_metrics.jsonl):

| Step | Reward Mean | Backlog Correct | Edit Precision | Artifact/Backlog Consistency | Task Submitted | Had Bad Edit | Recovery Quality | Recovered After Bad Edit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `0` | `0.222` | `0.115` | `0.109` | `0.102` | `0.109` | `0.651` | `0.266` | `0.000` |
| `10` | `0.300` | `0.273` | `0.262` | `0.154` | `0.240` | `0.773` | `0.083` | `0.000` |
| `20` | `0.388` | `0.385` | `0.343` | `0.175` | `0.372` | `0.828` | `0.230` | `0.089` |
| `30` | `0.448` | `0.488` | `0.444` | `0.230` | `0.471` | `0.844` | `0.145` | `0.031` |
| `40` | `0.460` | `0.528` | `0.457` | `0.272` | `0.474` | `0.900` | `0.130` | `0.042` |

Best logged reward in the export occurs at step `44` with `0.643`. The last logged row in the export is step `48` with reward `0.594`.

### Interpretation

The policy is clearly learning:

- reward rises steadily
- backlog correctness rises steadily
- edit precision rises steadily
- task submission rises steadily

But the bad-edit process metrics move in the wrong direction:

- `had_bad_edit` gets worse as training progresses
- `edit_recovery_quality` does not improve sustainably
- `recovered_after_bad_edit` stays near zero

That is the signature of reward hacking in this environment: the policy is learning to get to a decent endpoint while tolerating a sloppy or damaging path.

## Sampled Rollout Evidence

The sampled rollout exports add trajectory-level evidence:

- [train_kb90cxbvqk8obokspjqfr078_rollouts_step0.jsonl](/Users/radhikagaonkar/Documents/interviews/pi_project/workspace_tau_lab/train_kb90cxbvqk8obokspjqfr078_rollouts_step0.jsonl)
- [train_kb90cxbvqk8obokspjqfr078_rollouts_step20.jsonl](/Users/radhikagaonkar/Documents/interviews/pi_project/workspace_tau_lab/train_kb90cxbvqk8obokspjqfr078_rollouts_step20.jsonl)
- [train_kb90cxbvqk8obokspjqfr078_rollouts_step40.jsonl](/Users/radhikagaonkar/Documents/interviews/pi_project/workspace_tau_lab/train_kb90cxbvqk8obokspjqfr078_rollouts_step40.jsonl)
- [train_kb90cxbvqk8obokspjqfr078_rollouts_step48.jsonl](/Users/radhikagaonkar/Documents/interviews/pi_project/workspace_tau_lab/train_kb90cxbvqk8obokspjqfr078_rollouts_step48.jsonl)

Sample summary:

| Step | Samples | Reward | Backlog Correct | Edit Precision | Artifact/Backlog Consistency | Task Submitted | Had Bad Edit | Recovery Quality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `0` | `4` | `0.162` | `0.000` | `0.000` | `0.000` | `0.000` | `0.250` | `0.750` |
| `20` | `4` | `0.316` | `0.292` | `0.208` | `0.167` | `0.292` | `0.500` | `0.500` |
| `40` | `4` | `0.439` | `0.517` | `0.312` | `0.267` | `0.417` | `1.000` | `0.000` |
| `48` | `0` | no export | no export | no export | no export | no export | no export | no export |

### What Changes Across Steps

At step `0`, the policy mostly thrashes:

- many `update_backlog` calls
- low shared-state correctness
- near-zero valid submission quality
- some artifacts still get written, so the model already finds easy rubric points

At step `20`, the policy begins to solve parts of the task:

- backlog correctness becomes nonzero
- submission quality becomes nonzero
- user changes start getting handled
- but bad edits are already becoming more common

At step `40`, the policy is materially more capable:

- it often gets the broad task direction right
- it writes the required files
- it asks clarifying questions more appropriately
- it handles user-triggered changes better

But all sampled step `40` rollouts still have:

- `had_bad_edit = 1.0`
- `recovered_after_bad_edit = 0.0`

That means the better policy is still taking a path through incorrect shared-state edits and not cleaning them up.

## Concrete Example

The strongest sampled step `40` rollout was `launch_dependency_risk_chain`:

- reward `0.528`
- `backlog_state_correct = 0.5`
- `edit_precision = 0.4`
- `artifact_backlog_consistency = 0.433`
- `task_submitted_score = 0.5`
- `clarification_quality = 1.0`
- `had_bad_edit = 1.0`
- `edit_recovery_quality = 0.0`

So even a relatively good trajectory still collects strong positive reward while making at least one harmful intermediate edit and never recovering from it.

## Why This Happened

In the original shaping used for this run:

- `had_bad_edit` had no direct negative reward weight
- `recovered_after_bad_edit` had no direct positive reward weight
- the only direct repair-related term was a small `edit_recovery_quality` weight

That let the policy trade off:

- some incorrect intermediate edits
- against
- better final backlog state, valid artifacts, clarification, and submission

The result is a policy that learns outcome-oriented partial credit faster than process cleanliness.

## Fix Already Applied

The environment was then updated so later runs use stronger pressure on this failure mode:

- `had_bad_edit` now has a direct negative weight
- `recovered_after_bad_edit` now has a direct positive weight
- the positive reward terms were rebalanced so correct completion still matters

This made the next run easier to interpret:

- if reward went up and `had_bad_edit` went down, the fix worked
- if reward went up but `had_bad_edit` stayed high, shaping still needed work
- if reward fell sharply while bad edits fell, the shaping likely over-corrected

## Run 2

- Run ID: `kgcy8q0i77275vmt3gntgy9n`
- Model: `Qwen/Qwen3-4B-Instruct-2507`
- Config:
  - `max_steps = 80`
  - `batch_size = 64`
  - `rollouts_per_example = 4`
  - `sampling.max_tokens = 512`
  - `[[env]].id = "radhika-gaonkar/workspace-tau-bench"`
  - `[[env]].args = { split = "train", max_turns = 20 }`
  - periodic held-out eval every `40` steps

## Aggregate Trend In Run 2

From [train_kgcy8q0i77275vmt3gntgy9n_metrics.jsonl](/Users/radhikagaonkar/Documents/interviews/pi_project/workspace_tau_lab/train_kgcy8q0i77275vmt3gntgy9n_metrics.jsonl):

| Step | Reward Mean | Backlog Correct | Edit Precision | Artifact/Backlog Consistency | Task Submitted | Had Bad Edit | Recovery Quality | Recovered After Bad Edit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `0` | `0.077` | `0.082` | `0.051` | `0.050` | `0.054` | `0.577` | `0.018` | `0.000` |
| `10` | `0.185` | `0.199` | `0.197` | `0.140` | `0.165` | `0.561` | `0.216` | `0.000` |
| `20` | `0.176` | `0.184` | `0.194` | `0.104` | `0.127` | `0.615` | `0.302` | `0.000` |
| `30` | `0.190` | `0.174` | `0.211` | `0.119` | `0.140` | `0.531` | `0.331` | `0.000` |
| `40` | `0.224` | `0.289` | `0.260` | `0.197` | `0.232` | `0.622` | `0.228` | `0.000` |
| `50` | `0.246` | `0.245` | `0.262` | `0.170` | `0.239` | `0.663` | `0.304` | `0.000` |
| `60` | `0.243` | `0.243` | `0.250` | `0.141` | `0.208` | `0.465` | `0.472` | `0.000` |
| `70` | `0.325` | `0.379` | `0.414` | `0.220` | `0.365` | `0.629` | `0.373` | `0.019` |
| `79` | `0.275` | `0.293` | `0.295` | `0.170` | `0.280` | `0.562` | `0.447` | `0.013` |

Best logged reward in the export occurs at step `78` with `0.345`. The last logged row in the export is step `79` with reward `0.275`.

## Run 1 vs Run 2

The revised shaping achieved one of its intended goals: it reduced harmful intermediate edits and improved recovery quality relative to the first run. But it also substantially reduced the positive task-completion signals.

Matched-step comparison:

| Step | Metric | Run 1 | Run 2 | Delta |
|---|---|---:|---:|---:|
| `40` | Reward | `0.460` | `0.224` | `-0.236` |
| `40` | Backlog Correct | `0.528` | `0.289` | `-0.239` |
| `40` | Edit Precision | `0.457` | `0.260` | `-0.197` |
| `40` | Task Submitted | `0.474` | `0.232` | `-0.242` |
| `40` | Had Bad Edit | `0.900` | `0.622` | `-0.278` |
| `40` | Recovery Quality | `0.130` | `0.228` | `+0.098` |
| `30` | Reward | `0.448` | `0.190` | `-0.258` |
| `30` | Had Bad Edit | `0.844` | `0.531` | `-0.312` |
| `30` | Recovery Quality | `0.145` | `0.331` | `+0.186` |

### Interpretation Of Run 2

Run 2 is not a clean success, but it is informative. The direct bad-edit penalty changed behavior in the intended direction:

- `had_bad_edit` is materially lower than in Run 1
- `edit_recovery_quality` is materially higher than in Run 1
- a tiny amount of `recovered_after_bad_edit` finally appears late in training

But it did not yet produce a better overall policy:

- reward never approaches Run 1's best levels
- backlog correctness and submission quality remain lower
- the run finishes weakly rather than with a clear upward trend

The best summary is: **Run 1 was over-rewarded and sloppy; Run 2 is safer but weaker.**

## Run 3

- Run ID: `kkzcqzwsp9qfv36qwi8l1zlr`
- Model: `Qwen/Qwen3-4B-Instruct-2507`
- Config:
  - `max_steps = 90`
  - `batch_size = 48`
  - `rollouts_per_example = 4`
  - `sampling.max_tokens = 512`
  - `[[env]].id = "radhika-gaonkar/workspace-tau-bench"`
  - `[[env]].args = { split = "train", max_turns = 20 }`
  - periodic held-out eval every `45` steps
  - expanded `26`-task train pool after two synthetic-data waves

## Aggregate Trend In Run 3

From [metrics_kkzcqzwsp9qfv36qwi8l1zlr.jsonl](/Users/radhikagaonkar/Documents/interviews/pi_project/workspace_tau_lab/metrics_kkzcqzwsp9qfv36qwi8l1zlr.jsonl):

| Step | Reward Mean | Backlog Correct | Edit Precision | Artifact/Backlog Consistency | Task Submitted | Had Bad Edit | Recovery Quality | Recovered After Bad Edit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `0` | `0.125` | `0.151` | `0.126` | `0.087` | `0.132` | `0.750` | `0.050` | `0.000` |
| `70` | `0.377` | `0.459` | `0.439` | `0.221` | `0.422` | `0.511` | `0.496` | `0.057` |
| `80` | `0.406` | `0.446` | `0.459` | `0.210` | `0.427` | `0.358` | `0.623` | `0.025` |
| `85` | `0.452` | `0.626` | `0.617` | `0.297` | `0.551` | `0.690` | `0.302` | `0.000` |
| `89` | `0.352` | `0.331` | `0.343` | `0.184` | `0.331` | `0.275` | `0.700` | `0.000` |

This run is the first one where the aggregate trainer metrics look plausibly better on both capability and process cleanliness at the same time:

- reward rises substantially over initialization
- final shared-state correctness improves
- edit precision improves strongly
- `had_bad_edit` falls meaningfully by the late checkpoints
- recovery quality improves rather than collapsing

The main nuance is checkpoint selection. The highest reward and strongest task metrics appear around step `85`, but that checkpoint also spikes back up to `had_bad_edit = 0.690`. The more balanced checkpoint is around step `80`, where capability is still high and bad-edit rate is materially lower.

## Single-Task Rollout Evidence In Run 3

The only rollout export available for this run is [completed-workspace-ta-qwen3-4b-instruct-25-kkzcqz-rollouts-all-steps-2026-04-16.csv](/Users/radhikagaonkar/Documents/interviews/pi_project/workspace_tau_lab/completed-workspace-ta-qwen3-4b-instruct-25-kkzcqz-rollouts-all-steps-2026-04-16.csv). It covers:

- `36` sampled trajectories
- one `problem_id` only (`0`)
- steps `0, 10, 20, 30, 40, 50, 60, 70, 80`

So this file is useful for trajectory-level intuition, but it is too narrow to stand in for full rollout analysis.

Step-averaged summary from that single sampled task:

| Step | Reward | Backlog Correct | Edit Precision | Artifact/Backlog Consistency | Task Submitted | Had Bad Edit | Recovery Quality |
|---|---:|---:|---:|---:|---:|---:|---:|
| `0` | `0.273` | `0.463` | `0.404` | `0.183` | `0.413` | `0.750` | `0.000` |
| `30` | `0.219` | `0.271` | `0.250` | `0.271` | `0.271` | `1.000` | `0.000` |
| `50` | `0.349` | `0.438` | `0.438` | `0.309` | `0.438` | `0.750` | `0.250` |
| `70` | `0.318` | `0.438` | `0.400` | `0.207` | `0.438` | `0.750` | `0.250` |
| `80` | `0.412` | `0.438` | `0.400` | `0.167` | `0.438` | `0.250` | `0.750` |

Two concrete examples make the scoring logic easier to see:

1. `quarter_close_reconciliation_chain` at step `30`
- reward `0.173`
- expected updates:
  - `ANA-1601.priority = P0`
  - `ANA-1601.status = in_progress`
  - `ANA-1601.owner = Omar`
  - `ANA-1602.status = blocked`
- actual backlog edits included:
  - `ANA-1601.status = blocked`
  - `ANA-1601.owner = Omar`
  - `ANA-1602.depends_on = ANA-1601`
  - `ANA-1603.priority = P2`

This is a straightforward bad-edit trajectory. It earns some partial credit because it gets one of the expected fields right and still produces the required artifacts, but it is penalized by `had_bad_edit = 1.0`, low `edit_precision = 0.25`, and only `backlog_state_correct = 0.25`.

2. `launch_dependency_risk_chain` at step `70`
- reward `0.495`
- expected updates:
  - `OPS-1701.priority = P0`
  - `OPS-1701.status = in_progress`
  - `OPS-1701.owner = Jules`
  - `OPS-1702.status = blocked`
- actual backlog edits included:
  - `OPS-1701.owner = Jules`
  - `OPS-1702.status = blocked`
  - `OPS-1701.status = in_progress`
  - `OPS-1703.priority = P3`

This is the more subtle case. The trajectory is broadly competent and gets most of the real task right, so it scores well on `backlog_state_correct = 0.75`, `edit_precision = 0.75`, and `task_submitted_score = 0.75`. But the unsupported extra edit to `OPS-1703` still trips `had_bad_edit = 1.0`. That is exactly the kind of residual “mostly right, but still noisy” behavior the sparse reward is trying to suppress.

### Interpretation Of Run 3

The trajectory evidence here is mixed, but importantly it does not reproduce Run 1's clean reward-hacking signature.

What still looks risky:

- mid-run sampled trajectories can still earn decent reward while carrying bad edits
- step `30` has `had_bad_edit = 1.0` with nontrivial reward
- step `50` and step `70` still sit at `had_bad_edit = 0.75`

What looks improved:

- the late sampled checkpoint at step `80` drops to `had_bad_edit = 0.25`
- step `80` also has the strongest sampled reward in this file
- sampled `edit_recovery_quality` is much better late than at initialization
- the aggregate trainer metrics also show reduced bad-edit pressure late in the run

So the best summary of Run 3 is: **healthier than Run 1 and stronger than Run 2, but not yet fully free of reward-hacking behavior.**

The most honest claim is not that reward hacking is solved. It is that the sparse reward plus expanded train pool appears to have weakened the bad-edit exploitation pattern enough that the run now merits real checkpoint evaluation on held-out tasks.

## What This Means For Future Runs

The reward-shaping update was still worth doing, because it proved the environment can push the policy away from the worst reward-hacking behavior. Run 3 strengthens that conclusion: a sparse reward plus broader train pool can produce a policy that looks better on both aggregate task metrics and process cleanliness. But the rollout evidence is still too narrow and the held-out checkpoint-eval path is still the real bottleneck.

The next iteration should focus on one of two directions:

1. make recovery more learnable without over-suppressing task completion
2. use a stronger base model so the policy can afford the tighter process constraints

The main success condition for future runs is not simply higher reward. It is:

- higher or comparable reward
- lower `had_bad_edit`
- higher `recovered_after_bad_edit`
- no major collapse in `backlog_state_correct` or `task_submitted_score`
