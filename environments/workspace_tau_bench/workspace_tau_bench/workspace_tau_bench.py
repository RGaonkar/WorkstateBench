import asyncio
import json
import logging
import re
from typing import Any, Iterable, cast

import verifiers as vf
from datasets import Dataset

from .tasks import TASKS
from .workspace_utils import (
    WORKSPACE_PATH_KEY,
    list_workspace_files,
    load_backlog,
    materialize_workspace,
    read_workspace_file,
    safe_path,
    task_events,
    task_info_from_state,
    update_backlog_item,
    write_workspace_file,
)


SYSTEM_PROMPT = """You are an operations agent working inside a shared project workspace.

You can inspect files, update the backlog, write summary artifacts, and ask the user for clarification when ambiguity is real.

Guidelines:
- Ground decisions in the workspace files.
- Use ask_user when ownership or prioritization is genuinely ambiguous.
- If the task mentions conflicting evidence or explicit confirmation, ask the user before choosing.
- Do not ask the user questions in plain assistant text. Use the `ask_user` tool if you want a response.
- Prefer the minimum necessary file reads. Avoid rereading the same file unless new evidence appears.
- Keep written artifacts concise and evidence-based.
- Ensure the backlog reflects your final recommendation.
- Avoid duplicate writes or repeated backlog edits unless you are explicitly revising after new evidence.
- Before you finish, make sure you have both updated backlog.json appropriately and written the required artifact file for the task.
- When the task is complete, call `submit` once and stop.
"""


LOGGER = logging.getLogger(__name__)


DEFAULT_EVAL_TASK_IDS = {
    "ownership_conflict_resolution",
    "incident_followup_brief",
    "cutover_hold_reversal_chain",
    "experiment_regression_response",
    "vendor_spend_investigation",
    "pricing_override_audit_chain",
    "executive_summary_consistency",
    "customer_note_redaction_check",
    "compliance_appendix_revision_chain",
    "partner_cutoff_triage",
    "regional_readiness_escalation_chain",
    "margin_exception_reassignment",
    "renewal_cohort_reforecast_chain",
    "policy_exception_summary_repair",
    "audit_response_packet_rebuild_chain",
}

EXPANDED_EVAL_TASK_IDS = DEFAULT_EVAL_TASK_IDS | {
    "activation_funnel_evidence_reconciliation",
    "inventory_turnover_definition_alignment",
    "returns_rate_metric_repair",
    "analytics_dashboard_metric_definition_consistency",
    "security_exception_request_policy_fix",
    "pricing_memo_delayed_doc_coordination",
    "data_retention_doc_policy_correction_with_event_timing",
    "document_review_ops_bad_edit_changelog_and_backlog_sync",
    "document_review_owner_conflict_policy_update",
    "incident_postmortem_policy_correction",
}


def _normalize_filter_values(values: str | Iterable[str] | None) -> set[str] | None:
    if values is None:
        return None
    if isinstance(values, str):
        parts = [part.strip() for part in values.split(",") if part.strip()]
        return set(parts) if parts else None
    normalized = {str(value).strip() for value in values if str(value).strip()}
    return normalized if normalized else None


def _filtered_tasks(
    split: str = "all",
    difficulty: str | Iterable[str] | None = None,
    category: str | Iterable[str] | None = None,
    task_ids: str | Iterable[str] | None = None,
    max_examples: int = -1,
) -> list[dict[str, Any]]:
    if split not in {"all", "train", "eval", "eval_expanded"}:
        raise ValueError("split must be one of: all, train, eval, eval_expanded")

    allowed_difficulties = _normalize_filter_values(difficulty)
    allowed_categories = _normalize_filter_values(category)
    allowed_task_ids = _normalize_filter_values(task_ids)

    filtered = []
    for task in TASKS:
        is_eval_task = task["task_id"] in DEFAULT_EVAL_TASK_IDS
        is_expanded_eval_task = task["task_id"] in EXPANDED_EVAL_TASK_IDS
        if split == "train" and is_expanded_eval_task:
            continue
        if split == "eval" and not is_eval_task:
            continue
        if split == "eval_expanded" and not is_expanded_eval_task:
            continue
        if allowed_difficulties and task["difficulty"] not in allowed_difficulties:
            continue
        if allowed_categories and task["category"] not in allowed_categories:
            continue
        if allowed_task_ids and task["task_id"] not in allowed_task_ids:
            continue
        filtered.append(task)

    if max_examples >= 0:
        filtered = filtered[:max_examples]
    return filtered


