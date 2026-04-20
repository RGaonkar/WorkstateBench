# Synthetic Data Pipeline For `workspace-tau-bench`

## Current schema supports

The task format in [tasks.py](/Users/radhikagaonkar/Documents/interviews/pi_project/workspace_tau_lab/environments/workspace_tau_bench/workspace_tau_bench/tasks.py) already supports the main pieces needed for safe synthetic expansion:

- `task_id`, `category`, `difficulty`
- `prompt`
- `workspace_files`
- `expected_updates`
- `required_artifact` or `required_artifacts`
- `required_artifact_phrases`
- `clarification`
- optional `user_events`
- optional `phases`

The environment split logic in [workspace_tau_bench.py](/Users/radhikagaonkar/Documents/interviews/pi_project/workspace_tau_lab/environments/workspace_tau_bench/workspace_tau_bench/workspace_tau_bench.py) is deterministic:

- `split="eval"` is defined by `DEFAULT_EVAL_TASK_IDS`
- everything else is train by default
- `difficulty`, `category`, and explicit `task_ids` can further filter tasks

This means synthetic expansion can happen without changing the evaluator interface, as long as generated tasks conform to the existing task schema.

## Where to expand safely

### Train-only expansion

Safest first target:

- add new tasks and variants that are **not** added to `DEFAULT_EVAL_TASK_IDS`
- use them only with `split="train"`
- prioritize diversity over benchmark comparability

Best train-only additions:

- recovery-heavy tasks where an early tempting edit can be corrected later
- delayed-consequence tasks where a later user event invalidates an earlier local optimum
- multi-artifact tasks where one artifact can drift out of sync with `backlog.json`
- same domain logic with alternate names, file layouts, and evidence placement

### Eval-only expansion

More conservative:

- add new held-out tasks only after manual review
- prefer new `hard` and `frontier` tasks over more `medium` tasks
- keep eval tasks semantically distinct from train templates, not just lightly reworded clones

Best eval-only additions:

- frontier chains with delayed user events
- multi-phase revision tasks
- tasks with legitimate ambiguity that require asking the user
- tasks where artifact/backlog consistency is easy to score but hard to fake

## Concrete generation pipeline

1. Start from a seed family, not from a blank prompt.
- Pick an existing task family from one domain.
- Extract its structural pattern:
  - evidence files
  - target backlog fields
  - artifact type
  - clarification requirement
  - event timing

2. Generate a structured variant spec.
- Keep the schema fixed.
- Change:
  - ticket IDs, owners, titles, priorities, statuses
  - supporting file names and wording
  - which evidence source is decisive
  - whether clarification is required
  - whether a staged event fires after read/write/update activity

3. Materialize the task as a concrete task dict.
- Produce:
  - `workspace_files`
  - `expected_updates`
  - artifact path(s) and expected phrases
  - `clarification`
  - optional `user_events`
  - optional `phases`

4. Run automatic schema and scoring checks.
- Verify required keys exist.
- Verify every `expected_update.id` exists in `backlog.json`.
- Verify artifact paths are valid relative paths.
- Verify user-event conditions reference real tools and plausible paths.
- Verify the task can be loaded by `build_dataset(...)`.

5. Run manual review before split assignment.
- Reject variants that are near-duplicates of held-out tasks.
- Reject tasks where the right answer is underdetermined without unsupported world knowledge.
- Reject tasks whose artifact phrases can be satisfied by parroting the prompt alone.

6. Assign split intentionally.
- Train-only:
  - keep out of `DEFAULT_EVAL_TASK_IDS`
- Eval-only:
  - add to `DEFAULT_EVAL_TASK_IDS`
  - only after manual review and smoke eval

7. Validate with `prime eval run`.
- Smoke on a stable model first.
- Use `gpt-4.1` or a known-good Qwen base for local quality checks.

## Validation gates

Before adding a generated task to train:

- schema-valid task dict
- deterministic score computation works
- no broken paths or missing backlog IDs
- at least one stable model can complete it without environment/runtime failure
- not obviously duplicative of an eval task

Before adding a generated task to eval:

- all train gates pass
- manual semantic review
- distinct from existing eval tasks in:
  - evidence layout
  - update pattern
  - failure mode
- score is legible from artifacts and backlog state
- at least one reference model produces a non-degenerate distribution across repeated runs

## Highest-value task families to target first

1. Bad-edit recovery tasks
- Directly aligned with the current failure mode.
- Force the agent to choose between premature edits and evidence-gathering.

2. Delayed-consequence frontier chains
- The current frontier slice is still relatively small.
- Add tasks where a user event or newly read file invalidates an earlier update.

3. Multi-artifact consistency tasks
- Push on the currently active 3-term reward:
  - final backlog state
  - artifact/backlog consistency
  - avoiding bad edits

4. Clarification-sensitive ownership/conflict tasks
- Keep these mostly eval-side.
- They are high-value for realism, but easy to overfit if copied into train too directly.

5. Cross-domain template variants
- Same structural challenge, different domain language.
- Useful for train-only scale without contaminating eval semantics.

## Recommended next expansion

- Grow train from `15` tasks to roughly `24-30` tasks using train-only variants.
- Keep the current `15` eval tasks fixed for benchmark continuity.
- Add a second eval-only expansion wave of `6-9` tasks, mostly `hard` and `frontier`.
- Prioritize recovery-heavy and delayed-consequence tasks over raw task-count growth.
