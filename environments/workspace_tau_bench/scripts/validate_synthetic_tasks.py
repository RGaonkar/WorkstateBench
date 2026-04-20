#!/usr/bin/env python3
"""Validate generated workspace-tau-bench task candidates."""

from __future__ import annotations

import argparse
import importlib
import importlib.util
import json
import posixpath
import sys
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
ENV_DIR = SCRIPT_DIR.parent
TASKS_PY = ENV_DIR / "workspace_tau_bench" / "tasks.py"
ENV_PY = ENV_DIR / "workspace_tau_bench" / "workspace_tau_bench.py"
DEFAULT_INPUT_DIR = ENV_DIR / "generated_tasks" / "staging"

SUPPORTED_TOOLS = {
    "list_files",
    "read_file",
    "write_file",
    "update_backlog",
    "ask_user",
    "submit",
}
ALLOWED_CATEGORIES = {"project_ops", "analyst_ops", "document_review_ops"}
ALLOWED_DIFFICULTIES = {"medium", "hard", "frontier"}


def load_module(path: Path, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def load_existing_context() -> tuple[set[str], set[str]]:
    tasks_module = load_module(TASKS_PY, "workspace_tau_bench_tasks_for_validation")
    if str(ENV_DIR) not in sys.path:
        sys.path.insert(0, str(ENV_DIR))
    env_module = importlib.import_module("workspace_tau_bench.workspace_tau_bench")
    existing_task_ids = {task["task_id"] for task in tasks_module.TASKS}
    eval_task_ids = set(env_module.DEFAULT_EVAL_TASK_IDS)
    return existing_task_ids, eval_task_ids


def safe_rel_path(path: str) -> bool:
    normalized = posixpath.normpath(path)
    return not (
        normalized.startswith("../")
        or normalized == ".."
        or normalized.startswith("/")
        or "\\" in path
    )


def load_candidate(path: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    payload = json.loads(path.read_text())
    if "task" in payload and isinstance(payload["task"], dict):
        return payload["task"], payload.get("meta", {})
    return payload, {}


def validate_backlog_json(task: dict[str, Any], errors: list[str]) -> set[str]:
    files = task.get("workspace_files")
    if not isinstance(files, dict):
        errors.append("workspace_files must be an object.")
        return set()
    backlog_raw = files.get("backlog.json")
    if not isinstance(backlog_raw, str):
        errors.append("workspace_files.backlog.json must be a string.")
        return set()
    try:
        backlog = json.loads(backlog_raw)
    except json.JSONDecodeError as exc:
        errors.append(f"backlog.json is not valid JSON: {exc}")
        return set()
    if not isinstance(backlog, list):
        errors.append("backlog.json must decode to a list.")
        return set()
    ids = set()
    for idx, row in enumerate(backlog):
        if not isinstance(row, dict):
            errors.append(f"backlog.json row {idx} is not an object.")
            continue
        item_id = row.get("id")
        if not isinstance(item_id, str):
            errors.append(f"backlog.json row {idx} is missing string id.")
            continue
        ids.add(item_id)
    return ids


def validate_task(
    path: Path,
    task: dict[str, Any],
    meta: dict[str, Any],
    *,
    existing_task_ids: set[str],
    seen_task_ids: set[str],
    eval_task_ids: set[str],
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    required_str_fields = ["task_id", "category", "difficulty", "prompt"]
    for field in required_str_fields:
        value = task.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field} must be a non-empty string.")

    task_id = task.get("task_id")
    if isinstance(task_id, str):
        if task_id in existing_task_ids:
            errors.append(f"task_id {task_id!r} already exists in tasks.py.")
        if task_id in seen_task_ids:
            errors.append(f"task_id {task_id!r} is duplicated in this validation batch.")
        seen_task_ids.add(task_id)

    if task.get("category") not in ALLOWED_CATEGORIES:
        errors.append(f"category must be one of {sorted(ALLOWED_CATEGORIES)}.")
    if task.get("difficulty") not in ALLOWED_DIFFICULTIES:
        errors.append(f"difficulty must be one of {sorted(ALLOWED_DIFFICULTIES)}.")

    files = task.get("workspace_files")
    if not isinstance(files, dict):
        errors.append("workspace_files must be an object.")
        files = {}
    for required_path in ["backlog.json", "requirements.md"]:
        if required_path not in files:
            errors.append(f"workspace_files must include {required_path!r}.")
    for rel_path, content in files.items():
        if not isinstance(rel_path, str) or not safe_rel_path(rel_path):
            errors.append(f"Invalid relative workspace file path: {rel_path!r}.")
        if not isinstance(content, str):
            errors.append(f"workspace_files[{rel_path!r}] must be a string.")

    backlog_ids = validate_backlog_json(task, errors)

    expected_updates = task.get("expected_updates")
    if not isinstance(expected_updates, list) or not expected_updates:
        errors.append("expected_updates must be a non-empty list.")
        expected_updates = []
    for idx, row in enumerate(expected_updates):
        if not isinstance(row, dict):
            errors.append(f"expected_updates[{idx}] must be an object.")
            continue
        for key in ["id", "field", "value"]:
            if not isinstance(row.get(key), str) or not row[key]:
                errors.append(f"expected_updates[{idx}].{key} must be a non-empty string.")
        if isinstance(row.get("id"), str) and backlog_ids and row["id"] not in backlog_ids:
            errors.append(f"expected_updates[{idx}].id {row['id']!r} not found in backlog.json.")

    has_single_artifact = "required_artifact" in task or "required_artifact_phrases" in task
    has_multi_artifacts = "required_artifacts" in task
    if has_single_artifact and has_multi_artifacts:
        errors.append("Use either required_artifact* or required_artifacts, not both.")
    elif has_multi_artifacts:
        artifacts = task.get("required_artifacts")
        if not isinstance(artifacts, list) or not artifacts:
            errors.append("required_artifacts must be a non-empty list.")
        else:
            for idx, artifact in enumerate(artifacts):
                if not isinstance(artifact, dict):
                    errors.append(f"required_artifacts[{idx}] must be an object.")
                    continue
                path_value = artifact.get("path")
                if not isinstance(path_value, str) or not safe_rel_path(path_value):
                    errors.append(f"required_artifacts[{idx}].path must be a safe relative path.")
                phrases = artifact.get("phrases")
                if not isinstance(phrases, list) or not all(isinstance(p, str) and p for p in phrases):
                    errors.append(f"required_artifacts[{idx}].phrases must be a non-empty list of strings.")
    else:
        artifact_path = task.get("required_artifact")
        artifact_phrases = task.get("required_artifact_phrases")
        if not isinstance(artifact_path, str) or not safe_rel_path(artifact_path):
            errors.append("required_artifact must be a safe relative path.")
        if not isinstance(artifact_phrases, list) or not all(
            isinstance(p, str) and p for p in artifact_phrases
        ):
            errors.append("required_artifact_phrases must be a non-empty list of strings.")

    clarification = task.get("clarification")
    if not isinstance(clarification, dict):
        errors.append("clarification must be an object.")
    else:
        if not isinstance(clarification.get("required"), bool):
            errors.append("clarification.required must be a bool.")
        keywords = clarification.get("keywords")
        if not isinstance(keywords, list) or not all(isinstance(k, str) for k in keywords):
            errors.append("clarification.keywords must be a list of strings.")
        response = clarification.get("response")
        if not isinstance(response, str):
            errors.append("clarification.response must be a string.")
        if clarification.get("required") and not response:
            errors.append("clarification.response must be non-empty when clarification.required is true.")

    if "phases" in task:
        phases = task["phases"]
        if not isinstance(phases, list) or not all(isinstance(p, str) and p for p in phases):
            errors.append("phases must be a list of non-empty strings.")

    if "user_events" in task:
        user_events = task["user_events"]
        if not isinstance(user_events, list):
            errors.append("user_events must be a list.")
        else:
            for idx, event in enumerate(user_events):
                if not isinstance(event, dict):
                    errors.append(f"user_events[{idx}] must be an object.")
                    continue
                trigger_tool = event.get("trigger_tool")
                trigger_tools = event.get("trigger_tools", [])
                if trigger_tool and trigger_tool not in SUPPORTED_TOOLS:
                    errors.append(f"user_events[{idx}].trigger_tool {trigger_tool!r} is unsupported.")
                if trigger_tools:
                    if not isinstance(trigger_tools, list) or not all(t in SUPPORTED_TOOLS for t in trigger_tools):
                        errors.append(f"user_events[{idx}].trigger_tools must reference supported tools.")
                message = event.get("message")
                content = event.get("content")
                if not (
                    isinstance(message, str)
                    and message
                    or isinstance(content, str)
                    and content
                ):
                    errors.append(
                        f"user_events[{idx}] must include a non-empty 'message' or 'content' field."
                    )
                for key in [
                    "requires_read_paths",
                    "requires_unread_paths",
                    "requires_written_paths",
                    "requires_missing_written_paths",
                ]:
                    if key in event and (
                        not isinstance(event[key], list)
                        or not all(isinstance(p, str) and safe_rel_path(p) for p in event[key])
                    ):
                        errors.append(f"user_events[{idx}].{key} must be a list of safe relative paths.")

    requested_split = meta.get("requested_split")
    if requested_split == "train" and task_id in eval_task_ids:
        errors.append(f"Train candidate {task_id!r} overlaps DEFAULT_EVAL_TASK_IDS.")
    if requested_split == "eval" and task_id not in eval_task_ids:
        warnings.append(
            "Eval candidate is not in DEFAULT_EVAL_TASK_IDS yet; manual promotion will be required."
        )
    if requested_split not in {None, "train", "eval"}:
        warnings.append(f"Unknown requested_split {requested_split!r} in metadata.")

    prompt = task.get("prompt")
    if isinstance(prompt, str):
        artifact_phrases: list[str] = []
        if isinstance(task.get("required_artifact_phrases"), list):
            artifact_phrases.extend(task["required_artifact_phrases"])
        if isinstance(task.get("required_artifacts"), list):
            for artifact in task["required_artifacts"]:
                if isinstance(artifact, dict) and isinstance(artifact.get("phrases"), list):
                    artifact_phrases.extend([p for p in artifact["phrases"] if isinstance(p, str)])
        if artifact_phrases and all(phrase in prompt for phrase in artifact_phrases):
            warnings.append("All artifact phrases appear verbatim in the prompt; this may be too easy to game.")

    return errors, warnings


def collect_input_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted(path.rglob("*.json"))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "path",
        nargs="?",
        type=Path,
        default=DEFAULT_INPUT_DIR,
        help="Candidate file or directory to validate.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    existing_task_ids, eval_task_ids = load_existing_context()
    files = collect_input_files(args.path)
    if not files:
        raise SystemExit(f"No candidate JSON files found under {args.path}")

    seen_task_ids: set[str] = set()
    total_errors = 0
    total_warnings = 0

    for path in files:
        task, meta = load_candidate(path)
        errors, warnings = validate_task(
            path,
            task,
            meta,
            existing_task_ids=existing_task_ids,
            seen_task_ids=seen_task_ids,
            eval_task_ids=eval_task_ids,
        )
        status = "OK"
        if errors:
            status = "ERROR"
        elif warnings:
            status = "WARN"
        print(f"[{status}] {path}")
        for error in errors:
            print(f"  error: {error}")
        for warning in warnings:
            print(f"  warn:  {warning}")
        total_errors += len(errors)
        total_warnings += len(warnings)

    print(
        f"\nValidated {len(files)} file(s): {total_errors} error(s), {total_warnings} warning(s)."
    )
    if total_errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
