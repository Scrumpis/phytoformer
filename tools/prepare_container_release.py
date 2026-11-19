"""Plan Docker Hub version bindings; publish only in an explicitly approved tag workflow.

Planning is offline. Publishing promotes reviewed manifests without rebuilding images;
existing equal version tags are reused, and conflicting versions always fail. Docker Hub
latest aliases move only after all version tags verify. Registry-side version-tag
immutability and coordinated publishers are required to close the check/write race.
"""
import argparse
import base64
import json
import os
from pathlib import Path
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {'preprocess': 'scrumpis/basenji-preprocess', 'metadata': 'scrumpis/geoquery',
           'model': 'scrumpis/enformer-pytorch'}
DIGEST = re.compile(r'sha256:[0-9a-f]{64}')
SOURCE = re.compile(r'docker\.io/(scrumpis/[a-z0-9][a-z0-9._-]*)@(sha256:[0-9a-f]{64})')
ACCEPT = ', '.join(['application/vnd.oci.image.index.v1+json',
                    'application/vnd.oci.image.manifest.v1+json',
                    'application/vnd.docker.distribution.manifest.list.v2+json',
                    'application/vnd.docker.distribution.manifest.v2+json'])


def plan(document, version):
    if not re.fullmatch(r'v\d+\.\d+\.\d+', version) or document.get('version') != version:
        raise ValueError('Version must match the reviewed vMAJOR.MINOR.PATCH binding')
    if set(document.get('images', {})) != set(TARGETS):
        raise ValueError('Exactly the three manuscript image roles are required')
    errors, rows = [], []
    for role, target in TARGETS.items():
        row = document['images'][role]
        if row.get('target_repository') != target:
            raise ValueError('Unexpected target namespace/repository')
        source = row.get('source_ref')
        if not isinstance(source, str) or not SOURCE.fullmatch(source):
            errors.append(f'{role}: reviewed immutable source_ref is missing/invalid')
        if isinstance(source, str) and SOURCE.fullmatch(source) and SOURCE.fullmatch(source).group(1) != target:
            raise ValueError('Source digest must already exist in the same Docker Hub repository')
        if row.get('validated') is not True or not row.get('validation_evidence'):
            errors.append(f'{role}: actual image validation/evidence has not been approved')
        rows.append({'role': role, 'source': source, 'target': f'docker.io/{target}:{version}'})
    if errors:
        raise ValueError('; '.join(errors))
    return rows


def candidate_base(document, role):
    row = document['images'][role]
    match = SOURCE.fullmatch(row.get('base_ref') or '')
    if not match or match.group(1) != TARGETS[role]:
        raise ValueError('Candidate base must be immutable and in the reviewed Docker Hub repository')
    return row['base_ref']


def validate_configuration(document, root=ROOT):
    if not re.fullmatch(r'v\d+\.\d+\.\d+', document.get('version', '')):
        raise ValueError('Expected semantic release version')
    if set(document.get('images', {})) != set(TARGETS):
        raise ValueError('Exactly the three manuscript image roles are required')
    cff = re.search(r'^version:\s*([^\s]+)', (root/'CITATION.cff').read_text(), re.MULTILINE)
    if not cff or document['version'] != 'v'+cff.group(1):
        raise ValueError('Image version must match CITATION.cff')
    for role, target in TARGETS.items():
        row = document['images'][role]
        if row.get('target_repository') != target or row.get('build_context') != '.':
            raise ValueError('Unexpected repository or build context')
        recipe = Path(row['recipe'])
        if recipe.is_absolute() or '..' in recipe.parts or not (root/recipe).is_file():
            raise ValueError('Missing or unsafe recipe path')
        candidate_base(document, role)
    return document['version']


def citation_ready(path, version):
    text = Path(path).read_text()
    match = re.search(r'^version:\s*[\"\']?([^\"\'\s]+)', text, re.MULTILINE)
    if not match or match.group(1) != version.removeprefix('v'):
        raise ValueError('CITATION.cff version must match the intended release')
    if 'name: Phytoformer contributors' in text:
        raise ValueError('Approve the actual software creator list before release')


def publication_guard(version, expected_sha, environment):
    if not re.fullmatch('[0-9a-f]{40}', expected_sha or ''):
        raise ValueError('An exact reviewed 40-character release commit is required')
    wanted = {'GITHUB_REPOSITORY': 'Scrumpis/phytoformer', 'GITHUB_REF': 'refs/tags/'+version,
              'PHYTOFORMER_DOCKER_RELEASE_APPROVED_VERSION': version,
              'PHYTOFORMER_DOCKER_TAGS_IMMUTABLE': 'true'}
    if any(environment.get(k) != v for k, v in wanted.items()):
        raise ValueError('Publishing requires the approved repository/tag/version and immutable-tag acknowledgement')


