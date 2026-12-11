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
            assert set(doc["on"]) == {"workflow_dispatch"}, "Only manual dispatch may publish"
            assert doc["on"]["workflow_dispatch"]["inputs"]["publish"]["default"] == "false"
            assert set(doc["jobs"]) == {"release"}, "Build/test/publish must share the same runner images"
            steps = doc["jobs"]["release"]["steps"]
            publication = next(i for i, step in enumerate(steps) if "--publish" in step.get("run", ""))
            assert steps[publication]["if"] == "${{ inputs.publish }}"
            for name in ["Validate model runtime and scientific CPU tests", "Validate preprocessing and metadata images"]:
                assert next(i for i, step in enumerate(steps) if step.get("name") == name) < publication
            for step in steps[:publication]:
                assert "docker push" not in step.get("run", "")
                assert "DOCKERHUB_TOKEN" not in step.get("env", {})
        if path.name == "plotting-release.yml":
            assert set(doc["on"]) == {"workflow_dispatch"}, "Plotting publication is manual only"
            inputs = doc["on"]["workflow_dispatch"]["inputs"]
            assert inputs["stage"]["default"] == "build"
            assert inputs["stage"]["options"] == ["build", "publish"]
            assert set(doc["jobs"]) == {"plots"}, "Plotting must not rebuild computational images"
            steps = doc["jobs"]["plots"]["steps"]
            assert any(s.get("with", {}).get("ref") == "v0.2.0" for s in steps)
            publication = next(s for s in steps if "plotting_release.py promote" in s.get("run", ""))
            assert publication["if"] == "${{ inputs.stage == 'publish' }}"
            assert publication["env"]["PLOTS_VALIDATION_JSON"] == "${{ inputs.validation_receipt }}"
        if path.name == "container-candidates.yml":
            assert set(doc["on"]["workflow_dispatch"]["inputs"]) == {"build_model", "model_runtime_image", "build_plots"}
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
