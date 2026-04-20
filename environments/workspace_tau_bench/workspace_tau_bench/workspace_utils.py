import json
import tempfile
from pathlib import Path
from typing import Any, cast

import verifiers as vf


WORKSPACE_PATH_KEY = "workspace_tau_workspace_path"


def task_info_from_state(state: vf.State) -> dict[str, Any]:
    raw_info = state["info"]
    if isinstance(raw_info, str):
        return cast(dict[str, Any], json.loads(raw_info))
    return cast(dict[str, Any], raw_info)


def task_events(info: dict[str, Any]) -> list[dict[str, Any]]:
    if "user_events" in info:
        return cast(list[dict[str, Any]], info.get("user_events", []))
    single_event = cast(dict[str, Any] | None, info.get("user_event"))
    return [single_event] if single_event else []


def safe_path(workspace_path: str, relative_path: str) -> Path:
    root = Path(workspace_path).resolve()
    candidate = (root / relative_path).resolve()
    if root not in candidate.parents and candidate != root:
        raise ValueError(f"Path escapes workspace: {relative_path}")
    return candidate


def materialize_workspace(task_info: dict[str, Any], prefix: str = "workspace_tau_bench_") -> str:
    workspace_path = tempfile.mkdtemp(prefix=prefix)
    for relative_path, content in cast(dict[str, Any], task_info["workspace_files"]).items():
        target = safe_path(workspace_path, relative_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        if content is None:
            rendered = ""
        elif isinstance(content, str):
            rendered = content
        else:
            rendered = json.dumps(content, indent=2)
        target.write_text(rendered, encoding="utf-8")
    return workspace_path


def list_workspace_files(workspace_path: str) -> str:
    root = Path(workspace_path)
    paths = sorted(
        str(path.relative_to(root))
        for path in root.rglob("*")
        if path.is_file()
    )
    return "\n".join(paths) if paths else "(no files found)"


def read_workspace_file(workspace_path: str, path: str) -> str:
    target = safe_path(workspace_path, path)
    if not target.exists() or not target.is_file():
        raise ValueError(f"File not found: {path}")
    return target.read_text(encoding="utf-8")


def write_workspace_file(workspace_path: str, path: str, content: str) -> None:
    target = safe_path(workspace_path, path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def load_backlog(workspace_path: str) -> list[dict[str, Any]]:
    backlog_path = safe_path(workspace_path, "backlog.json")
    return cast(list[dict[str, Any]], json.loads(backlog_path.read_text(encoding="utf-8")))


def save_backlog(workspace_path: str, backlog: list[dict[str, Any]]) -> None:
    backlog_path = safe_path(workspace_path, "backlog.json")
    backlog_path.write_text(json.dumps(backlog, indent=2) + "\n", encoding="utf-8")


def update_backlog_item(
    workspace_path: str,
    item_id: str,
    field: str,
    value: str,
) -> None:
    backlog = load_backlog(workspace_path)
    for row in backlog:
        if row.get("id") == item_id:
            row[field] = value
            save_backlog(workspace_path, backlog)
            return
    raise ValueError(f"Backlog item not found: {item_id}")
