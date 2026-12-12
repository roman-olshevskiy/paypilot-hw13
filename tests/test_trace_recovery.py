"""Recover already recorded requests via GET; no new model calls."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import pytest
import stand


@pytest.mark.skipif(os.environ.get("HW13_TRACE_RECOVERY") != "1", reason="explicit evidence recovery only")
def test_recover_b7_individual_traces():
    folder = Path("evals/healer/red_builds/B7")
    report = json.loads(next(folder.glob("run-*.json")).read_text())
    stamp = next(folder.glob("run-*.json")).stem.removeprefix("run-")
    start = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc).timestamp()
    end = datetime.fromisoformat(report["ran_at"]).timestamp()
    trees = stand._call("GET", "/api/_test/traces?limit=100")["traces"]
    trees = sorted([t for t in trees if start <= t["started_at"] <= end
                    and t.get("attributes", {}).get("request.message") == "I'm CUS-0010. Will a 4,500 EUR transfer go through today?"], key=lambda t:t["started_at"])
    assert len(trees) == report["machine"]["agent_calls"] == 5
    out = folder / "individual-runs"
    out.mkdir(exist_ok=True)
    rows = []
    for i, tree in enumerate(trees, 1):
        names = [c["name"] for c in stand.tool_calls(tree)]
        (out / f"run-{i}.json").write_text(json.dumps(tree, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        rows.append({"run": i, "request_id": tree["request_id"], "tool_calls": names,
                     "passed_exact_tool_calls": names == ["check_limits"]})
    (out / "verdicts.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(rows))
