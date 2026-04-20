# Training Follow-Up Checklist

Run ID: `kb90cxbvqk8obokspjqfr078`

## Capture

- `run_status`
- `final_checkpoint_id`
- `config`: model, `max_steps`, `batch_size`, `rollouts_per_example`, `max_tokens`, env split
- `metrics_export`
- `rollout_export`
- `held_out_eval_export`

## Compare

- `base_eval`: `Qwen/Qwen3-4B-Instruct-2507` on the full held-out benchmark
- `checkpoint_eval`: trained checkpoint on the same benchmark
- `benchmark_delta_gpt_4.1`
- `benchmark_delta_gpt_5.4`
- `training_delta`: sampled reward, `backlog_state_correct`, `edit_precision`, `task_submitted_score`, `had_bad_edit`, `artifact_backlog_consistency`

## Decide

- Continue `4B` if:
  - checkpoint beats base by `>= 0.03` absolute reward on at least one benchmark model and does not regress by more than `0.02` on `task_submitted_score` or `backlog_state_correct`
  - `had_bad_edit <= 0.35`
  - `artifact_backlog_consistency >= 0.30`
- Change reward shaping again if:
  - sampled or held-out reward improves, but `had_bad_edit >= 0.60`
  - or `edit_recovery_quality < 0.20`
  - or `artifact_backlog_consistency < 0.30`
- Consider a larger model only if:
  - checkpoint beats base by `>= 0.05` on both `gpt-4.1` and `gpt-5.4`
  - `had_bad_edit <= 0.25`
  - `edit_precision >= 0.40`
  - `task_submitted_score >= 0.50`

## Current signal

- sampled reward: `0.162 -> 0.439`
- `backlog_state_correct`: `0.000 -> 0.517`
- `edit_precision`: `0.000 -> 0.312`
- `task_submitted_score`: `0.000 -> 0.417`
- `had_bad_edit`: `0.250 -> 1.000`
- `artifact_backlog_consistency`: `0.000 -> 0.267`
