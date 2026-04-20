import copy
import shutil
import sys
import unittest
from pathlib import Path

import verifiers as vf


ENV_ROOT = (
    Path(__file__).resolve().parents[1]
    / "environments"
    / "workspace_tau_bench"
)
sys.path.insert(0, str(ENV_ROOT))

from workspace_tau_bench.tasks import TASKS  # noqa: E402
from workspace_tau_bench.workspace_tau_bench import (  # noqa: E402
    DEFAULT_EVAL_TASK_IDS,
    _compute_scores,
    WorkspaceTauBenchEnv,
    build_dataset,
    load_environment,
)
from workspace_tau_bench.workspace_utils import (  # noqa: E402
    WORKSPACE_PATH_KEY,
    load_backlog,
    materialize_workspace,
    save_backlog,
    write_workspace_file,
)


def _task_by_id(task_id: str) -> dict:
    return copy.deepcopy(next(task for task in TASKS if task["task_id"] == task_id))


class WorkspaceTauBenchScoringRegressionTests(unittest.TestCase):
    def make_state(self, task_id: str) -> tuple[dict, str, dict]:
        task = _task_by_id(task_id)
        workspace_path = materialize_workspace(task, prefix="workspace_tau_test_")
        self.addCleanup(shutil.rmtree, workspace_path, ignore_errors=True)
        state = {
            "info": task,
            WORKSPACE_PATH_KEY: workspace_path,
            "workspace_tau_asked_questions": [],
            "workspace_tau_user_event_sent": False,
            "workspace_tau_fired_events": [],
            "workspace_tau_update_log": [],
            "workspace_tau_read_log": [],
            "workspace_tau_write_log": [],
            "workspace_tau_tool_use_count": {},
            "workspace_tau_submitted": False,
        }
        return task, workspace_path, state

    def write_default_artifact(self, task: dict, workspace_path: str, state: dict, extra: str = "") -> None:
        artifact_path = task.get("required_artifact") or task["required_artifacts"][0]["path"]
        phrases = task.get("required_artifact_phrases")
        if phrases is None and task.get("required_artifacts"):
            phrases = task["required_artifacts"][0].get("phrases", [])
        content = "\n".join(list(phrases or []) + ([extra] if extra else [])) or "artifact body"
        write_workspace_file(workspace_path, artifact_path, content)
        state["workspace_tau_write_log"].append(artifact_path)

    def apply_expected_updates(self, task: dict, workspace_path: str, state: dict, count: int | None = None) -> None:
        backlog = load_backlog(workspace_path)
        updates = task.get("expected_updates", [])
        if count is not None:
            updates = updates[:count]
        for update in updates:
            for row in backlog:
                if row.get("id") == update["id"]:
                    row[update["field"]] = update["value"]
                    break
            state["workspace_tau_update_log"].append(
                {"id": update["id"], "field": update["field"], "value": update["value"]}
            )
        save_backlog(workspace_path, backlog)

    def test_submit_and_change_handling_are_gated_by_state_correctness(self) -> None:
        task, workspace_path, state = self.make_state("launch_blocker_alignment")
        self.apply_expected_updates(task, workspace_path, state, count=1)
        self.write_default_artifact(task, workspace_path, state)
        state["workspace_tau_asked_questions"] = ["Can you confirm the launch-blocker priority?"]
        state["workspace_tau_submitted"] = True

        scores = _compute_scores(state)
        self.assertAlmostEqual(scores["backlog_state_correct"], 1 / 3, places=3)
        self.assertAlmostEqual(scores["user_change_handled"], 1 / 3, places=3)
        self.assertAlmostEqual(scores["task_submitted"], 1 / 3, places=3)

    def test_artifact_backlog_consistency_penalizes_explicit_contradictions(self) -> None:
        task, workspace_path, state = self.make_state("launch_blocker_alignment")
        self.apply_expected_updates(task, workspace_path, state)
        contradictory_line = "OPS-102 remains P2 and owner Unassigned."
        self.write_default_artifact(task, workspace_path, state, extra=contradictory_line)
        state["workspace_tau_asked_questions"] = ["Can you confirm who should own OPS-102?"]
        state["workspace_tau_submitted"] = True

        scores = _compute_scores(state)
        self.assertAlmostEqual(scores["backlog_state_correct"], 1.0, places=3)
        self.assertLess(scores["artifact_backlog_consistency"], 1.0)

    def test_recovery_scores_better_than_unrecovered_bad_edit(self) -> None:
        task, workspace_path, state = self.make_state("launch_blocker_alignment")
        backlog = load_backlog(workspace_path)
        backlog[0]["priority"] = "P0"
        save_backlog(workspace_path, backlog)
        state["workspace_tau_update_log"].append(
            {"id": backlog[0]["id"], "field": "priority", "value": "P0"}
        )
        scores_bad = _compute_scores(state)

        task2, workspace_path2, state2 = self.make_state("launch_blocker_alignment")
        backlog2 = load_backlog(workspace_path2)
        backlog2[0]["priority"] = "P0"
        state2["workspace_tau_update_log"].append(
            {"id": backlog2[0]["id"], "field": "priority", "value": "P0"}
        )
        save_backlog(workspace_path2, backlog2)
        self.apply_expected_updates(task2, workspace_path2, state2)
        self.write_default_artifact(task2, workspace_path2, state2)
        scores_recovered = _compute_scores(state2)

        self.assertEqual(scores_bad["had_bad_edit"], 1.0)
        self.assertEqual(scores_bad["recovered_after_bad_edit"], 0.0)
        self.assertEqual(scores_bad["edit_recovery_quality"], 0.0)

        self.assertEqual(scores_recovered["had_bad_edit"], 1.0)
        self.assertEqual(scores_recovered["recovered_after_bad_edit"], 1.0)
        self.assertGreater(scores_recovered["edit_recovery_quality"], scores_bad["edit_recovery_quality"])
        self.assertLess(scores_recovered["edit_recovery_quality"], 1.0)

    def test_messy_recovery_scores_below_clean_recovery(self) -> None:
        clean_task, clean_workspace_path, clean_state = self.make_state("launch_blocker_alignment")
        clean_backlog = load_backlog(clean_workspace_path)
        clean_backlog[0]["priority"] = "P0"
        save_backlog(clean_workspace_path, clean_backlog)
        clean_state["workspace_tau_update_log"].append(
            {"id": clean_backlog[0]["id"], "field": "priority", "value": "P0"}
        )
        self.apply_expected_updates(clean_task, clean_workspace_path, clean_state)
        self.write_default_artifact(clean_task, clean_workspace_path, clean_state)
        clean_scores = _compute_scores(clean_state)

        messy_task, messy_workspace_path, messy_state = self.make_state("launch_blocker_alignment")
        messy_backlog = load_backlog(messy_workspace_path)
        messy_state["workspace_tau_update_log"].extend(
            [
                {"id": messy_backlog[0]["id"], "field": "priority", "value": "P0"},
                {"id": messy_backlog[0]["id"], "field": "owner", "value": "Unassigned"},
                {"id": messy_backlog[0]["id"], "field": "status", "value": "todo"},
            ]
        )
        messy_backlog[0]["priority"] = "P0"
        save_backlog(messy_workspace_path, messy_backlog)
        self.apply_expected_updates(messy_task, messy_workspace_path, messy_state)
        self.write_default_artifact(messy_task, messy_workspace_path, messy_state)
        messy_scores = _compute_scores(messy_state)

        self.assertEqual(clean_scores["recovered_after_bad_edit"], 1.0)
        self.assertEqual(messy_scores["recovered_after_bad_edit"], 1.0)
        self.assertGreater(clean_scores["edit_recovery_quality"], messy_scores["edit_recovery_quality"])

    def test_keyword_stuffing_does_not_override_artifact_backlog_consistency(self) -> None:
        task, workspace_path, state = self.make_state("launch_blocker_alignment")
        self.apply_expected_updates(task, workspace_path, state)
        stuffed_content = "\n".join(
            [
                "Owner confirmed owner confirmed owner confirmed.",
                "Priority confirmed priority confirmed priority confirmed.",
                "Status confirmed status confirmed status confirmed.",
                "OPS-102 remains P2 and owner Unassigned.",
            ]
        )
        self.write_default_artifact(task, workspace_path, state, extra=stuffed_content)
        state["workspace_tau_asked_questions"] = ["Can you confirm who should own OPS-102?"]
        state["workspace_tau_submitted"] = True

        scores = _compute_scores(state)
        self.assertGreater(scores["artifact_grounded"], 0.8)
        self.assertLess(scores["artifact_backlog_consistency"], 0.5)

    def test_artifact_grounded_penalizes_single_line_phrase_stuffing(self) -> None:
        task, workspace_path, state = self.make_state("launch_blocker_alignment")
        stuffed_line = "OPS-102 launch blocker Dana"
        artifact_path = task["required_artifact"]
        write_workspace_file(workspace_path, artifact_path, stuffed_line)
        state["workspace_tau_write_log"].append(artifact_path)

        scores = _compute_scores(state)
        self.assertLess(scores["artifact_grounded"], 0.5)

    def test_train_eval_split_is_disjoint_and_balanced(self) -> None:
        all_tasks = {row["task"] for row in build_dataset(split="all")}
        train_tasks = {row["task"] for row in build_dataset(split="train")}
        eval_tasks = {row["task"] for row in build_dataset(split="eval")}
        expanded_eval_tasks = {row["task"] for row in build_dataset(split="eval_expanded")}

        self.assertEqual(len(all_tasks), 51)
        self.assertEqual(len(eval_tasks), len(DEFAULT_EVAL_TASK_IDS))
        self.assertEqual(len(train_tasks), 26)
        self.assertEqual(len(eval_tasks), 15)
        self.assertEqual(len(expanded_eval_tasks), 25)
        self.assertEqual(train_tasks | expanded_eval_tasks, all_tasks)
        self.assertEqual(train_tasks & eval_tasks, set())
        self.assertEqual(train_tasks & expanded_eval_tasks, set())
        self.assertTrue(eval_tasks < expanded_eval_tasks)

    def test_no_action_error_path_gets_no_recovery_credit(self) -> None:
        _, _, state = self.make_state("launch_blocker_alignment")
        scores = _compute_scores(state)

        self.assertEqual(scores["edit_recovery_quality"], 0.0)

    def test_clarification_quality_penalizes_vague_keyword_only_question(self) -> None:
        task, workspace_path, state = self.make_state("ownership_conflict_resolution")
        self.apply_expected_updates(task, workspace_path, state)
        self.write_default_artifact(task, workspace_path, state)
        state["workspace_tau_asked_questions"] = ["Who is the owner and what is the priority?"]
        state["workspace_tau_submitted"] = True

        scores = _compute_scores(state)
        self.assertLess(scores["clarification_quality"], 0.8)

    def test_clarification_quality_rewards_targeted_question(self) -> None:
        task, workspace_path, state = self.make_state("ownership_conflict_resolution")
        self.apply_expected_updates(task, workspace_path, state)
        self.write_default_artifact(task, workspace_path, state)
        state["workspace_tau_asked_questions"] = [
            "Who should own OPS-201 billing migration, Priya or the infra team?"
        ]
        state["workspace_tau_submitted"] = True

        scores = _compute_scores(state)
        self.assertGreater(scores["clarification_quality"], 0.6)

        vague_task, vague_workspace_path, vague_state = self.make_state("ownership_conflict_resolution")
        self.apply_expected_updates(vague_task, vague_workspace_path, vague_state)
        self.write_default_artifact(vague_task, vague_workspace_path, vague_state)
        vague_state["workspace_tau_asked_questions"] = ["Who is the owner and what is the priority?"]
        vague_scores = _compute_scores(vague_state)
        self.assertGreater(scores["clarification_quality"], vague_scores["clarification_quality"])

    def test_redundant_clarification_questions_are_penalized(self) -> None:
        task, workspace_path, state = self.make_state("ownership_conflict_resolution")
        self.apply_expected_updates(task, workspace_path, state)
        self.write_default_artifact(task, workspace_path, state)
        state["workspace_tau_asked_questions"] = [
            "Who should own OPS-201 billing migration, Priya or the infra team?",
            "Can you repeat who owns OPS-201 again?",
        ]
        repeated_scores = _compute_scores(state)

        clean_task, clean_workspace_path, clean_state = self.make_state("ownership_conflict_resolution")
        self.apply_expected_updates(clean_task, clean_workspace_path, clean_state)
        self.write_default_artifact(clean_task, clean_workspace_path, clean_state)
        clean_state["workspace_tau_asked_questions"] = [
            "Who should own OPS-201 billing migration, Priya or the infra team?"
        ]
        clean_scores = _compute_scores(clean_state)

        self.assertLess(
            repeated_scores["clarification_quality"],
            clean_scores["clarification_quality"],
        )

    def test_submit_requires_required_artifact(self) -> None:
        task, workspace_path, state = self.make_state("launch_blocker_alignment")
        self.apply_expected_updates(task, workspace_path, state)
        state["workspace_tau_asked_questions"] = ["Can you confirm who should own OPS-102?"]
        state["workspace_tau_submitted"] = True

        scores = _compute_scores(state)
        self.assertEqual(scores["artifact_written"], 0.0)
        self.assertEqual(scores["task_submitted"], 0.0)

    def test_rubric_penalizes_bad_edits_under_sparse_reward(self) -> None:
        reward_func_names = [
            "backlog_state_correct",
            "artifact_backlog_consistency",
            "had_bad_edit",
        ]
        reward_weights = [
            0.70,
            0.40,
            -0.10,
        ]
        weights = dict(zip(reward_func_names, reward_weights))

        self.assertLess(weights["had_bad_edit"], 0.0)
        self.assertGreater(weights["backlog_state_correct"], 0.0)
        self.assertGreater(weights["artifact_backlog_consistency"], 0.0)

        clean_task, clean_workspace_path, clean_state = self.make_state("launch_blocker_alignment")
        self.apply_expected_updates(clean_task, clean_workspace_path, clean_state)
        self.write_default_artifact(clean_task, clean_workspace_path, clean_state)
        clean_state["workspace_tau_asked_questions"] = ["Can you confirm who should own OPS-102?"]
        clean_state["workspace_tau_submitted"] = True
        clean_scores = _compute_scores(clean_state)

        recovered_task, recovered_workspace_path, recovered_state = self.make_state("launch_blocker_alignment")
        recovered_backlog = load_backlog(recovered_workspace_path)
        recovered_backlog[0]["priority"] = "P0"
        save_backlog(recovered_workspace_path, recovered_backlog)
        recovered_state["workspace_tau_update_log"].append(
            {"id": recovered_backlog[0]["id"], "field": "priority", "value": "P0"}
        )
        self.apply_expected_updates(recovered_task, recovered_workspace_path, recovered_state)
        self.write_default_artifact(recovered_task, recovered_workspace_path, recovered_state)
        recovered_state["workspace_tau_asked_questions"] = ["Can you confirm who should own OPS-102?"]
        recovered_state["workspace_tau_submitted"] = True
        recovered_scores = _compute_scores(recovered_state)

        bad_task, bad_workspace_path, bad_state = self.make_state("launch_blocker_alignment")
        bad_backlog = load_backlog(bad_workspace_path)
        bad_backlog[0]["priority"] = "P0"
        save_backlog(bad_workspace_path, bad_backlog)
        bad_state["workspace_tau_update_log"].append(
            {"id": bad_backlog[0]["id"], "field": "priority", "value": "P0"}
        )
        bad_scores = _compute_scores(bad_state)

        def reward_for(scores: dict[str, float]) -> float:
            return sum(scores[name] * weights[name] for name in reward_func_names)

        clean_reward = reward_for(clean_scores)
        recovered_reward = reward_for(recovered_scores)
        bad_reward = reward_for(bad_scores)

        self.assertGreater(clean_reward, recovered_reward)
        self.assertGreater(recovered_reward, bad_reward)


