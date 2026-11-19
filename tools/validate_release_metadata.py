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
        if path.name == "dockerhub-release.yml":
            assert set(doc["on"]) == {"workflow_dispatch"}, "Pushes and release events must not publish images"
            assert doc["on"]["workflow_dispatch"]["inputs"]["publish"]["default"] == "false"
            release_commands = "\n".join(step.get("run", "") for job in doc["jobs"].values() for step in job.get("steps", []))
            assert "docker build" not in release_commands and "build_model_candidate.sh" not in release_commands, "Promotion must not rebuild images"
            publication = doc["jobs"]["publish"]
            assert publication["needs"] == "preflight" and publication["environment"] == "dockerhub-release"
            assert publication["if"] == "${{ inputs.publish }}"
            final_env = publication["steps"][-1]["env"]
            for gate in ["PHYTOFORMER_DOCKER_RELEASE_APPROVED_VERSION", "PHYTOFORMER_DOCKER_RELEASE_APPROVED_SHA", "PHYTOFORMER_DOCKER_TAGS_IMMUTABLE"]:
                assert gate in final_env, "Missing helper publication opt-in"
        if path.name == "container-candidates.yml":
            assert doc["on"]["workflow_dispatch"]["inputs"]["preserve_candidates"]["default"] == "false"
            for key in ["model", "build"]:
                job = doc["jobs"][key]
                assert job["environment"] == "dockerhub-release"
                preservation = job["steps"][-1]
                assert preservation["if"] == "${{ inputs.preserve_candidates }}"
                assert "--preserve-candidate" in preservation["run"]
        if path.name == "source-checks.yml":
            assert "PHYTOFORMER_MODEL_CPU_CI" in doc["jobs"]["model-cpu"]["if"]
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
