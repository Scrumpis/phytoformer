"""Fast, read-only source checks. Native Python is supported for this tool only."""

import argparse
import ast
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIRS = ("preprocess", "zero_shot", "finetune", "annotation", "plots", "containers", "tools", "tests", "reproducibility")
DOCS = ("README.md", "AGENTS.md", "docs/AGENT_GUIDE.md", "plots/README.md", "CONTRIBUTING.md", "docs/INSTALLATION.md", "docs/TESTING.md",
        "docs/LICENSING.md", "docs/RELEASE_POLICY.md", "docs/RELEASE_CHECKLIST.md", "docs/DATA_DISTRIBUTION.md",
        "docs/MANUSCRIPT_REPRODUCTION.md", "docs/REPOSITORY_MAP.md",
        "docs/PUBLIC_DISTRIBUTION.md", "reproducibility/README.md", "containers/README.md",
        "preprocess/README.md", "zero_shot/README.md", "finetune/README.md", "annotation/README.md")
SECRET = re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|AKIA[0-9A-Z]{16}"
                    rb"|gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{70,}")


def check(root, export_tree=False):
    errors = []
    counts = {"python": 0, "shell": 0, "links": 0, "json": 0, "secret_screen_files": 0}
    paths = set()
    for name in SOURCE_DIRS:
        paths.update(p for p in (root / name).rglob("*") if p.is_file() and not p.is_symlink()
                     and "__pycache__" not in p.parts)
    for path in sorted(paths):
        if path.suffix == ".py":
            counts["python"] += 1
            try:
                ast.parse(path.read_bytes(), filename=str(path.relative_to(root)))
            except (SyntaxError, ValueError) as exc:
                errors.append(f"Python syntax: {path.relative_to(root)}: {exc}")
        if path.suffix in {".sh", ".sb", ".sbatch", ".slurm"}:
            counts["shell"] += 1
            result = subprocess.run(["bash", "-n", str(path)], capture_output=True, text=True)
            if result.returncode:
                errors.append(f"Shell syntax: {path.relative_to(root)}: {result.stderr.strip()}")
    for name in DOCS:
        path = root / name
        if not path.is_file():
            errors.append(f"Missing maintained guide: {name}")
            continue
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text()):
            if re.match(r"[a-z]+://|mailto:|#", target):
                continue
            counts["links"] += 1
            target = target.split("#", 1)[0]
            if not (path.parent / target).exists():
                errors.append(f"Broken link: {name}: {target}")
    for path in sorted((root / "reproducibility").rglob("*.json")):
        counts["json"] += 1
        try:
            json.loads(path.read_text())
        except (ValueError, OSError) as exc:
            errors.append(f"JSON: {path.relative_to(root)}: {exc}")
    # Review current distributed candidates, including preserved historical files.
    if export_tree:
        if not (root / "PUBLIC_EXPORT_REVIEW.json").is_file():
            errors.append("--export-tree requires a prepared review-export receipt")
            return {"counts": counts, "errors": errors}
        names = [p.relative_to(root).as_posix() for p in root.rglob("*")
                 if p.is_file() and ".git" not in p.relative_to(root).parts]
    else:
        result = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                                cwd=root, capture_output=True)
        if result.returncode:
            errors.append("Git file enumeration failed; secret screen was not performed")
            names = []
        else:
            names = set(result.stdout.decode().split("\0")) - {""}
    for name in names:
        path = root / name
        if any(part in {".aws", ".codex", ".agents", ".venv"} for part in Path(name).parts):
            errors.append(f"Local credential/configuration directory in distribution: {name}")
            continue
        if path.is_symlink():
            if not path.exists() or not path.resolve().is_relative_to(root.resolve()):
                errors.append(f"Broken or external distribution symlink: {name}")
            continue
        if not path.is_file():
            continue
        # Git ignores and export-ignore can be bypassed by force-add or a source clone.
        # Inspect magic bytes before the text-size limit, including renamed font files.
        with path.open("rb") as handle:
            signature = handle.read(4)
        if (path.suffix.lower() in {".ttf", ".otf", ".woff", ".woff2"} or
                signature in {b"\x00\x01\x00\x00", b"OTTO", b"ttcf", b"wOFF", b"wOF2"}):
            errors.append(f"Standalone font program in distribution: {name}")
            continue
        if path.stat().st_size > 2_000_000:
            continue
        data = path.read_bytes()
        if b"\0" in data[:8192]:
            continue
        counts["secret_screen_files"] += 1
        if SECRET.search(data):
            errors.append(f"Potential credential signature (review without exposing value): {name}")
    return {"scope": "maintained source syntax, guide links, manifest JSON, bounded current-file secret signatures",
            "counts": counts, "errors": errors,
            "limits": "No scientific imports, full-history credential scan, URL checks, or biological validation"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--export-tree", action="store_true", help="Check a prepared standalone review tree without Git metadata")
    args = parser.parse_args()
    report = check(args.root.resolve(), export_tree=args.export_tree)
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    if report["errors"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