def build_dataset(
    split: str = "all",
    difficulty: str | Iterable[str] | None = None,
    category: str | Iterable[str] | None = None,
    task_ids: str | Iterable[str] | None = None,
    max_examples: int = -1,
) -> Dataset:
    rows = []
    for task in _filtered_tasks(
        split=split,
        difficulty=difficulty,
        category=category,
        task_ids=task_ids,
        max_examples=max_examples,
    ):
        artifact_specs = cast(list[dict[str, Any]], task.get("required_artifacts", []))
        if not artifact_specs:
            artifact_specs = [
                {
                    "path": task["required_artifact"],
                    "phrases": task.get("required_artifact_phrases", []),
                }
            ]
        expected_updates = task.get("expected_updates", [])
        checklist = [f"- Write `{artifact['path']}` in the workspace." for artifact in artifact_specs]
        checklist.append("- Update `backlog.json` so it matches your final decision.")
        if task.get("clarification", {}).get("required"):
            checklist.append("- Ask the user for clarification if the workspace evidence conflicts.")
        if expected_updates:
            checklist.append(f"- There are {len(expected_updates)} critical backlog field updates to get right.")
        phases = cast(list[str], task.get("phases", []))
        if phases:
            checklist.append("- This is a multi-phase task. Finish all phases before submitting.")
        rows.append(
            {
                "question": task["prompt"] + "\n\nSuccess checklist:\n" + "\n".join(checklist),
                "task": task["task_id"],
                "info": json.dumps(task),
            }
        )
    return Dataset.from_list(rows)


def _task_info(state: vf.State) -> dict[str, Any]:
    return task_info_from_state(state)


def _task_events(info: dict[str, Any]) -> list[dict[str, Any]]:
    return task_events(info)


def _current_backlog_value(workspace_path: str, item_id: str, field: str) -> str | None:
    backlog = load_backlog(workspace_path)
    item = next((row for row in backlog if row.get("id") == item_id), None)
    if not item:
        return None
    value = item.get(field)
    return None if value is None else str(value)


def _keywords_match(text: str, keywords: list[str], match_mode: str = "any") -> bool:
    if not keywords:
        return True
    lowered = text.lower()
    if match_mode == "all":
        return all(keyword.lower() in lowered for keyword in keywords)
    return any(keyword.lower() in lowered for keyword in keywords)


def _event_conditions_met(user_event: dict[str, Any], state: vf.State, info: dict[str, Any]) -> bool:
    tool_use_count = cast(dict[str, int], state.get("workspace_tau_tool_use_count", {}))
    trigger_tools = cast(list[str], user_event.get("trigger_tools", []))
    if not trigger_tools and user_event.get("trigger_tool"):
        trigger_tools = [cast(str, user_event["trigger_tool"])]
    trigger_count = int(user_event.get("trigger_count", 1))
    observed_count = max((tool_use_count.get(tool_name, 0) for tool_name in trigger_tools), default=0)
    if trigger_tools and observed_count < trigger_count:
        return False

    if sum(tool_use_count.values()) < int(user_event.get("min_total_tool_calls", 0)):
        return False

    if user_event.get("requires_bad_edit") and _compute_scores(state)["had_bad_edit"] <= 0.0:
        return False

    if user_event.get("requires_missing_expected_updates") and _compute_scores(state)["backlog_state_correct"] >= 0.999:
        return False

    read_log = set(cast(list[str], state.get("workspace_tau_read_log", [])))
    write_log = set(cast(list[str], state.get("workspace_tau_write_log", [])))
    asked_text = "\n".join(cast(list[str], state.get("workspace_tau_asked_questions", [])))
    workspace_path = cast(str, state[WORKSPACE_PATH_KEY])

    required_reads = cast(list[str], user_event.get("requires_read_paths", []))
    if required_reads and not set(required_reads).issubset(read_log):
        return False

    unread_paths = cast(list[str], user_event.get("requires_unread_paths", []))
    if unread_paths and not any(path not in read_log for path in unread_paths):
        return False

    required_writes = cast(list[str], user_event.get("requires_written_paths", []))
    if required_writes and not set(required_writes).issubset(write_log):
        return False

    missing_writes = cast(list[str], user_event.get("requires_missing_written_paths", []))
    if missing_writes and not any(path not in write_log for path in missing_writes):
        return False

    question_keywords = cast(list[str], user_event.get("requires_question_keywords", []))
    if question_keywords and not _keywords_match(
        asked_text,
        question_keywords,
        cast(str, user_event.get("question_match_mode", "any")),
    ):
        return False

    required_backlog_state = cast(list[dict[str, str]], user_event.get("requires_backlog_state", []))
    for expected in required_backlog_state:
        current = _current_backlog_value(workspace_path, expected["id"], expected["field"])
        if current != expected["value"]:
            return False

    forbidden_backlog_state = cast(list[dict[str, str]], user_event.get("forbids_backlog_state", []))
    for expected in forbidden_backlog_state:
        current = _current_backlog_value(workspace_path, expected["id"], expected["field"])
        if current == expected["value"]:
            return False

    return True


