"""Validate the current reproducibility dependency closure and immutable reference identities.

Source/identity validation only: this does not render figures or recompute metrics.
External scientific inputs are declared and checked for valid identities, not treated
as present. Use their numerical workflows to validate actual input files.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re

ROOT=Path(__file__).resolve().parents[1]


def relative(value):
    path=PurePosixPath(value)
    assert value and not path.is_absolute() and '..' not in path.parts and '\\' not in value, f'Unsafe path: {value}'
    return path


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(8<<20),b''):h.update(block)
    return h.hexdigest()


def validate(root=ROOT, public_export=False):
    root=Path(root).resolve()
    manifest=root/'reproducibility/manifest.json'
    assert manifest.is_file(), 'Missing current scientific manifest'
    m=json.loads(manifest.read_text(),parse_constant=lambda x:(_ for _ in ()).throw(ValueError('Nonfinite JSON: '+x)))
    assert m['schema_version']==1 and m['figures'], 'Empty/unsupported scientific manifest'
    locks={}
    for line in (root/relative(m['reference_integrity'])).read_text().splitlines():
        checksum,name=line.split('  ',1);relative(name)
        assert re.fullmatch('[0-9a-f]{64}',checksum) and name not in locks, f'Invalid/duplicate identity: {name}'
        locks[name]=checksum
    assert locks,'Empty reference/source identity contract'
    for name,checksum in locks.items():
        path=root/name
        assert path.is_file() and not path.is_symlink(), f'Missing required file or unsafe symlink: {name}'
        assert digest(path)==checksum, f'Changed content: {name}'
    required=set()
    for key,figure in m['figures'].items():
        assert figure['approved_artifacts'] and figure['render']['required_inputs'],f'Empty figure closure: {key}'
        required.update(figure['approved_artifacts']);required.update(figure['render']['required_inputs'])
        required.add(figure['render']['entrypoint'])
        if figure.get('numerical_producer'):required.add(figure['numerical_producer'])
        for name in figure.get('validation',[]):required.add(name)
    required.update(m.get('shared_sources',[]))
    for table in m.get('supplementary_tables',[]):required.update([table['path'],table['producer']])
    required.update(m.get('shared_sources',[]))
    for table in m.get('supplementary_tables',[]):required.update([table['path'],table['producer']])
    required.update(m.get('shared_sources',[]))
    for table in m.get('supplementary_tables',[]):required.update([table['path'],table['producer']])
    required.update(m.get('shared_sources',[]))
    for table in m.get('supplementary_tables',[]):required.update([table['path'],table['producer']])
    required.update(m.get('shared_sources',[]))
    for table in m.get('supplementary_tables',[]):required.update([table['path'],table['producer']])
    for name in required:
        relative(name)
        assert (root/name).is_file(),f'Missing required file: {name}'
        assert name in locks,f'Unbound required source/reference: {name}'
    external=0
    for name in m['external_artifacts']:
        relative(name);doc=json.loads((root/name).read_text());records=doc['artifacts']
        records=records.values() if isinstance(records,dict) else records
        seen=set()
        for record in records:
            destination=record['destination'];relative(destination)
            assert destination not in seen,f'Duplicate external destination: {destination}'
            seen.add(destination)
            sha=record.get('sha256');size=record.get('bytes')
            assert sha is None or re.fullmatch('[0-9a-f]{64}',sha),destination
            assert size is None or isinstance(size,int) and not isinstance(size,bool) and size>=0,destination
            external+=1
    result={'figures':len(m['figures']),'hashed_current_files':len(locks),'required_paths':len(required),'declared_external_artifacts':external,'scope':'Current dependency closure and identities; no scientific reproduction claimed'}
    print('PASS:',json.dumps(result));return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT)
    p.add_argument('--public-export',action='store_true',help='Compatible source-only spelling; same strict contract')
    a=p.parse_args()
    try:validate(a.root,a.public_export)
    except (AssertionError,ValueError,OSError,KeyError) as e:p.exit(1,str(e)+'\n')