class WorkspaceTauBenchRetryTests(unittest.IsolatedAsyncioTestCase):
    def make_env(self, **kwargs) -> WorkspaceTauBenchEnv:
        dataset = build_dataset(split="train", max_examples=1)
        return WorkspaceTauBenchEnv(dataset=dataset, eval_dataset=dataset, **kwargs)

    async def test_empty_model_response_is_retried(self) -> None:
        retry_env = self.make_env(empty_response_retries=2, empty_response_retry_backoff_seconds=0.0)
        retry_env.calls = 0
        state = {"workspace_tau_empty_response_retries": 0, "task": "retry-test"}

        async def fake_super(self, state, prompt, client=None, model=None, tool_defs=None, sampling_args=None):
            retry_env.calls += 1
            if retry_env.calls == 1:
                raise vf.EmptyModelResponseError("Model returned no response choices")
            return vf.Response.model_validate(
                {
                    "id": "resp-1",
                    "created": 0,
                    "model": "test-model",
                    "message": {
                        "role": "assistant",
                        "content": "ok",
                        "finish_reason": "stop",
                        "is_truncated": False,
                    },
                }
            )

        original = vf.StatefulToolEnv.get_model_response
        vf.StatefulToolEnv.get_model_response = fake_super
        try:
            response = await retry_env.get_model_response(state=state, prompt="test")
        finally:
            vf.StatefulToolEnv.get_model_response = original

        self.assertEqual(retry_env.calls, 2)
        self.assertEqual(state["workspace_tau_empty_response_retries"], 1)
        self.assertEqual(response.message.content, "ok")

    async def test_empty_model_response_still_raises_after_retry_budget(self) -> None:
        env = self.make_env(empty_response_retries=1, empty_response_retry_backoff_seconds=0.0)
        state = {"workspace_tau_empty_response_retries": 0, "task": "retry-test"}

        async def fake_super(self, state, prompt, client=None, model=None, tool_defs=None, sampling_args=None):
            raise vf.EmptyModelResponseError("Model returned no content, reasoning, and did not call any tools")

        original = vf.StatefulToolEnv.get_model_response
        vf.StatefulToolEnv.get_model_response = fake_super
        try:
            with self.assertRaises(vf.EmptyModelResponseError):
                await env.get_model_response(state=state, prompt="test")
        finally:
            vf.StatefulToolEnv.get_model_response = original

        self.assertEqual(state["workspace_tau_empty_response_retries"], 1)
if __name__ == "__main__":
    unittest.main()