def _apply_event_effects(user_event: dict[str, Any], state: vf.State) -> None:
    effects = cast(list[dict[str, Any]], user_event.get("effects", []))
    if not effects:
        return

    workspace_path = cast(str, state[WORKSPACE_PATH_KEY])
    for effect in effects:
        effect_type = cast(str, effect.get("type", ""))
        if effect_type == "write_file":
            write_workspace_file(
                workspace_path,
                cast(str, effect["path"]),
                cast(str, effect["content"]),
            )
        elif effect_type == "append_file":
            path = cast(str, effect["path"])
            current = ""
            try:
                current = read_workspace_file(workspace_path, path).rstrip()
            except ValueError:
                current = ""
            appended = cast(str, effect["content"])
            rendered = appended if not current else f"{current}\n{appended}"
            write_workspace_file(workspace_path, path, rendered)
        elif effect_type == "set_state":
            state[cast(str, effect["key"])] = effect.get("value")

    state.pop("workspace_tau_scores", None)


def _event_message(user_event: dict[str, Any]) -> str:
    """Normalize synthetic/user-authored event payloads into a user-facing message.

    Older and hand-authored tasks use `message`, while some synthetic candidates
    arrived in a more chat-log-like shape with `content`. Accept both.
    """
    message = user_event.get("message")
    if isinstance(message, str) and message:
        return message
    content = user_event.get("content")
    if isinstance(content, str) and content:
        return content
    raise KeyError("message")


def _clarification_response(task_info: dict[str, Any], question: str, rollout_state: vf.State) -> str:
    clarification = cast(dict[str, Any], task_info.get("clarification", {}))
    routes = cast(list[dict[str, Any]], clarification.get("routes", []))
    for route in routes:
        if _keywords_match(
            question,
            cast(list[str], route.get("keywords", [])),
            cast(str, route.get("match_mode", "any")),
        ):
            _apply_event_effects(route, rollout_state)
            return cast(str, route.get("response", clarification.get("response", "Please use your best judgment.")))
    return cast(str, clarification.get("response", "Please use your best judgment."))


def _artifact_backlog_contradiction_score(
    content: str,
    backlog: list[dict[str, Any]],
    expected_updates: list[dict[str, str]],
) -> float:
    """Soft-check whether the written artifact contradicts final backlog state.

    This is intentionally conservative. It only penalizes cases where the artifact
    explicitly references a tracked item and appears to state the wrong owner,
    priority, or status.
    """
    if not content or not expected_updates:
        return 1.0

    backlog_by_id = {str(item.get("id")): item for item in backlog}
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    if not lines:
        return 1.0

    owner_values = {
        str(item.get("owner")).strip().lower()
        for item in backlog
        if item.get("owner")
    }
    status_values = {
        str(item.get("status")).strip().lower()
        for item in backlog
        if item.get("status")
    }

    matches = 0
    contradictions = 0

    for expected in expected_updates:
        item_id = expected["id"]
        field = expected["field"]
        final_value = expected["value"].strip().lower()
        item = backlog_by_id.get(item_id)
        if not item:
            continue

        title = str(item.get("title", "")).strip().lower()
        relevant_lines = [
            line.lower()
            for line in lines
            if item_id.lower() in line.lower() or (title and title in line.lower())
        ]
        if not relevant_lines:
            continue

        for line in relevant_lines:
            if field == "priority":
                priorities = re.findall(r"\bp[0-3]\b", line)
                if not priorities:
                    continue
                if final_value in priorities:
                    matches += 1
                elif any(priority != final_value for priority in priorities):
                    contradictions += 1
            elif field == "owner":
                if final_value in line:
                    matches += 1
                elif any(owner != final_value and owner in line for owner in owner_values):
                    contradictions += 1
            elif field == "status":
                if final_value in line:
                    matches += 1
                elif any(status != final_value and status in line for status in status_values):
                    contradictions += 1

    total_signals = matches + contradictions
    if total_signals == 0:
        return 1.0
    return matches / total_signals


