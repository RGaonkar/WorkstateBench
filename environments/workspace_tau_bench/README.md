# workspace-tau-bench

### Overview
- **Environment ID**: `workspace-tau-bench`
- **Short description**: A τ²-style benchmark for workspace knowledge work with shared state, partially conditional user interaction, and deterministic evaluation across project-ops, analyst, and document-review workflows.
- **Tags**: tool-agent-user, tool-use, multi-turn, workspace, knowledge-work

### Task
- **Type**: Multi-turn tool use with a scripted user and mutable workspace state
- **Domain**: Project operations, analyst operations, and document-review operations / knowledge-work triage
- **Scoring**: Deterministic checks over backlog state, written artifacts, clarification behavior, and user-change handling
- **Current coverage**: 51 tasks across 3 domains, including a 27-task frontier subset with multi-phase, multi-artifact, delayed-consequence tasks
- **Default split behavior**: `dataset=train` and `eval_dataset=eval`; use `split="all"` when you want benchmark-wide evaluation

### Quickstart

```bash
prime env install workspace-tau-bench
prime eval run workspace-tau-bench -m openai/gpt-5.4 -a '{"split":"all","max_turns":20}' -n 51
```

For provider routes that sometimes return empty turns during multi-step tool use,
use Prime's retry flag and keep eval concurrency low:

```bash
prime eval run workspace-tau-bench \
  -m anthropic/claude-opus-4.6 \
  -a '{"split":"all","max_turns":20}' \
  --max-retries 2 \
  -c 1
```

### What Is Novel

This environment is inspired by τ²-style dual-control interaction, but targets local workspace knowledge work rather than customer-service domains. It emphasizes:

- shared mutable workspace state
- clarification-seeking when ambiguity is real
- deterministic grading on task state and artifacts
- mid-task user changes that force adaptation
- more conditional user behavior tied to trajectory state
- longer-horizon frontier templates with multiple artifacts, delayed consequences, and staged revision loops
