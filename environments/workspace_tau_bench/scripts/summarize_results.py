#!/usr/bin/env python3
"""Summarize workspace-tau-bench eval runs into markdown tables."""

from __future__ import annotations

import argparse
import importlib.util
import json
import statistics
from collections import defaultdict
from pathlib import Path


DEFAULT_MODELS = [
    "openai/gpt-5.4",
    "openai/gpt-5.4-mini",
    "anthropic/claude-sonnet-4.6",
    "anthropic/claude-opus-4.6",
]

HEADLINE_KEYS = [
    "backlog_state_correct",
    "clarification_quality",
    "user_change_handled",
    "artifact_grounded",
    "artifact_backlog_consistency",
    "edit_precision",
    "task_submitted_score",
    "edit_recovery_quality",
]

REWARD_WEIGHTS = {
    "backlog_state_correct": 0.25,
    "edit_precision": 0.14,
    "artifact_written": 0.04,
    "artifact_grounded": 0.10,
    "artifact_path_precision": 0.02,
    "artifact_backlog_consistency": 0.10,
    "clarification_quality": 0.10,
    "user_change_handled": 0.10,
    "task_submitted_score": 0.10,
    "edit_recovery_quality": 0.05,
}


def load_tasks(tasks_py: Path) -> dict[str, dict]:
    spec = importlib.util.spec_from_file_location("wtb_tasks", tasks_py)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return {task["task_id"]: task for task in module.TASKS}


def model_dir_name(model_name: str) -> str:
    provider, model = model_name.split("/", 1)
    return f"workspace-tau-bench--{provider}--{model}"


def latest_results_file(base_dir: Path, model_name: str) -> Path:
    model_dir = base_dir / model_dir_name(model_name)
    candidates = sorted(model_dir.iterdir(), key=lambda path: path.stat().st_mtime, reverse=True)
    if not candidates:
        raise FileNotFoundError(f"No runs found for {model_name}")
    for candidate in candidates:
        results_file = candidate / "results.jsonl"
        if results_file.exists():
            return results_file
    raise FileNotFoundError(f"No completed runs with results.jsonl found for {model_name}")


def load_rows(results_file: Path) -> list[dict]:
    with results_file.open() as handle:
        return [json.loads(line) for line in handle]


def safe_mean(values: list[float]) -> float:
    return statistics.mean(values) if values else 0.0


def corrected_edit_recovery_quality(row: dict) -> float:
    if row.get("had_bad_edit", 0.0) > 0.0:
        return 0.5 if row.get("recovered_after_bad_edit", 0.0) > 0.0 else 0.0
    had_meaningful_action = any(
        row.get(key, 0.0) > 0.0
        for key in ["update_backlog_calls", "write_file_calls", "task_submitted_score"]
    )
    return 1.0 if had_meaningful_action else 0.0


def corrected_reward(row: dict) -> float:
    corrected_metrics = {
        "backlog_state_correct": row.get("backlog_state_correct", 0.0),
        "edit_precision": row.get("edit_precision", 0.0),
        "artifact_written": row.get("artifact_written", 0.0),
        "artifact_grounded": row.get("artifact_grounded", 0.0),
        "artifact_path_precision": row.get("artifact_path_precision", 0.0),
        "artifact_backlog_consistency": row.get("artifact_backlog_consistency", 0.0),
        "clarification_quality": row.get("clarification_quality", 0.0),
        "user_change_handled": row.get("user_change_handled", 0.0),
        "task_submitted_score": row.get("task_submitted_score", 0.0),
        "edit_recovery_quality": corrected_edit_recovery_quality(row),
    }
    return sum(corrected_metrics[key] * REWARD_WEIGHTS[key] for key in REWARD_WEIGHTS)


