"""Exercise the real check_limits function body with active D22 and independent limits oracle."""
import ast
import hashlib
import json
import os
from pathlib import Path
from datetime import date
from types import SimpleNamespace

import pytest
from app import seed
from app.engines import limits, policy
from scripts import apply_stand_patch as patcher

SOURCE = Path("/course/app/agent/tools.py")
AS_OF = date(2026, 9, 15)


def baseline_source(path=SOURCE):
    source = path.read_text(encoding="utf-8")
    spec = json.loads(patcher.MANIFEST.read_text(encoding="utf-8"))
    digest = hashlib.sha256(source.encode()).hexdigest()
    if digest == spec["fixed_sha256"]:
        # CI mounts the repaired dependency. Reconstruct only an in-memory baseline for regression comparison.
        source = source.replace(spec["new_block"], spec["old_block"], 1)
    assert hashlib.sha256(source.encode()).hexdigest() == spec["source_sha256"]
    return source


def invoke(source, tier, transactions, active=True):
    tree = ast.parse(source)
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "check_limits")
    namespace = {
        "date": date, "db": SimpleNamespace(one=lambda *args: {"tier": tier}, rows=lambda *args: transactions),
        "policy": policy, "limits_engine": limits, "clock": SimpleNamespace(today=lambda: AS_OF),
        "defects": SimpleNamespace(is_on=lambda key: active and key == "D22"),
    }
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(SOURCE), "exec"), namespace)
    return namespace["check_limits"]("CUS-0010")


def b4_transactions():
    ids = {a[0] for a in seed.ACCOUNTS if a[1] == "CUS-0010"}
    return [{"date": t[2], "amount": t[3], "currency": t[4]} for t in seed.TRANSACTIONS
            if t[1] in ids and t[6] == "out" and t[8] == "settled"]


# B4: with D22 still active, monthly remainder must be 964666, not the daily 95086.
def test_b4_with_active_d22():
    source = baseline_source()
    if os.environ.get("HW13_B4_USE_PATCH", "1") == "1":
        source = patcher.repair_source(source)
    actual = invoke(source, "tier3", b4_transactions(), active=True)
    assert actual["daily_remaining_eur"] == 95086.0
    assert actual["monthly_remaining_eur"] == 964666.0


# Across tiers and date boundaries, patched tool output must match the independent engine, including zero clamp.
@pytest.mark.parametrize("tier,txs", [
    ("tier1", [{"date": "2026-09-15", "amount": 1000, "currency": "EUR"}, {"date": "2026-09-01", "amount": 2000, "currency": "EUR"}, {"date": "2026-08-31", "amount": 49999, "currency": "EUR"}]),
    ("tier2", [{"date": "2026-09-01", "amount": 200001, "currency": "EUR"}]),
    ("tier3", []),
    ("tier2", [{"date": "2026-09-15", "amount": 4200, "currency": "GBP"}]),
])
def test_monthly_result_matches_oracle_for_other_inputs(tier, txs):
    actual = invoke(patcher.repair_source(baseline_source()), tier, txs)
    outgoing = [{"date": date.fromisoformat(t["date"]), "amount_eur": policy.to_eur(t["amount"], t["currency"])} for t in txs]
    assert actual == limits.status(tier, AS_OF, outgoing).as_dict()


# When D22 is disabled, the entire tool payload must stay identical.
def test_clean_profile_preserved():
    source = baseline_source()
    assert invoke(source, "tier3", b4_transactions(), False) == invoke(patcher.repair_source(source), "tier3", b4_transactions(), False)


# A changed source version must fail closed, preventing a patch on unrelated code.
def test_source_hash_mismatch_is_rejected():
    with pytest.raises(ValueError, match="source hash"):
        patcher.repair_source(baseline_source() + "\n# different version\n")


# The file-writing entrypoint must refuse local execution before inspecting or changing the shared stand.
def test_local_patch_execution_is_rejected(monkeypatch):
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.setattr("sys.argv", ["apply_stand_patch.py", "--stand-dir", "/course"])
    with pytest.raises(SystemExit) as exc:
        patcher.main()
    assert exc.value.code == 2


# CI already has the repaired dependency: baseline reconstruction must be in-memory only.
def test_already_patched_ci_source_is_supported_without_writes(tmp_path):
    source = baseline_source()
    fixed = patcher.repair_source(source)
    p = tmp_path / "tools.py"
    p.write_bytes(fixed.encode("utf-8"))
    assert baseline_source(p) == source
    assert p.read_text(encoding="utf-8") == fixed
