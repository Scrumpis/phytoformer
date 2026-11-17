"""Guard the proposed-clone contract without treating ignored run data as source."""
import hashlib
import importlib.util
import json
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('portable_structure', ROOT/'tools/validate_repository_structure.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


@pytest.fixture
def layout(tmp_path):
    rows=[];policy=[]
    for rel, old, data, disposition in [('owned/source.py','old_source.py',b'x=1\n','repository'),('owned/data.npz','old_data.npz',b'fixture data','local_external')]:
        p=tmp_path/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
        (tmp_path/old).symlink_to(rel)
        rows.append({'old_path':old,'new_path':rel,'sha256':hashlib.sha256(data).hexdigest()})
        policy.append({'path':rel,'disposition':disposition})
    for rel,obj in [('docs/reorganization/moves.json',rows),('docs/integration_audit/artifact_policy.json',policy)]:
        p=tmp_path/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj))
    for rel in ['finetune/finetune_enformer.py','zero_shot/run_zero_shot.py','revalidation/evaluate_publication_checkpoint.py','manuscript/figure3_candidate_v16/code/build.py','research/experiments/h2az_only/prepare.py']:
        p=tmp_path/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('# fixture\n')
    return tmp_path


def test_clone_can_omit_declared_data_but_full_local_check_refuses_it(layout):
    (layout/'owned/data.npz').rename(layout/'owned/preserved_data.npz')
    module.validate(root=layout)
    with pytest.raises(AssertionError,match='Missing required file'):
        module.validate(include_local_artifacts=True,root=layout)


def test_missing_or_changed_repository_source_fails_closed(layout):
    p=layout/'owned/source.py';p.rename(layout/'owned/preserved_source.py')
    with pytest.raises(AssertionError,match='Missing required file'):
        module.validate(root=layout)
    p.write_text('x=2\n')
    with pytest.raises(AssertionError,match='Changed content'):
        module.validate(root=layout)


def test_literal_path_repairs_parse_without_executing_legacy_training():
    import ast
    paths={'triage/unknown/finetune/dev/finetune_enformer_pytorch.py':['tair10_atac/tfrecords/train-0.tfr','tair10_atac/tfrecords/valid-0.tfr'],'preprocess/scripts/optional/tfr_peek.py':['tair10_atac/tfrecords/train-0.tfr']}
    for rel,endings in paths.items():
        tree=ast.parse((ROOT/rel).read_text())
        strings=[n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str)]
        for ending in endings:
            assert any(s.endswith(ending) for s in strings)


def test_five_skills_have_real_project_references_and_required_frontmatter():
    import yaml
    files=list((ROOT/'skills').glob('*/SKILL.md'))
    assert len(files)==5
    for p in files:
        front,body=p.read_text().split('---',2)[1:]
        meta=yaml.safe_load(front)
        assert meta['name']==p.parent.name and meta['description']
    assert (ROOT/'tests/publication_readiness/test_filter_split_input_overlaps.py').is_file()


def test_static_audit_excludes_preserved_broken_sources_but_fails_on_active_error(tmp_path):
    import shutil
    import subprocess
    import sys

    script = tmp_path/'tools/audit_repository_static.py'
    script.parent.mkdir()
    shutil.copyfile(ROOT/'tools/audit_repository_static.py', script)
    shutil.copyfile(ROOT/'tools/legacy_paths.py', script.parent/'legacy_paths.py')
    for rel, value in [('docs/reorganization/inventory.json', []),
                       ('docs/reorganization/move_plan.json', {'local-only.log': 'retained/local-only.log'}),
                       ('CANONICAL_SCIENTIFIC_MANIFEST.json', {})]:
        p = tmp_path/rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(value))
    backup = tmp_path/'docs/integration_audit/originals/broken.py'
    backup.parent.mkdir(parents=True)
    backup.write_text('x = "broken\n')
    command = [sys.executable, str(script), '--output-dir', str(tmp_path/'reports')]
    assert subprocess.run(command, capture_output=True).returncode == 0
    assert not (tmp_path/'docs/reorganization/static_checks.json').exists()
    (tmp_path/'active.py').write_text('x = "broken\n')
    assert subprocess.run(command, capture_output=True).returncode == 1
    report = json.loads((tmp_path/'reports/static_checks.json').read_text())
    assert [row['path'] for row in report['python_errors']] == ['active.py']
    (tmp_path/'active.py').write_text('x = 1\n')
    (tmp_path/'broken_alias').symlink_to('absent_source')
    assert subprocess.run(command, capture_output=True).returncode == 1
    report = json.loads((tmp_path/'reports/static_checks.json').read_text())
    assert report['broken_symlinks'] == ['broken_alias']