def summarize_model(rows: list[dict]) -> dict:
    reward_values = [corrected_reward(row) for row in rows]
    domain_scores: dict[str, list[float]] = defaultdict(list)
    frontier_scores: list[float] = []
    headline_scores: dict[str, list[float]] = defaultdict(list)
    frontier_task_scores: dict[str, list[float]] = defaultdict(list)

    for row in rows:
        info = row["info"]
        task_id = info["task_id"]
        domain_scores[info["category"]].append(corrected_reward(row))
        if info["difficulty"] == "frontier":
            frontier_scores.append(corrected_reward(row))
            frontier_task_scores[task_id].append(corrected_reward(row))
        for key in HEADLINE_KEYS:
            if key == "edit_recovery_quality":
                headline_scores[key].append(corrected_edit_recovery_quality(row))
            else:
                headline_scores[key].append(row[key])

    return {
        "overall": safe_mean(reward_values),
        "reward_std": statistics.pstdev(reward_values) if len(reward_values) > 1 else 0.0,
        "errors": sum(1 for row in rows if row.get("error")),
        "total": len(rows),
        "domains": {key: safe_mean(values) for key, values in sorted(domain_scores.items())},
        "frontier": safe_mean(frontier_scores),
        "headline": {key: safe_mean(values) for key, values in headline_scores.items()},
        "frontier_tasks": {
            key: safe_mean(values) for key, values in sorted(frontier_task_scores.items())
        },
    }


def print_summary(model_summaries: dict[str, dict]) -> None:
    print("## Full-suite summary")
    print()
    print("| Model | Overall avg reward | Reward std | Project ops | Analyst ops | Document review ops | Frontier subset | Runtime errors |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for model, summary in model_summaries.items():
        domains = summary["domains"]
        print(
            f"| `{model}` | `{summary['overall']:.3f}` | `{summary['reward_std']:.3f}` | "
            f"`{domains.get('project_ops', 0.0):.3f}` | `{domains.get('analyst_ops', 0.0):.3f}` | "
            f"`{domains.get('document_review_ops', 0.0):.3f}` | `{summary['frontier']:.3f}` | "
            f"`{summary['errors']} / {summary['total']}` |"
        )
    print()

    print("## Frontier task breakdown")
    print()
    frontier_task_ids = sorted(
        {
            task_id
            for summary in model_summaries.values()
            for task_id in summary["frontier_tasks"].keys()
        }
    )
    header = "| Frontier task | " + " | ".join(f"`{model}`" for model in model_summaries) + " |"
    divider = "|---|" + "---:|" * len(model_summaries)
    print(header)
    print(divider)
    for task_id in frontier_task_ids:
        values = " | ".join(
            f"`{model_summaries[model]['frontier_tasks'].get(task_id, 0.0):.3f}`"
            for model in model_summaries
        )
        print(f"| `{task_id}` | {values} |")
    print()

    print("## Headline metrics")
    print()
    print("| Model | Backlog correctness | Clarification quality | User change handled | Artifact grounded | Artifact/backlog consistency | Edit precision | Task submitted | Edit recovery |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for model, summary in model_summaries.items():
        headline = summary["headline"]
        print(
            f"| `{model}` | `{headline['backlog_state_correct']:.3f}` | `{headline['clarification_quality']:.3f}` | "
            f"`{headline['user_change_handled']:.3f}` | `{headline['artifact_grounded']:.3f}` | "
            f"`{headline['artifact_backlog_consistency']:.3f}` | `{headline['edit_precision']:.3f}` | "
            f"`{headline['task_submitted_score']:.3f}` | `{headline['edit_recovery_quality']:.3f}` |"
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "outputs" / "evals",
        help="Directory containing workspace-tau-bench eval outputs.",
    )
    parser.add_argument(
        "--tasks-py",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "workspace_tau_bench" / "tasks.py",
        help="Path to tasks.py for task metadata.",
    )
    parser.add_argument(
        "--models",
        nargs="+",
        default=DEFAULT_MODELS,
        help="Models to summarize, using provider/model format.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    load_tasks(args.tasks_py)
    summaries = {}
    for model in args.models:
        results_file = latest_results_file(args.base_dir, model)
        rows = load_rows(results_file)
        summaries[model] = summarize_model(rows)
    print_summary(summaries)


if __name__ == "__main__":
    main()
