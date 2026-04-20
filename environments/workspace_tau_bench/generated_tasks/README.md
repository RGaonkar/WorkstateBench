# Generated Tasks

This directory is for synthetic `workspace-tau-bench` task candidates.

Recommended flow:

1. Generate candidates into `generated_tasks/staging/`
2. Validate them with `scripts/validate_synthetic_tasks.py`
3. Manually review for quality and split hygiene
4. Promote accepted tasks into the train pool or curated expanded-eval pool with `scripts/promote_synthetic_tasks.py`
5. Keep the original core eval slice stable; use `eval_expanded` for presentation or extended benchmarking

Generation example:

```bash
python environments/workspace_tau_bench/scripts/generate_synthetic_tasks.py \
  --endpoint-id gpt-5.2 \
  --category project_ops \
  --requested-split train \
  --difficulty frontier \
  --num-candidates 5 \
  --focus "bad-edit recovery and delayed consequence coordination"
```

Validation example:

```bash
python environments/workspace_tau_bench/scripts/validate_synthetic_tasks.py \
  environments/workspace_tau_bench/generated_tasks/staging
```

Promotion example:

```bash
python environments/workspace_tau_bench/scripts/promote_synthetic_tasks.py \
  environments/workspace_tau_bench/generated_tasks/staging/20260415T223436Z_gpt-5.2 \
  --split train
```

Expanded eval promotion example:

```bash
python environments/workspace_tau_bench/scripts/promote_synthetic_tasks.py \
  environments/workspace_tau_bench/generated_tasks/staging/20260415T225821Z_gpt-5.2/activation_funnel_evidence_reconciliation.json \
  --split eval_expanded
```

Notes:

- Generated train tasks should stay out of `DEFAULT_EVAL_TASK_IDS`
- Generated eval tasks should be manually reviewed before promotion
- `eval_expanded` is intended for curated presentation/extended benchmarking while the original core `eval` slice remains stable
- Promotion archives wrapper files into `generated_tasks/promoted/train/<timestamp>/`
- Candidate files are wrappers of the form:
  - `meta`: generation provenance and intended split
  - `task`: the actual task dict