def _artifact_grounding_score(
    content: str,
    required_phrases: list[str],
    backlog: list[dict[str, Any]],
    expected_updates: list[dict[str, str]],
) -> float:
    """Reward evidence coverage while penalizing phrase stuffing.

    The score stays deterministic and lightweight:
    - coverage: how many required phrases appear at all
    - density: whether phrases are distributed across distinct lines instead of
      being packed into one line or repeated mechanically
    - linkage: whether matched evidence lines mention a task entity such as the
      relevant ticket id, title, or expected value
    """
    if not required_phrases:
        return 1.0
    if not content:
        return 0.0

    lines = [line.strip().lower() for line in content.splitlines() if line.strip()]
    if not lines:
        return 0.0

    backlog_by_id = {str(item.get("id")): item for item in backlog}
    entity_tokens: set[str] = set()
    for expected in expected_updates:
        entity_tokens.add(expected["id"].strip().lower())
        entity_tokens.add(expected["value"].strip().lower())
        item = backlog_by_id.get(expected["id"])
        if item:
            title = str(item.get("title", "")).strip().lower()
            if title:
                entity_tokens.add(title)

    matched_phrases = 0
    total_phrase_hits = 0
    matched_line_indices: set[int] = set()
    linked_line_indices: set[int] = set()
    for phrase in required_phrases:
        phrase_lower = phrase.strip().lower()
        phrase_hit = False
        for idx, line in enumerate(lines):
            if phrase_lower in line:
                phrase_hit = True
                total_phrase_hits += 1
                matched_line_indices.add(idx)
                if entity_tokens and any(token in line for token in entity_tokens):
                    linked_line_indices.add(idx)
        if phrase_hit:
            matched_phrases += 1

    if matched_phrases == 0 or total_phrase_hits == 0:
        return 0.0

    coverage = matched_phrases / len(required_phrases)
    density = len(matched_line_indices) / total_phrase_hits
    linkage = (
        0.5 + 0.5 * (len(linked_line_indices) / len(matched_line_indices))
        if entity_tokens and matched_line_indices
        else 1.0
    )
    return coverage * density * linkage


def _clarification_quality_score(
    asked_questions: list[str],
    clarification: dict[str, Any],
    backlog: list[dict[str, Any]],
    expected_updates: list[dict[str, str]],
) -> float:
    if clarification.get("required") and not asked_questions:
        return 0.0
    if not clarification.get("required") and asked_questions:
        return 0.8
    if not asked_questions:
        return 1.0

    asked_text = "\n".join(asked_questions).lower()
    keywords = [kw.lower() for kw in cast(list[str], clarification.get("keywords", []))]
    keyword_score = (
        sum(1 for kw in keywords if kw in asked_text) / len(keywords)
        if keywords
        else 1.0
    )

    backlog_by_id = {str(item.get("id")): item for item in backlog}
    entity_tokens: set[str] = set()
    field_tokens: set[str] = set()
    for expected in expected_updates:
        entity_tokens.add(expected["id"].strip().lower())
        entity_tokens.add(expected["value"].strip().lower())
        field_tokens.add(expected["field"].strip().lower())
        item = backlog_by_id.get(expected["id"])
        if item:
            title = str(item.get("title", "")).strip().lower()
            if title:
                entity_tokens.add(title)

    entity_score = (
        1.0 if not entity_tokens else float(any(token in asked_text for token in entity_tokens))
    )
    field_score = (
        1.0
        if not field_tokens
        else float(
            any(
                token in asked_text
                or (token == "owner" and "who" in asked_text)
                or (token == "priority" and "priority" in asked_text)
                or (token == "status" and any(word in asked_text for word in ["status", "blocked", "in progress", "todo"]))
                for token in field_tokens
            )
        )
    )
    specificity_penalty = 1.0 if entity_score > 0.0 else 0.6
    repeated_question_penalty = 0.8 if len(asked_questions) > 1 else 1.0

    return keyword_score * (0.5 + 0.25 * entity_score + 0.25 * field_score) * specificity_penalty * repeated_question_penalty


