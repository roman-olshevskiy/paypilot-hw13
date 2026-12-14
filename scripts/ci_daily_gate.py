"""Identify the native gate report for triage; never execute or alter the gate."""
import json
import sys
from pathlib import Path


def select_report(folder):
    folder = Path(folder)
    pointer = json.loads((folder / "current-run.json").read_text(encoding="utf-8"))
    name = pointer["report"]
    if Path(name).name != name or not name.startswith("run-") or not name.endswith(".json"):
        raise ValueError("Invalid report basename")
    path = folder / name
    report = json.loads(path.read_text(encoding="utf-8"))
    fields = ("prompt_version", "set_hash", "profile", "judge_model", "rubric_version", "elapsed")
    if not all(k in report for k in fields):
        raise ValueError("Current report lacks version fields")
    return path


def snapshot_reports(folder):
    folder = Path(folder)
    folder.mkdir(exist_ok=True)
    (folder / "current-run.json").unlink(missing_ok=True)
    before = sorted(p.name for p in folder.glob("run-*.json"))
    (folder / "before-daily.json").write_text(json.dumps(before) + "\n", encoding="utf-8")


def index_report(folder):
    folder = Path(folder)
    pointer = folder / "current-run.json"
    pointer.unlink(missing_ok=True)
    before = set(json.loads((folder / "before-daily.json").read_text(encoding="utf-8")))
    new = [p.name for p in folder.glob("run-*.json") if p.name not in before]
    if len(new) != 1:
        raise ValueError(f"Expected one current report, found {len(new)}")
    pointer.write_text(json.dumps({"report": new[0]}) + "\n", encoding="utf-8")
    try:
        return select_report(folder)
    except Exception:
        pointer.unlink(missing_ok=True)
        raise


def main():
    folder = Path("reports")
    if sys.argv[1:] == ["--select"]:
        print(select_report(folder))
    elif sys.argv[1:] == ["--before"]:
        snapshot_reports(folder)
    elif sys.argv[1:] == ["--after"]:
        print(index_report(folder))
    else:
        raise SystemExit("Use --before, --after or --select; run the native daily command separately")
    return 0


if __name__ == "__main__":
    sys.exit(main())
