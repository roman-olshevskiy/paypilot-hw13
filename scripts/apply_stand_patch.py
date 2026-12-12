"""Apply the reviewed B4 adaptation only to fresh pinned GitHub Actions dependencies."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "patches/stand-fix-D22.json"


def repair_source(source):
    spec = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if hashlib.sha256(source.encode("utf-8")).hexdigest() != spec["source_sha256"]:
        raise ValueError("Unexpected source hash; refusing to patch another version")
    if source.count(spec["old_block"]) != 1:
        raise ValueError("Expected exactly one faulty D22 block")
    fixed = source.replace(spec["old_block"], spec["new_block"], 1)
    if hashlib.sha256(fixed.encode("utf-8")).hexdigest() != spec["fixed_sha256"]:
        raise ValueError("Unexpected patch result")
    return fixed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stand-dir", required=True)
    args = parser.parse_args()
    if os.environ.get("CI") != "true" or os.environ.get("GITHUB_ACTIONS") != "true":
        parser.error("Fresh GitHub Actions workspace only; local shared stand must not be changed")
    stand = Path(args.stand_dir).resolve()
    spec = json.loads(MANIFEST.read_text(encoding="utf-8"))
    head = subprocess.run(["git", "-C", str(stand), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    if head != spec["source_ref"]:
        raise ValueError("Unexpected stand ref")
    if subprocess.run(["git", "-C", str(stand), "status", "--porcelain"], check=True, capture_output=True, text=True).stdout:
        raise ValueError("Refusing to modify an existing dirty dependency")
    target = (stand / spec["source_file"]).resolve()
    if not target.is_relative_to(stand):
        raise ValueError("Target escaped dependency checkout")
    fixed = repair_source(target.read_text(encoding="utf-8"))
    target.write_bytes(fixed.encode("utf-8"))
    changed = subprocess.run(["git", "-C", str(stand), "diff", "--name-only"], check=True, capture_output=True, text=True).stdout.splitlines()
    if changed != [spec["source_file"]]:
        raise ValueError("Unexpected changed dependency paths")
    out = ROOT / "reports"
    out.mkdir(exist_ok=True)
    (out / "stand-patch.json").write_bytes((json.dumps({"stand_head":head,"changed_paths":changed,"source_sha256":spec["source_sha256"],"fixed_sha256":spec["fixed_sha256"],"proposal":spec["proposal"],"D22_disabled":False}, indent=2) + "\n").encode("utf-8"))
    diff = subprocess.run(["git", "-C", str(stand), "diff", "--", spec["source_file"]], check=True, capture_output=True).stdout
    (out / "stand-patch.diff").write_bytes(diff)
    print("Applied B4 adaptation to isolated CI dependency; D22 stays active.")


if __name__ == "__main__":
    main()