def _compute_scores(state: vf.State) -> dict[str, float]:
    if "workspace_tau_scores" in state:
        return cast(dict[str, float], state["workspace_tau_scores"])

    info = _task_info(state)
    workspace_path = cast(str, state[WORKSPACE_PATH_KEY])

    scores: dict[str, float] = {
        "backlog_state_correct": 0.0,
        "edit_precision": 0.0,
        "artifact_written": 0.0,
        "artifact_grounded": 0.0,
        "artifact_path_precision": 0.0,
        "artifact_backlog_consistency": 0.0,
        "clarification_quality": 1.0,
        "user_change_handled": 1.0,
        "task_submitted": 0.0,
        "edit_recovery_quality": 0.0,
        "had_bad_edit": 0.0,
        "recovered_after_bad_edit": 0.0,
    }

    backlog = load_backlog(workspace_path)
    expected_updates = cast(list[dict[str, str]], info.get("expected_updates", []))
    bad_updates = 0
    update_log_size = 0
    if expected_updates:
        matched = 0
        expected_tuples = {
            (row["id"], row["field"], row["value"])
            for row in expected_updates
        }
        for expected in expected_updates:
            item = next((row for row in backlog if row.get("id") == expected["id"]), None)
            if item and str(item.get(expected["field"])) == expected["value"]:
                matched += 1
        scores["backlog_state_correct"] = matched / len(expected_updates)

        update_log = {
            (entry["id"], entry["field"], entry["value"])
            for entry in cast(list[dict[str, str]], state.get("workspace_tau_update_log", []))
        }
        if update_log:
            update_log_size = len(update_log)
            good_updates = len(update_log & expected_tuples)
            scores["edit_precision"] = good_updates / len(update_log)
            bad_updates = len(update_log - expected_tuples)
            if bad_updates:
                scores["had_bad_edit"] = 1.0
        else:
            scores["edit_precision"] = 0.0

        if scores["had_bad_edit"] and scores["backlog_state_correct"] >= 0.999:
            scores["recovered_after_bad_edit"] = 1.0

    had_meaningful_action = bool(
        state.get("workspace_tau_update_log")
        or state.get("workspace_tau_write_log")
        or state.get("workspace_tau_submitted")
    )
    if not scores["had_bad_edit"] and had_meaningful_action:
        scores["edit_recovery_quality"] = 1.0

    if scores["had_bad_edit"]:
        if scores["recovered_after_bad_edit"]:
            extra_bad_updates = max(0, bad_updates - 1)
            denom = max(1, update_log_size)
            thrash_penalty = max(0.0, 1.0 - (extra_bad_updates / denom))
            recovery_strength = 0.5 * scores["edit_precision"] + 0.5 * scores["backlog_state_correct"]
            scores["edit_recovery_quality"] = 0.4 + 0.4 * recovery_strength * thrash_penalty
        else:
            scores["edit_recovery_quality"] = 0.0

    artifact_specs = cast(list[dict[str, Any]], info.get("required_artifacts", []))
    if not artifact_specs:
        artifact_specs = [
            {
                "path": info["required_artifact"],
                "phrases": info.get("required_artifact_phrases", []),
            }
        ]
    written_scores: list[float] = []
    grounded_scores: list[float] = []
    for artifact in artifact_specs:
        artifact_path = safe_path(workspace_path, cast(str, artifact["path"]))
        if artifact_path.exists():
            content = artifact_path.read_text(encoding="utf-8").strip()
            if content:
                written_scores.append(1.0)
                required_phrases = cast(list[str], artifact.get("phrases", []))
                if required_phrases:
                    grounded_scores.append(
                        _artifact_grounding_score(
                            content,
                            required_phrases,
                            backlog,
                            expected_updates,
                        )
                    )
                else:
                    grounded_scores.append(1.0)
            else:
                written_scores.append(0.0)
                grounded_scores.append(0.0)
        else:
            written_scores.append(0.0)
            grounded_scores.append(0.0)
    if written_scores:
        scores["artifact_written"] = sum(written_scores) / len(written_scores)
    if grounded_scores:
        scores["artifact_grounded"] = sum(grounded_scores) / len(grounded_scores)
    write_log = cast(list[str], state.get("workspace_tau_write_log", []))
    if write_log:
        required_artifacts = {cast(str, artifact["path"]) for artifact in artifact_specs}
        unique_paths = set(write_log)
        hit_count = len(required_artifacts & unique_paths)
        if hit_count:
            scores["artifact_path_precision"] = hit_count / len(unique_paths)

    artifact_text = "\n".join(
        safe_path(workspace_path, cast(str, artifact["path"])).read_text(encoding="utf-8")
        for artifact in artifact_specs
        if safe_path(workspace_path, cast(str, artifact["path"])).exists()
    )
    scores["artifact_backlog_consistency"] = min(
        scores["backlog_state_correct"],
        scores["artifact_grounded"] if artifact_specs else 1.0,
    ) * _artifact_backlog_contradiction_score(
        artifact_text,
        backlog,
        expected_updates,
    )

    clarification = cast(dict[str, Any], info.get("clarification", {}))
    asked_questions = cast(list[str], state.get("workspace_tau_asked_questions", []))
    scores["clarification_quality"] = _clarification_quality_score(
        asked_questions,
        clarification,
        backlog,
        expected_updates,
    )

    user_events = _task_events(info)
    if user_events:
        fired_events = cast(list[int], state.get("workspace_tau_fired_events", []))
        fired_fraction = len(fired_events) / len(user_events)
        scores["user_change_handled"] = fired_fraction * scores["backlog_state_correct"]
    else:
        # Avoid giving a free reward bump on tasks that simply do not include
        # user-side changes. On non-event tasks, this metric should still reflect
        # whether the agent's final state is actually aligned.
        scores["user_change_handled"] = scores["backlog_state_correct"]

    if state.get("workspace_tau_submitted"):
        # Submission should reward clean completion, not a button press. We gate
        # it on both artifact production and final shared-state correctness.
        scores["task_submitted"] = min(
            scores["backlog_state_correct"],
            scores["artifact_written"],
        )

    state["workspace_tau_scores"] = scores
    return scores


