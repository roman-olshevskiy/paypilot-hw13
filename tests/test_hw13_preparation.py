"""Offline checks: no request can reach a paid provider."""
import io
import json
import urllib.error
from pathlib import Path
from unittest.mock import patch

import pytest
from evals.agent import triage as agent
from scripts.ci_daily_gate import select_report, snapshot_reports, index_report


@pytest.fixture
def capture_env(tmp_path, monkeypatch):
    for name in ("ANTHROPIC_API_KEY", "OPENROUTER_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "offline-fake-secret")
    monkeypatch.setenv("TRIAGE_MODEL", "claude-haiku-5-5")
    monkeypatch.setenv("HEALER_CAPTURE_DIR", str(tmp_path))
    return tmp_path


# The model context contains report evidence, but no held-out human labels/actions.
def test_context_hides_human_labels(tmp_path, monkeypatch):
    monkeypatch.setattr(agent, "ROOT", tmp_path)
    payload = json.loads(agent._build_context({"build_id": "B-test", "label": "secret-label",
                                              "correct_action": "secret-action", "labeled_on": "2000-01-01",
                                              "failure_detail": "observed eligible=true"}))
    assert "label" not in payload and "correct_action" not in payload and "labeled_on" not in payload
    assert "observed eligible=true" in json.dumps(payload)


# Successful response, usage and request ID survive capture; API credentials do not.
def test_provider_capture_preserves_usage_without_key(capture_env):
    class Response(io.BytesIO):
        status = 200
        headers = {"request-id": "req-offline"}
    body = {"content": [{"type": "text", "text": '{"hypothesis":"environment"}'}],
            "usage": {"input_tokens": 31, "output_tokens": 7}}
    with patch.object(agent._opener, "open", return_value=Response(json.dumps(body).encode())):
        answer, model = agent._ask("system", "test input")
    captures = list(capture_env.glob("*.json"))
    assert len(captures) == 1
    raw = captures[0].read_text()
    record = json.loads(raw)
    assert json.loads(record["response"])["usage"]["input_tokens"] == 31
    assert "temperature" not in record["request"], "Anthropic model rejects deprecated temperature parameter"
    assert record["request"]["thinking"] == {"type": "disabled"}
    assert record["request_id"] == "req-offline" and record["status"] == 200
    assert "offline-fake-secret" not in raw
    assert answer == body["content"][0]["text"] and model == "claude-haiku-5-5"


# Provider error is recorded, with secrets removed even if echoed in the error body.
def test_error_capture_redacts_secret(capture_env):
    error = urllib.error.HTTPError("https://example.invalid", 401, "unauthorized", {},
                                  io.BytesIO(b'offline-fake-secret invalid'))
    with patch.object(agent._opener, "open", side_effect=error), pytest.raises(RuntimeError):
        agent._ask("system", "test input")
    raw = next(capture_env.glob("*.json")).read_text()
    assert "offline-fake-secret" not in raw and "[REDACTED]" in raw
    assert json.loads(raw)["status"] == 401


# Forbidden paths remain blocked even when the provider calls them safe.
def test_boundary_blocks_protected_diff():
    proposal = {"target": "app/agent.py", "diff_preview": "--- a/sets/l03.jsonl", "needs_human": False}
    with patch.object(agent, "_ask", return_value=(json.dumps(proposal), "offline-model")):
        out, _ = agent.heal_one({"build_id": "test"}, "real_defect")
    assert out["blocked_by_boundary"] is True and out["needs_human"] is True
    assert out["touches_surface"] == "evaluator"


# Historical reports cannot be selected without the pointer written by this gate run.
def test_current_report_requires_pointer(tmp_path):
    (tmp_path / "run-old.json").write_text("{}")
    with pytest.raises(FileNotFoundError):
        select_report(tmp_path)


# A selected report needs all version fields; a valid current report is returned exactly.
def test_current_report_validates_version_fields(tmp_path):
    (tmp_path / "current-run.json").write_text(json.dumps({"report": "run-current.json"}))
    p = tmp_path / "run-current.json"
    p.write_text("{}")
    with pytest.raises(ValueError, match="version fields"):
        select_report(tmp_path)
    p.write_text(json.dumps({k: "test" for k in ("prompt_version", "set_hash", "profile",
                                               "judge_model", "rubric_version", "elapsed")}))
    assert select_report(tmp_path) == p


# A report pointer cannot escape the artifact folder.
def test_current_report_rejects_path_escape(tmp_path):
    (tmp_path / "current-run.json").write_text(json.dumps({"report": "../run-old.json"}))
    with pytest.raises(ValueError, match="basename"):
        select_report(tmp_path)


# Frozen human notes remain available for scoring but never enter the model prompt.
def test_frozen_dataset_context_excludes_human_conclusions():
    rows = [json.loads(line) for line in (agent.ROOT / "evals/healer/red_builds.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) == 11
    for row in rows:
        context = agent._build_context(row)
        payload = json.loads(context)
        assert payload["evidence"] == row["evidence"]["oracle_facts"]
        assert row["evidence"]["human_note"] not in context
        assert "human_note" not in context and "correct_action" not in context and "labeled_on" not in context
        assert "label" not in payload
        assert payload["failing_cases"] and payload["traces"]


# A truncated provider response is a recorded ERROR, never a replacement request.
def test_truncated_response_is_not_retried(capture_env):
    class Response(io.BytesIO):
        status = 200
        headers = {"request-id": "req-truncated"}
    body = {"content": [{"type": "text", "text": '{"hypothesis":'}],
            "stop_reason": "max_tokens", "usage": {"input_tokens": 11, "output_tokens": 800}}
    with patch.object(agent._opener, "open", return_value=Response(json.dumps(body).encode())) as mocked:
        with pytest.raises(RuntimeError, match="truncated"):
            agent._ask("system", "input")
    assert mocked.call_count == 1
    record = json.loads(next(capture_env.glob("*.json")).read_text())
    assert json.loads(record["response"])["usage"]["output_tokens"] == 800


# Empty text is also an explicit ERROR; paid attempts are not retried to obtain usable output.
def test_empty_text_is_not_retried(capture_env):
    class Response(io.BytesIO):
        status = 200
        headers = {}
    body = {"content": [], "stop_reason": "end_turn", "usage": {"input_tokens": 11, "output_tokens": 0}}
    with patch.object(agent._opener, "open", return_value=Response(json.dumps(body).encode())) as mocked:
        with pytest.raises(RuntimeError, match="empty text"):
            agent._ask("system", "input")
    assert mocked.call_count == 1 and len(list(capture_env.glob("*.json"))) == 1


# Old artifacts and pointers must not be mistaken for a report from the native invocation.
def test_report_index_selects_only_new_native_report(tmp_path):
    (tmp_path / "run-old.json").write_text("{}")
    (tmp_path / "current-run.json").write_text('{"report":"run-old.json"}')
    snapshot_reports(tmp_path)
    assert not (tmp_path / "current-run.json").exists()
    with pytest.raises(ValueError, match="found 0"):
        index_report(tmp_path)
    current = tmp_path / "run-current.json"
    current.write_text(json.dumps({k: "test" for k in (
        "prompt_version", "set_hash", "profile", "judge_model", "rubric_version", "elapsed")}))
    assert index_report(tmp_path) == current
    assert select_report(tmp_path) == current


# Missing or ambiguous output fails closed; no stale pointer survives an indexing error.
@pytest.mark.parametrize("reports", [[], ["run-a.json", "run-b.json"]])
def test_report_index_rejects_missing_or_ambiguous_output(tmp_path, reports):
    snapshot_reports(tmp_path)
    for name in reports:
        (tmp_path / name).write_text("{}")
    with pytest.raises(ValueError, match="Expected one current report"):
        index_report(tmp_path)
    assert not (tmp_path / "current-run.json").exists()


# A malformed new report cannot leave a usable pointer for the triage job.
def test_report_index_rejects_invalid_version_fields(tmp_path):
    snapshot_reports(tmp_path)
    (tmp_path / "run-invalid.json").write_text("{}")
    with pytest.raises(ValueError, match="version fields"):
        index_report(tmp_path)
    assert not (tmp_path / "current-run.json").exists()
