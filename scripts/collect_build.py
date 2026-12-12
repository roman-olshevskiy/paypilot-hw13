"""Invoke the real collection test for one planned build; never overwrites existing evidence."""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("build_id", choices=[f"B{i}" for i in range(2, 12)])
    args = parser.parse_args()
    builds = json.loads((ROOT / "docs/hw13/collection-plan.json").read_text())["builds"]
    entry = next(b for b in builds if b["build_id"] == args.build_id)
    folder = ROOT / "evals/healer/red_builds" / args.build_id
    if list(folder.glob("run-*.json")):
        parser.error("Evidence already exists; repeat must be separately planned and named")
    out = ROOT / "reports/hw13/collection"
    out.mkdir(parents=True, exist_ok=True)
    if (out / (args.build_id + ".execution.json")).exists():
        parser.error("An attempt already exists; inspect it before planning any new attempt")
    cmd = entry["paid_command_after_authorization"][:-1] + [
        "-e", "HW13_COLLECTION_AUTH=1", "-e", "HW13_BUILD_ID=" + args.build_id,
        "--entrypoint", "pytest", "eval", "tests/test_build_collection.py", "-q", "-s",
        "--junitxml=reports/hw13/collection/" + args.build_id + ".xml"]
    started = time.time()
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    (out / (args.build_id + ".log")).write_text(p.stdout + "\n" + p.stderr, encoding="utf-8")
    (out / (args.build_id + ".execution.json")).write_text(json.dumps({
        "build_id": args.build_id, "command": cmd, "collection_test_exit": p.returncode,
        "elapsed_seconds": round(time.time() - started, 2),
        "reports": [str(p.relative_to(ROOT)) for p in folder.glob("run-*.json")],
    }, indent=2) + "\n", encoding="utf-8")
    print(p.stdout[-4000:])
    print("Collection test exit:", p.returncode)
    return p.returncode


if __name__ == "__main__":
    sys.exit(main())