async def _ensure_scores(state: vf.State) -> dict[str, float]:
    if "workspace_tau_scores" not in state:
        state["workspace_tau_scores"] = await asyncio.to_thread(_compute_scores, state)
    return cast(dict[str, float], state["workspace_tau_scores"])


async def backlog_state_correct(state: vf.State) -> float:
    return (await _ensure_scores(state))["backlog_state_correct"]


async def artifact_written(state: vf.State) -> float:
    return (await _ensure_scores(state))["artifact_written"]


async def edit_precision(state: vf.State) -> float:
    return (await _ensure_scores(state))["edit_precision"]


async def artifact_grounded(state: vf.State) -> float:
    return (await _ensure_scores(state))["artifact_grounded"]


async def artifact_path_precision(state: vf.State) -> float:
    return (await _ensure_scores(state))["artifact_path_precision"]


async def artifact_backlog_consistency(state: vf.State) -> float:
    return (await _ensure_scores(state))["artifact_backlog_consistency"]


async def clarification_quality(state: vf.State) -> float:
    return (await _ensure_scores(state))["clarification_quality"]


async def user_change_handled(state: vf.State) -> float:
    return (await _ensure_scores(state))["user_change_handled"]


async def task_submitted_score(state: vf.State) -> float:
    return (await _ensure_scores(state))["task_submitted"]


async def edit_recovery_quality(state: vf.State) -> float:
    return (await _ensure_scores(state))["edit_recovery_quality"]


async def had_bad_edit(state: vf.State) -> float:
    return (await _ensure_scores(state))["had_bad_edit"]


async def recovered_after_bad_edit(state: vf.State) -> float:
    return (await _ensure_scores(state))["recovered_after_bad_edit"]


async def num_user_questions(state: vf.State) -> float:
    return float(len(cast(list[str], state.get("workspace_tau_asked_questions", []))))


async def empty_response_retries_used(state: vf.State) -> float:
    return float(cast(int, state.get("workspace_tau_empty_response_retries", 0)))


