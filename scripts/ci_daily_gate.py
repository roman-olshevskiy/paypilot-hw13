"""Run the native daily gate once and identify its newly created report."""
import json
import subprocess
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


def main():
    folder = Path("reports")
    if sys.argv[1:] == ["--select"]:
        print(select_report(folder))
        return 0
    folder.mkdir(exist_ok=True)
    pointer = folder / "current-run.json"
    pointer.unlink(missing_ok=True)
    before = {p.name for p in folder.glob("run-*.json")}
    result = subprocess.run(["docker", "compose", "run", "--rm", "-e", "SET", "-e", "GATE", "-e", "PROFILE", "-e", "DEFECTS", "eval"])
    new = [p.name for p in folder.glob("run-*.json") if p.name not in before]
    if len(new) != 1:
        print(f"Expected one current report, found {len(new)}", file=sys.stderr)
        return result.returncode or 1
    pointer.write_text(json.dumps({"report": new[0]}) + "\n", encoding="utf-8")
    select_report(folder)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
