"""Protect against lost files, alias drift and wrong roots after research relocation."""
import ast
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
from tools.legacy_paths import canonical_path, check_aliases


def test_all_recorded_paths_still_resolve_to_their_owned_destination():
    check_aliases(ROOT)
    policy = {r['path']: r['disposition'] for r in json.loads((ROOT / 'docs/integration_audit/artifact_policy.json').read_text())}
    for row in json.loads((ROOT / 'docs/reorganization/moves.json').read_text()):
        if policy[row['new_path']] == 'local_external':
            continue
        old, new = canonical_path(ROOT, row['old_path']), ROOT / row['new_path']
        assert new.exists(), row['new_path']
        assert old.resolve() == new.resolve(), row['old_path']


def test_relocated_research_finds_shared_implementation_in_checkout():
    path = ROOT / 'research/experiments/h2az_only/prepare.py'
    spec = importlib.util.spec_from_file_location('relocated_prepare_contract', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.REPO == ROOT
    assert (module.REPO / 'finetune/finetune_enformer.py').is_file()


def test_active_artwork_root_expressions_find_historical_parent_without_running_builder():
    # Execute only path assignments, never the top-level builder's file writes.
    for name in ['build.py', 'validate.py']:
        path = ROOT / 'manuscript/figure3_candidate_v16/code' / name
        scope = {'Path': Path, '__file__': str(path)}
        tree = ast.parse(path.read_text())
        for node in tree.body:
            if isinstance(node, ast.Assign) and all(isinstance(t, ast.Name) and t.id in {'ROOT', 'REPO', 'PARENT', 'root', 'repo', 'parent'} for t in node.targets):
                exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), 'exec'), scope)
        repo = scope.get('REPO', scope.get('repo'))
        parent = scope.get('PARENT', scope.get('parent'))
        assert repo == ROOT
        assert (canonical_path(ROOT, str(parent.relative_to(ROOT))) / 'rows.tsv').is_file()