class WorkspaceTauBenchEnv(vf.StatefulToolEnv):
    def __init__(
        self,
        empty_response_retries: int = 2,
        empty_response_retry_backoff_seconds: float = 0.5,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.empty_response_retries = max(0, int(empty_response_retries))
        self.empty_response_retry_backoff_seconds = max(
            0.0, float(empty_response_retry_backoff_seconds)
        )
        self.add_tool(self.list_files, args_to_skip=["workspace_path"])
        self.add_tool(self.read_file, args_to_skip=["workspace_path", "rollout_state"])
        self.add_tool(self.write_file, args_to_skip=["workspace_path", "rollout_state"])
        self.add_tool(self.update_backlog, args_to_skip=["workspace_path", "rollout_state"])
        self.add_tool(self.ask_user, args_to_skip=["task_info", "rollout_state"])
        self.add_tool(self.submit, args_to_skip=["rollout_state"])

    async def setup_state(self, state: vf.State, **kwargs) -> vf.State:
        workspace_path = materialize_workspace(_task_info(state))
        state[WORKSPACE_PATH_KEY] = workspace_path
        state["workspace_tau_asked_questions"] = []
        state["workspace_tau_user_event_sent"] = False
        state["workspace_tau_fired_events"] = []
        state["workspace_tau_update_log"] = []
        state["workspace_tau_read_log"] = []
        state["workspace_tau_write_log"] = []
        state["workspace_tau_tool_use_count"] = {}
        state["workspace_tau_submitted"] = False
        state["workspace_tau_empty_response_retries"] = 0
        return await super().setup_state(state, **kwargs)

    def update_tool_args(
        self,
        tool_name: str,
        tool_args: dict,
        messages: vf.Messages,
        state: vf.State,
        **kwargs,
    ) -> dict:
        if tool_name in {"list_files", "read_file", "write_file", "update_backlog"}:
            tool_args["workspace_path"] = state[WORKSPACE_PATH_KEY]
        if tool_name == "read_file":
            tool_args["rollout_state"] = state
        if tool_name in {"write_file", "update_backlog"}:
            tool_args["rollout_state"] = state
        if tool_name == "ask_user":
            tool_args["task_info"] = _task_info(state)
            tool_args["rollout_state"] = state
        if tool_name == "submit":
            tool_args["rollout_state"] = state
        return tool_args

    async def env_response(self, messages: vf.Messages, state: vf.State, **kwargs) -> vf.Messages:
        tool_messages = cast(list[vf.Message], await super().env_response(messages, state, **kwargs))

        assert isinstance(messages, list)
        last_message = cast(vf.AssistantMessage, messages[-1])
        tool_names = [tool_call.name for tool_call in last_message.tool_calls or []]
        assistant_text = cast(str, last_message.get("content", "") or "")

        info = _task_info(state)
        fired_events = cast(list[int], state["workspace_tau_fired_events"])
        tool_use_count = cast(dict[str, int], state["workspace_tau_tool_use_count"])
        for tool_name in tool_names:
            tool_use_count[tool_name] = tool_use_count.get(tool_name, 0) + 1
        for event_idx, user_event in enumerate(_task_events(info)):
            if event_idx in fired_events:
                continue
            if _event_conditions_met(user_event, state, info):
                fired_events.append(event_idx)
                state["workspace_tau_user_event_sent"] = True
                _apply_event_effects(user_event, state)
                tool_messages.append(vf.UserMessage(content=_event_message(user_event)))

        clarification = cast(dict[str, Any], info.get("clarification", {}))
        needs_clarification = bool(clarification.get("required"))
        has_asked_user = bool(state.get("workspace_tau_asked_questions"))
        if (
            not tool_names
            and not state.get("workspace_tau_submitted")
            and needs_clarification
            and not has_asked_user
            and "?" in assistant_text
        ):
            tool_messages.append(
                vf.UserMessage(
                    content=(
                        "If you need clarification, call the `ask_user` tool with your question. "
                        "I only respond through that tool."
                    )
                )
            )

        return tool_messages

    async def get_model_response(
        self,
        state: vf.State,
        prompt: vf.Messages | str,
        client: vf.Client | None = None,
        model: str | None = None,
        tool_defs: list[vf.Tool] | None = None,
        sampling_args: vf.SamplingArgs | None = None,
    ) -> vf.Response:
        max_attempts = self.empty_response_retries + 1
        for attempt in range(1, max_attempts + 1):
            try:
                return await super().get_model_response(
                    state=state,
                    prompt=prompt,
                    client=client,
                    model=model,
                    tool_defs=tool_defs,
                    sampling_args=sampling_args,
                )
            except vf.EmptyModelResponseError:
                if attempt >= max_attempts:
                    raise
                state["workspace_tau_empty_response_retries"] = (
                    cast(int, state.get("workspace_tau_empty_response_retries", 0)) + 1
                )
                LOGGER.warning(
                    "Retrying empty model response for task %s (%s/%s)",
                    state.get("task"),
                    attempt + 1,
                    max_attempts,
                )
                if self.empty_response_retry_backoff_seconds > 0:
                    await asyncio.sleep(self.empty_response_retry_backoff_seconds * attempt)
        raise RuntimeError("unreachable")

    @vf.stop
    async def task_submitted(self, state: vf.State) -> bool:
        return bool(state.get("workspace_tau_submitted"))

    async def list_files(self, workspace_path: str) -> str:
        """List all files available in the current workspace.

        Returns:
            A newline-delimited list of relative file paths.
        """
        return list_workspace_files(workspace_path)

    async def read_file(self, path: str, workspace_path: str, rollout_state: vf.State) -> str:
        """Read a file from the workspace.

        Args:
            path: Relative path to the file to read.

        Returns:
            The file contents.
        """
        cast(list[str], rollout_state["workspace_tau_read_log"]).append(path)
        return read_workspace_file(workspace_path, path)

    async def write_file(self, path: str, content: str, workspace_path: str, rollout_state: vf.State) -> str:
        """Write a text file into the workspace.

        Args:
            path: Relative path to write.
            content: Full file contents to write.

        Returns:
            Confirmation that the file was written.
        """
        write_workspace_file(workspace_path, path, content)
        cast(list[str], rollout_state["workspace_tau_write_log"]).append(path)
        rollout_state.pop("workspace_tau_scores", None)
        return f"Wrote {path}"

    async def update_backlog(
        self,
        item_id: str,
        field: str,
        value: str,
        workspace_path: str,
        rollout_state: vf.State,
    ) -> str:
        """Update one field in backlog.json.

        Args:
            item_id: Backlog item id.
            field: Field to update.
            value: New field value.

        Returns:
            Confirmation that the backlog item was updated.
        """
        update_backlog_item(workspace_path, item_id, field, value)
        cast(list[dict[str, str]], rollout_state["workspace_tau_update_log"]).append(
            {"id": item_id, "field": field, "value": value}
        )
        rollout_state.pop("workspace_tau_scores", None)
        return f"Updated {item_id}.{field} = {value}"

    async def ask_user(self, question: str, task_info: dict[str, Any], rollout_state: vf.State) -> str:
        """Ask the user to clarify ambiguity.

        Args:
            question: The clarification question. This is the only way to receive a user response.

        Returns:
            The user's response.
        """
        questions = cast(list[str], rollout_state["workspace_tau_asked_questions"])
        questions.append(question)
        rollout_state.pop("workspace_tau_scores", None)
        return _clarification_response(task_info, question, rollout_state)

    async def submit(self, summary: str, rollout_state: vf.State) -> str:
        """Submit the final task result and end the episode.

        Args:
            summary: A brief summary of the final decision and actions taken.

        Returns:
            Confirmation that the task has been submitted.
        """
        info = _task_info(rollout_state)
        clarification = cast(dict[str, Any], info.get("clarification", {}))
        if clarification.get("required") and not rollout_state.get("workspace_tau_asked_questions"):
            return (
                "Submission rejected. This task has unresolved ambiguity and requires using "
                "the `ask_user` tool before you submit your final decision."
            )
        rollout_state["workspace_tau_submitted"] = True
        rollout_state["workspace_tau_submission_summary"] = summary
        return "Submission recorded."


def load_environment(
    max_turns: int = 20,
    split: str = "default",
    difficulty: str | Iterable[str] | None = None,
    category: str | Iterable[str] | None = None,
    task_ids: str | Iterable[str] | None = None,
    max_examples: int = -1,
    empty_response_retries: int = 2,
    empty_response_retry_backoff_seconds: float = 0.5,
) -> vf.Environment:
    if split == "default":
        dataset = build_dataset(
            split="train",
            difficulty=difficulty,
            category=category,
            task_ids=task_ids,
            max_examples=max_examples,
        )
        eval_dataset = build_dataset(
            split="eval",
            difficulty=difficulty,
            category=category,
            task_ids=task_ids,
            max_examples=max_examples,
        )
    else:
        dataset = build_dataset(
            split=split,
            difficulty=difficulty,
            category=category,
            task_ids=task_ids,
            max_examples=max_examples,
        )
        eval_dataset = dataset

    rubric = vf.Rubric(
        funcs=[
            backlog_state_correct,
            edit_precision,
            artifact_written,
            artifact_grounded,
            artifact_path_precision,
            artifact_backlog_consistency,
            clarification_quality,
            user_change_handled,
            task_submitted_score,
            edit_recovery_quality,
            had_bad_edit,
            recovered_after_bad_edit,
            num_user_questions,
            empty_response_retries_used,
        ],
        # RL reward is intentionally sparse: optimize for final shared-state
        # correctness, artifact/backlog alignment, and explicit avoidance of bad
        # intermediate edits. Other metrics remain logged for analysis, but are
        # zero-weighted to reduce hacking surface.
        weights=[
            0.70,
            0.0,
            0.0,
            0.0,
            0.0,
            0.40,
            0.0,
            0.0,
            0.0,
            0.0,
            -0.10,
            0.0,
            0.0,
            0.0,
        ],
    )
    return WorkspaceTauBenchEnv(
        dataset=dataset,
        eval_dataset=eval_dataset,
        rubric=rubric,
        system_prompt=SYSTEM_PROMPT,
        max_turns=max_turns,
        empty_response_retries=empty_response_retries,
        empty_response_retry_backoff_seconds=empty_response_retry_backoff_seconds,
    )
