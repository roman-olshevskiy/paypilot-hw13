"""Opt-in real collection: native eval produces a red report; pytest verifies collection integrity."""
import json
import os
from pathlib import Path

import pytest
import run_eval
import runner
import stand


@pytest.mark.skipif(os.environ.get("HW13_COLLECTION_AUTH") != "1", reason="paid collection requires explicit authorization")
def test_collect_native_red_build(monkeypatch):
    build_id = os.environ["HW13_BUILD_ID"]
    assert build_id in {f"B{i}" for i in range(2, 12)}
    folder = Path("evals/healer/red_builds") / build_id
    folder.mkdir(parents=True, exist_ok=True)
    assert not list(folder.glob("run-*.json")), "Refusing to overwrite a collected build"
    stand.wait_until_ready()
    before = stand.profile()
    original_one_run = runner._one_run
    count = 0

    def record_one_run(case):
        nonlocal count
        result = original_one_run(case)
        count += 1
        out = folder / "individual-runs"
        out.mkdir(exist_ok=True)
        (out / f"run-{count}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return result

    monkeypatch.setattr(runner, "_one_run", record_one_run)
    monkeypatch.setattr(run_eval, "REPORTS_DIR", folder.resolve())
    monkeypatch.setattr(run_eval, "TRACES_DIR", (folder / "traces").resolve())
    result = None
    try:
        result = run_eval.main([])
    finally:
        stand.set_profile(before["profile"])
        stand.set_defects(",".join(before.get("extra_defects", [])) or None)
        after = stand.profile()
        (folder / "collection-state.json").write_text(json.dumps({
            "profile_before": before, "profile_after": after, "native_exit_code": result,
            "note": "A passed collection test means red evidence captured, not correct model behaviour."
        }, indent=2) + "\n", encoding="utf-8")
        assert after["profile"] == before["profile"]
        assert sorted(after.get("extra_defects", [])) == sorted(before.get("extra_defects", []))
    reports = list(folder.glob("run-*.json"))
    assert len(reports) == 1, "Expected exactly one native report"
    report = json.loads(reports[0].read_text(encoding="utf-8"))
    assert all(k in report for k in run_eval.VERSION_FIELDS)
    assert result == 1 and report["failed"] + report["errors"] > 0, "Collected result is not red; retain it, do not retry to force a verdict"
