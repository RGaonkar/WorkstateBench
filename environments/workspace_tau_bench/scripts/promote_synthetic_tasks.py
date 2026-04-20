#!/usr/bin/env python3
"""Promote validated synthetic workspace-tau-bench tasks into the local task pool."""

from __future__ import annotations

import argparse
import importlib.util
import json
import pprint
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
ENV_DIR = SCRIPT_DIR.parent
TASKS_PY = ENV_DIR / "workspace_tau_bench" / "tasks.py"
DEFAULT_STAGING_DIR = ENV_DIR / "generated_tasks" / "staging"
PROMOTED_ROOT = ENV_DIR / "generated_tasks" / "promoted"
VALIDATOR_PY = SCRIPT_DIR / "validate_synthetic_tasks.py"


def load_module(path: Path, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


validator = load_module(VALIDATOR_PY, "workspace_tau_bench_synthetic_validator")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "paths",
        nargs="*",
        type=Path,
        default=[DEFAULT_STAGING_DIR],
        help="Candidate files or directories to promote.",
    )
    parser.add_argument(
        "--split",
        choices=["train", "eval_expanded"],
        default="train",
        help="Promotion target. Train is the default and safest path.",
    )
    parser.add_argument(
        "--allow-warnings",
        action="store_true",
        help="Allow promotion when validation emits warnings but no errors.",
    )
    parser.add_argument(
        "--archive-only",
        action="store_true",
        help="Archive validated wrappers without editing tasks.py.",
    )
    return parser.parse_args()


def collect_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        files.extend(validator.collect_input_files(path))
    deduped = sorted({path.resolve() for path in files})
    return [Path(path) for path in deduped]


def validate_candidates(paths: list[Path], *, allow_warnings: bool) -> list[tuple[Path, dict[str, Any], dict[str, Any]]]:
    existing_task_ids, eval_task_ids = validator.load_existing_context()
    seen_task_ids: set[str] = set()
    promoted: list[tuple[Path, dict[str, Any], dict[str, Any]]] = []

    for path in paths:
        task, meta = validator.load_candidate(path)
        errors, warnings = validator.validate_task(
            path,
            task,
            meta,
            existing_task_ids=existing_task_ids,
            seen_task_ids=seen_task_ids,
            eval_task_ids=eval_task_ids,
        )
        if errors:
            raise SystemExit(
                f"Refusing to promote {path} because validation found errors:\n"
                + "\n".join(f"- {error}" for error in errors)
            )
        if warnings and not allow_warnings:
            raise SystemExit(
                f"Refusing to promote {path} because validation found warnings:\n"
                + "\n".join(f"- {warning}" for warning in warnings)
                + "\nRe-run with --allow-warnings if you intend to promote anyway."
            )
        promoted.append((path, task, meta))
    return promoted


def render_task(task: dict[str, Any]) -> str:
    return pprint.pformat(task, width=88, sort_dicts=False)


def append_tasks_to_python_file(tasks: list[dict[str, Any]]) -> None:
    source = TASKS_PY.read_text()
    marker = "\n]"
    idx = source.rfind(marker)
    if idx == -1:
        raise SystemExit(f"Could not find TASKS list terminator in {TASKS_PY}")

    addition = ""
    for task in tasks:
        addition += textwrap_indent(render_task(task), "    ") + ",\n"
    updated = source[:idx] + addition + source[idx:]
    TASKS_PY.write_text(updated)


def textwrap_indent(text: str, prefix: str) -> str:
    return "\n".join(prefix + line if line else prefix for line in text.splitlines())


def archive_wrappers(
    entries: list[tuple[Path, dict[str, Any], dict[str, Any]]], *, split: str
) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    archive_dir = PROMOTED_ROOT / split / stamp
    archive_dir.mkdir(parents=True, exist_ok=False)

    manifest: list[dict[str, Any]] = []
    for source_path, task, meta in entries:
        destination = archive_dir / source_path.name
        shutil.copy2(source_path, destination)
        manifest.append(
            {
                "source_path": str(source_path.relative_to(ENV_DIR)),
                "archived_path": str(destination.relative_to(ENV_DIR)),
                "task_id": task["task_id"],
                "requested_split": meta.get("requested_split"),
                "generator_endpoint_id": meta.get("generator_endpoint_id"),
                "generator_model": meta.get("generator_model"),
            }
        )
    (archive_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return archive_dir


def main() -> None:
    args = parse_args()
    files = collect_files(args.paths)
    if not files:
        raise SystemExit("No candidate JSON files found for promotion.")

    entries = validate_candidates(files, allow_warnings=args.allow_warnings)
    if not args.archive_only:
        append_tasks_to_python_file([task for _, task, _ in entries])
    archive_dir = archive_wrappers(entries, split=args.split)

    print(f"Promoted {len(entries)} task(s) into {args.split} pool.")
    if not args.archive_only:
        print(f"Updated {TASKS_PY}")
    print(f"Archived wrapper files under {archive_dir}")


if __name__ == "__main__":
    main()
