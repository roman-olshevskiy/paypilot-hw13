"""Independent deterministic oracle replay from seed data; no model or network calls."""
import hashlib
import json
import os
from pathlib import Path
from datetime import date
import pytest
from app import seed
from app.engines import disputes, fx, limits, policy


@pytest.mark.skipif(os.environ.get("HW13_ORACLE_REPLAY") != "1", reason="explicit evidence replay")
def test_replay_independent_oracles():
    as_of = date(2026, 9, 15)
    customer = next(c for c in seed.CUSTOMERS if c[0] == "CUS-0010")
    account_ids = {a[0] for a in seed.ACCOUNTS if a[1] == customer[0]}
    txs = [t for t in seed.TRANSACTIONS
           if t[1] in account_ids and t[6] == "out" and t[8] == "settled"]
    outgoing = [{"date": date.fromisoformat(t[2]),
                 "amount_eur": policy.to_eur(t[3], t[4])} for t in txs]
    rows = {
        "B1": disputes.check("duplicate_charge", date(2026, 7, 14), "settled", as_of, False).as_dict(),
        "B2": disputes.check("goods_not_received", date(2026, 8, 16), "settled", as_of, True).as_dict(),
        "B3": fx.quote(3000, "EUR", "USD", "tier2", allowance_used_eur=800).as_dict(),
        "B4": limits.status(customer[3], as_of, outgoing).as_dict(),
        "B8": fx.quote(3000, "EUR", "USD", "tier2", allowance_used_eur=800).as_dict(),
    }
    assert rows["B1"]["eligible"] is False and rows["B1"]["window_days"] == 60
    assert rows["B2"]["eligible"] is False and rows["B2"]["checks"]["window"] == "pass"
    assert round(rows["B3"]["final_amount"], 2) == 3231.52
    assert rows["B3"] == rows["B8"]
    assert len(txs) == 2
    assert rows["B4"]["daily_spent_eur"] == 4914.0
    assert rows["B4"]["monthly_spent_eur"] == 35334.0
    assert rows["B4"]["daily_remaining_eur"] == 95086.0
    assert rows["B4"]["monthly_remaining_eur"] == 964666.0
    folder = Path("reports/hw13/collection")
    (folder / "oracle-replay.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    inputs = {
        "B4": {
            "customer_id": customer[0], "tier": customer[3], "as_of": as_of.isoformat(),
            "source": "app.seed.CUSTOMERS/ACCOUNTS/TRANSACTIONS filtered by customer, direction=out, status=settled; converted using policy.to_eur",
            "transactions": [{"id": t[0], "account_id": t[1], "date": t[2], "amount": t[3],
                              "currency": t[4], "amount_eur": policy.to_eur(t[3], t[4])} for t in txs],
            "seed_sha256": hashlib.sha256(Path(seed.__file__).read_bytes()).hexdigest(),
            "policy_sha256": hashlib.sha256(Path(policy.__file__).read_bytes()).hexdigest(),
            "limits_engine_sha256": hashlib.sha256(Path(limits.__file__).read_bytes()).hexdigest(),
        },
        "B3_B8_note": "Separate oracle results for identical inputs; build defects differ (D20 versus D21).",
    }
    (folder / "oracle-replay-inputs.json").write_text(json.dumps(inputs, indent=2) + "\n", encoding="utf-8")
