"""Parse release YAML and check bounded project contracts; not a full actionlint/CFF validator."""

from pathlib import Path
import re

import yaml


def validate(root):
    checked = []
    for path in sorted((root / ".github").rglob("*.yml")):
        doc = yaml.load(path.read_text(), Loader=yaml.BaseLoader)
        if "workflows" in path.parts:
            assert isinstance(doc.get("on"), dict), f"Missing workflow triggers: {path}"
            assert doc.get("permissions") == {"contents": "read"}, f"Unexpected permissions: {path}"
            for job in doc["jobs"].values():
                assert int(job["timeout-minutes"]) > 0, f"Missing timeout: {path}"
                for step in job.get("steps", []):
                    if "uses" in step:
                        assert re.fullmatch(r"[^@]+@[0-9a-f]{40}", step["uses"]), (
                            f"Unpinned action: {path}")
        checked.append(path.relative_to(root).as_posix())
    path = root / "CITATION.cff"
    cff = yaml.load(path.read_text(), Loader=yaml.BaseLoader)
    assert cff["cff-version"] == "1.2.0"
    assert cff["type"] == "software" and cff["license"] == "Apache-2.0"
    assert cff["authors"] and cff["title"] and cff["message"]
    checked.append("CITATION.cff")
    return checked


if __name__ == "__main__":
    for name in validate(Path(__file__).resolve().parents[1]):
        print("PASS:", name)
    print("YAML parsing and bounded contracts only; full actionlint/CFF schema validation remains separate")