def manifest_digest(repository, reference):
    """Read registry headers only. Auth/network failures are never interpreted as missing tags."""
    params = urllib.parse.urlencode({'service': 'registry.docker.io', 'scope': f'repository:{repository}:pull'})
    headers = {}
    user, password = os.environ.get('DOCKERHUB_USERNAME'), os.environ.get('DOCKERHUB_TOKEN')
    if user and password:
        headers['Authorization'] = 'Basic '+base64.b64encode((user+':'+password).encode()).decode()
    request = urllib.request.Request('https://auth.docker.io/token?'+params, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        token = json.load(response)['token']
    request = urllib.request.Request(f'https://registry-1.docker.io/v2/{repository}/manifests/{reference}',
                                    headers={'Authorization': 'Bearer '+token, 'Accept': ACCEPT}, method='HEAD')
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = response.headers.get('Docker-Content-Digest', '')
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise RuntimeError(f'Registry metadata read failed (HTTP {error.code}); no tag write authorized') from None
    if not DIGEST.fullmatch(result):
        raise ValueError('Registry did not return an immutable manifest digest')
    return result


def promotion_action(source_digest, existing_digest):
    if existing_digest is None:
        return 'create'
    if existing_digest == source_digest:
        return 'reuse'
    raise ValueError('Version tag already exists with different bytes; refusing overwrite')


def publish(rows, version, inspect=manifest_digest, execute=subprocess.run):
    actions = []
    # Check every source/target before the first write, so a known conflict cannot cause partial publication.
    for row in rows:
        source_repository, source_digest = SOURCE.fullmatch(row['source']).groups()
        if inspect(source_repository, source_digest) != source_digest:
            raise ValueError('Reviewed source manifest is absent or has unexpected identity')
        target_repository = row['target'].removeprefix('docker.io/').rsplit(':', 1)[0]
        action = promotion_action(source_digest, inspect(target_repository, version))
        inspect(target_repository, 'latest')  # Fail on known alias read/auth errors before any write.
        actions.append((row, target_repository, source_digest, action))
    for row, repository, digest, action in actions:
        if action == 'create':
            # Recheck immediately before writing; registry immutability, not this check alone, closes races.
            action = promotion_action(digest, inspect(repository, version))
            if action == 'create':
                execute(['docker', 'buildx', 'imagetools', 'create', '--prefer-index=false',
                         '--tag', row['target'], row['source']], check=True)
        if inspect(repository, version) != digest:
            raise ValueError('Published/reused tag digest verification failed; stop without rollback or deletion')
        print(json.dumps({'image': row['target'], 'digest': digest, 'action': action}))
    # Only Docker Hub aliases are mutable; every version must have verified first.
    for row, repository, digest, _ in actions:
        current = inspect(repository, 'latest')
        action = 'reuse' if current == digest else ('create' if current is None else 'update')
        alias = f'docker.io/{repository}:latest'
        if current != digest:
            execute(['docker', 'buildx', 'imagetools', 'create', '--prefer-index=false',
                     '--tag', alias, row['source']], check=True)
        if inspect(repository, 'latest') != digest:
            raise ValueError('Latest alias digest verification failed; stop without rollback or deletion')
        print(json.dumps({'image': alias, 'digest': digest, 'action': action}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bindings', type=Path, default=ROOT/'containers/release-images.json')
    parser.add_argument('--version', default='v0.2.0')
    parser.add_argument('--base-ref', choices=list(TARGETS), help='Print a reviewed candidate base without publication or network access')
    parser.add_argument('--validate-configuration', action='store_true', help='Validate offline container configuration without requiring release approval')
    parser.add_argument('--source-ref', choices=list(TARGETS), help='Print an approved release source digest after strict preflight')
    parser.add_argument('--publish', action='store_true')
    parser.add_argument('--expected-sha')
    args = parser.parse_args()
    try:
        document = json.loads(args.bindings.read_text())
        if args.publish and (args.base_ref or args.validate_configuration or args.source_ref):
            raise ValueError('Inspection flags cannot be combined with publication')
        if args.base_ref:
            print(candidate_base(document, args.base_ref)); return
        if args.validate_configuration:
            print('PASS: offline container configuration '+validate_configuration(document)); return
        rows = plan(document, args.version)
        if args.source_ref:
            print(next(row['source'] for row in rows if row['role'] == args.source_ref)); return
        citation_ready(ROOT/'CITATION.cff', args.version)
        if args.publish:
            publication_guard(args.version, args.expected_sha, os.environ)
            head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
            tag = subprocess.check_output(['git', 'rev-parse', args.version+'^{commit}'], cwd=ROOT, text=True).strip()
            if head != args.expected_sha or tag != head or subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT):
                raise ValueError('Reviewed tag, checked-out commit or clean-source precondition changed')
            publish(rows, args.version)
        else:
            print(json.dumps({'status': 'OFFLINE_PLAN_ONLY', 'images': rows}, indent=2))
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(2, f'Release blocked: {error}\n')


if __name__ == '__main__':
    main()
