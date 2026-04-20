#!/usr/bin/env python3
"""Generate synthetic workspace-tau-bench task candidates via Prime endpoints.

This script uses endpoint aliases from the lab-level `configs/endpoints.toml`
and writes candidate task wrappers into `generated_tasks/staging/`.

The generated files are not automatically added to the environment. Run the
validator and review them manually before promotion.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import random
import re
import sys
import textwrap
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import tomllib


SCRIPT_DIR = Path(__file__).resolve().parent
ENV_DIR = SCRIPT_DIR.parent
REPO_ROOT = ENV_DIR.parents[1]
TASKS_PY = ENV_DIR / "workspace_tau_bench" / "tasks.py"
DEFAULT_OUTPUT_DIR = ENV_DIR / "generated_tasks" / "staging"
ENDPOINTS_TOML = REPO_ROOT / "configs" / "endpoints.toml"


SUPPORTED_EVENT_TOOLS = {
    "list_files",
    "read_file",
    "write_file",
    "update_backlog",
    "ask_user",
    "submit",
}


@dataclass
class EndpointConfig:
    endpoint_id: str
    model: str
    url: str
    key_env_var: str
    endpoint_type: str


def load_module(path: Path, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def load_tasks() -> list[dict[str, Any]]:
    module = load_module(TASKS_PY, "workspace_tau_bench_tasks")
    return list(module.TASKS)


def load_endpoints() -> dict[str, EndpointConfig]:
    raw = tomllib.loads(ENDPOINTS_TOML.read_text())
    endpoints: dict[str, EndpointConfig] = {}
    for row in raw.get("endpoint", []):
        endpoint = EndpointConfig(
            endpoint_id=row["endpoint_id"],
            model=row["model"],
            url=row["url"],
            key_env_var=row["key"],
            endpoint_type=row["type"],
        )
        endpoints[endpoint.endpoint_id] = endpoint
    return endpoints


def choose_seed_tasks(
    tasks: list[dict[str, Any]],
    seed_task_ids: list[str] | None,
    category: str | None,
    count: int,
) -> list[dict[str, Any]]:
    filtered = tasks
    if seed_task_ids:
        wanted = set(seed_task_ids)
        filtered = [task for task in tasks if task["task_id"] in wanted]
    elif category:
        filtered = [task for task in tasks if task["category"] == category]

    if not filtered:
        raise SystemExit("No tasks matched the requested seed selection.")

    if len(filtered) <= count:
        return filtered
    return random.sample(filtered, count)


def compact_seed(task: dict[str, Any]) -> dict[str, Any]:
    return {
        "task_id": task["task_id"],
        "category": task["category"],
        "difficulty": task["difficulty"],
        "prompt": task["prompt"],
        "workspace_files": task["workspace_files"],
        "expected_updates": task["expected_updates"],
        "required_artifact": task.get("required_artifact"),
        "required_artifact_phrases": task.get("required_artifact_phrases"),
        "required_artifacts": task.get("required_artifacts"),
        "clarification": task.get("clarification"),
        "user_events": task.get("user_events", []),
        "phases": task.get("phases", []),
    }


def build_generation_prompt(
    *,
    seeds: list[dict[str, Any]],
    num_candidates: int,
    requested_split: str,
    difficulty: str | None,
    focus: str,
) -> list[dict[str, str]]:
    system = textwrap.dedent(
        """\
        You generate synthetic benchmark tasks for workspace-tau-bench.

        Output requirements:
        - Return valid JSON only.
        - Top-level shape must be: {"tasks": [ ... ]}.
        - Each item in "tasks" must be a single task dict matching the provided schema.
        - Do not include markdown, comments, or code fences.
        - Every task must be self-contained and deterministic.
        - Avoid near-duplicates of the seed tasks.
        - Keep all paths relative.
        - Use only the supported tools implicitly assumed by the environment:
          list_files, read_file, write_file, update_backlog, ask_user, submit.
        """
    )

    schema = textwrap.dedent(
        """\
        Required task fields:
        - task_id: unique snake_case string
        - category: one of ["project_ops", "analyst_ops", "document_review_ops"]
        - difficulty: one of ["medium", "hard", "frontier"]
        - prompt: user-facing task prompt
        - workspace_files: object mapping relative file paths to full file contents
        - expected_updates: list of {id, field, value}
        - clarification: {required: bool, keywords: list[str], response: str}

        Artifact fields:
        - Either use:
          required_artifact: string
          required_artifact_phrases: list[str]
        - Or use:
          required_artifacts: list[{path: string, phrases: list[str]}]

        Optional fields:
        - user_events: list of event dicts
        - phases: list[str]

        Hard constraints:
        - workspace_files must include backlog.json and requirements.md
        - backlog.json must contain every id referenced by expected_updates
        - required artifact phrases must not be trivially copy-pastable from the prompt alone
        - requested split for this batch is %s
        - desired difficulty emphasis is %s
        - target failure mode focus is: %s
        """
        % (requested_split, difficulty or "mixed", focus)
    )

    user = {
        "role": "user",
        "content": json.dumps(
            {
                "instruction": (
                    f"Generate {num_candidates} new task variants. Preserve the overall "
                    "task family style, but vary evidence layout, ticket IDs, owners, "
                    "file names, and event timing enough that the results are not clones."
                ),
                "seed_tasks": [compact_seed(task) for task in seeds],
            },
            indent=2,
        ),
    }
    return [
        {"role": "system", "content": system + "\n\n" + schema},
        user,
    ]


def normalize_url(base_url: str) -> str:
    if base_url.endswith("/chat/completions"):
        return base_url
    return base_url.rstrip("/") + "/chat/completions"


def call_openai_chat_completions(
    endpoint: EndpointConfig,
    messages: list[dict[str, str]],
    max_tokens: int,
    temperature: float,
) -> str:
    api_key = os.environ.get(endpoint.key_env_var)
    if not api_key:
        raise SystemExit(
            f"Missing API key env var {endpoint.key_env_var!r} for endpoint {endpoint.endpoint_id!r}."
        )

    base_payload = {
        "model": endpoint.model,
        "messages": messages,
        "temperature": temperature,
    }
    token_fields = [
        ("max_completion_tokens", max_tokens),
        ("max_tokens", max_tokens),
    ]
    body: dict[str, Any] | None = None
    last_http_error: tuple[int, str] | None = None

    for token_field, token_value in token_fields:
        payload = dict(base_payload)
        payload[token_field] = token_value
        req = urllib.request.Request(
            normalize_url(endpoint.url),
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req) as response:
                body = json.loads(response.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            raw_body = exc.read().decode("utf-8", errors="replace")
            last_http_error = (exc.code, raw_body)
            lowered = raw_body.lower()
            unsupported_token_field = (
                exc.code == 400
                and "unsupported" in lowered
                and token_field in lowered
            )
            if unsupported_token_field:
                continue
            raise SystemExit(f"Endpoint request failed ({exc.code}): {raw_body}") from exc
        except urllib.error.URLError as exc:
            raise SystemExit(f"Endpoint request failed: {exc}") from exc

    if body is None:
        if last_http_error is not None:
            code, raw_body = last_http_error
            raise SystemExit(f"Endpoint request failed ({code}): {raw_body}")
        raise SystemExit("Endpoint request failed before receiving a response.")

    choices = body.get("choices") or []
    if not choices:
        raise SystemExit(f"No choices returned by endpoint {endpoint.endpoint_id!r}: {body}")
    message = choices[0].get("message") or {}
    content = message.get("content")
    if not isinstance(content, str) or not content.strip():
        raise SystemExit(f"Model returned no textual JSON content: {body}")
    return content


def parse_generated_tasks(raw_text: str) -> list[dict[str, Any]]:
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z0-9_-]*\n", "", text)
        text = re.sub(r"\n```$", "", text)
    payload = json.loads(text)
    tasks = payload.get("tasks")
    if not isinstance(tasks, list):
        raise SystemExit("Generated payload did not contain a top-level 'tasks' list.")
    return tasks


def write_candidates(
    tasks: list[dict[str, Any]],
    *,
    endpoint: EndpointConfig,
    output_dir: Path,
    requested_split: str,
    seed_task_ids: list[str],
    focus: str,
) -> list[Path]:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = output_dir / f"{timestamp}_{endpoint.endpoint_id}"
    run_dir.mkdir(parents=True, exist_ok=True)

    paths: list[Path] = []
    for index, task in enumerate(tasks, start=1):
        wrapper = {
            "meta": {
                "generated_at": timestamp,
                "generator_endpoint_id": endpoint.endpoint_id,
                "generator_model": endpoint.model,
                "requested_split": requested_split,
                "seed_task_ids": seed_task_ids,
                "focus": focus,
                "candidate_index": index,
            },
            "task": task,
        }
        task_id = task.get("task_id") or f"candidate_{index}"
        path = run_dir / f"{task_id}.json"
        path.write_text(json.dumps(wrapper, indent=2) + "\n", encoding="utf-8")
        paths.append(path)
    return paths


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--endpoint-id", required=True, help="Endpoint alias from configs/endpoints.toml.")
    parser.add_argument(
        "--seed-task-id",
        action="append",
        dest="seed_task_ids",
        help="Task id to use as a seed. Repeatable.",
    )
    parser.add_argument("--category", help="Sample seeds from a category if no explicit task ids are given.")
    parser.add_argument(
        "--seed-count",
        type=int,
        default=2,
        help="How many seed tasks to include when sampling by category.",
    )
    parser.add_argument("--num-candidates", type=int, default=5, help="Number of candidate tasks to request.")
    parser.add_argument(
        "--requested-split",
        choices=["train", "eval"],
        default="train",
        help="Intended destination split for the generated candidates.",
    )
    parser.add_argument("--difficulty", choices=["medium", "hard", "frontier"], help="Difficulty emphasis.")
    parser.add_argument(
        "--focus",
        default="bad-edit recovery and delayed consequence coordination",
        help="Short description of the failure mode or family to target.",
    )
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--max-tokens", type=int, default=6000)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the prompt payload and exit without calling a model.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    endpoints = load_endpoints()
    endpoint = endpoints.get(args.endpoint_id)
    if endpoint is None:
        raise SystemExit(f"Unknown endpoint_id {args.endpoint_id!r}.")
    if endpoint.endpoint_type != "openai_chat_completions":
        raise SystemExit(
            f"Endpoint type {endpoint.endpoint_type!r} is not yet supported by this generator."
        )

    tasks = load_tasks()
    seeds = choose_seed_tasks(tasks, args.seed_task_ids, args.category, args.seed_count)
    messages = build_generation_prompt(
        seeds=seeds,
        num_candidates=args.num_candidates,
        requested_split=args.requested_split,
        difficulty=args.difficulty,
        focus=args.focus,
    )

    if args.dry_run:
        print(json.dumps({"model": endpoint.model, "messages": messages}, indent=2))
        return

    raw_text = call_openai_chat_completions(
        endpoint=endpoint,
        messages=messages,
        max_tokens=args.max_tokens,
        temperature=args.temperature,
    )
    generated_tasks = parse_generated_tasks(raw_text)
    paths = write_candidates(
        generated_tasks,
        endpoint=endpoint,
        output_dir=args.output_dir,
        requested_split=args.requested_split,
        seed_task_ids=[task["task_id"] for task in seeds],
        focus=args.focus,
    )
    print(f"Wrote {len(paths)} candidate task file(s) to {paths[0].parent if paths else args.output_dir}")
    for path in paths:
        print(path)


if __name__ == "__main__":
    main()
