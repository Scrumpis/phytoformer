"""Publish tested local release images; normal pushes/releases never invoke this helper automatically."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {'model': 'scrumpis/enformer-pytorch', 'preprocess': 'scrumpis/basenji-preprocess',
           'metadata': 'scrumpis/geoquery'}
LOCAL_IMAGES = {'model': 'phytoformer-model-runtime:candidate', 'preprocess': 'phytoformer-preprocess:candidate',
                'metadata': 'phytoformer-metadata:candidate'}
DIGEST = re.compile(r'sha256:[0-9a-f]{64}')
SOURCE = re.compile(r'docker\.io/(scrumpis/[a-z0-9][a-z0-9._-]*)@(sha256:[0-9a-f]{64})')
ACCEPT = ', '.join(['application/vnd.oci.image.index.v1+json',
                    'application/vnd.oci.image.manifest.v1+json',
                    'application/vnd.docker.distribution.manifest.list.v2+json',
                    'application/vnd.docker.distribution.manifest.v2+json'])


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

def registry_manifest(repository, reference, body=False):
    """Read immutable registry identities; optionally verify raw manifest bytes. Fail closed on auth errors."""
    params = urllib.parse.urlencode({'service': 'registry.docker.io', 'scope': f'repository:{repository}:pull'})
    headers = {}
    user, password = os.environ.get('DOCKERHUB_USERNAME'), os.environ.get('DOCKERHUB_TOKEN')
    if user and password:
        headers['Authorization'] = 'Basic '+base64.b64encode((user+':'+password).encode()).decode()
    request = urllib.request.Request('https://auth.docker.io/token?'+params, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        token = json.load(response)['token']
    request = urllib.request.Request(f'https://registry-1.docker.io/v2/{repository}/manifests/{reference}',
                                    headers={'Authorization': 'Bearer '+token, 'Accept': ACCEPT}, method='GET' if body else 'HEAD')
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = response.headers.get('Docker-Content-Digest', '')
            payload = response.read() if body else None
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None, None
        raise RuntimeError(f'Registry metadata read failed (HTTP {error.code}); no tag write authorized') from None
    if not DIGEST.fullmatch(result):
        raise ValueError('Registry did not return an immutable manifest digest')
    if body and 'sha256:'+hashlib.sha256(payload).hexdigest() != result:
        raise ValueError('Registry manifest bytes do not match its digest')
    return result, payload

def manifest_digest(repository, reference):
    return registry_manifest(repository, reference)[0]

def source_guard(expected_sha):
    if not re.fullmatch('[0-9a-f]{40}', expected_sha or ''):
        raise ValueError('An exact 40-character source commit is required')
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    if head != expected_sha or subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT):
        raise ValueError('Expected source SHA or clean checkout precondition changed')


def plan(document, version):
    if validate_configuration(document) != version:
        raise ValueError('Version must match the reviewed image configuration and citation')
    return [{'role': role, 'repository': repo, 'target': f'docker.io/{repo}:{version}',
             'local_image': LOCAL_IMAGES[role]} for role, repo in TARGETS.items()]


def publication_guard(version, expected_sha, environment):
    if not re.fullmatch('[0-9a-f]{40}', expected_sha or ''):
        raise ValueError('An exact reviewed 40-character release commit is required')
    wanted = {'GITHUB_REPOSITORY': 'Scrumpis/phytoformer', 'GITHUB_REF': 'refs/tags/'+version,
              'GITHUB_EVENT_NAME': 'workflow_dispatch'}
    if any(environment.get(key) != value for key, value in wanted.items()):
        raise ValueError('Publishing requires manual dispatch on the approved repository/version tag')


def version_policy(metadata, version):
    settings = metadata.get('immutable_tags_settings', {})
    rules = settings.get('rules') or []
    if (settings.get('enabled') is not True or not rules or
            not all(isinstance(rule, str) for rule in rules) or
            not any(re.search(rule, version) for rule in rules) or
            any(re.search(rule, 'latest') for rule in rules)):
        raise ValueError('Configure Docker Hub version tags as immutable (for example ^v[0-9]+\\.[0-9]+\\.[0-9]+$) and leave latest mutable')


def verify_version_policies(rows, version):
    user, secret = os.environ.get('DOCKERHUB_USERNAME'), os.environ.get('DOCKERHUB_TOKEN')
    if not user or not secret:
        raise ValueError('DOCKERHUB_USERNAME and DOCKERHUB_TOKEN are required')
    request = urllib.request.Request('https://hub.docker.com/v2/auth/token',
        data=json.dumps({'identifier':user,'secret':secret}).encode(), headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(request, timeout=30) as response:
        token = json.load(response)['access_token']
    for row in rows:
        owner, name = row['repository'].split('/')
        request = urllib.request.Request(f'https://hub.docker.com/v2/namespaces/{owner}/repositories/{name}',
                                         headers={'Authorization':'Bearer '+token})
        with urllib.request.urlopen(request, timeout=30) as response:
            metadata = json.load(response)
        if metadata.get('namespace') != owner or metadata.get('name') != name or metadata.get('is_private') is not False:
            raise ValueError('Expected the existing public release repository: '+row['repository'])
        version_policy(metadata, version)


def local_image(role):
    return json.loads(subprocess.check_output(['docker','image','inspect','--format','{{json .}}',LOCAL_IMAGES[role]], text=True))


def published_config(digest, payload, expected):
    if digest and json.loads(payload).get('config', {}).get('digest') != expected:
        raise ValueError('Version tag already exists with different content; refusing overwrite')


def publish(rows, version, source_sha, inspect=registry_manifest, local=local_image,
            execute=subprocess.run, policy=verify_version_policies):
    policy(rows, version)
    checked = []
    # Validate every local image and existing destination before the first registry write.
    for row in rows:
        image = local(row['role'])
        if (image.get('Os') != 'linux' or image.get('Architecture') != 'amd64' or
                image.get('Config', {}).get('Labels', {}).get('org.opencontainers.image.revision') != source_sha or
                not DIGEST.fullmatch(image.get('Id',''))):
            raise ValueError('Tested local image platform/revision/config identity mismatch')
        digest, payload = inspect(row['repository'], version, body=True)
        published_config(digest, payload, image['Id'])
        inspect(row['repository'], 'latest')  # Authentication errors must fail before any writes.
        checked.append((row, image['Id']))
    verified = []
    for row, config in checked:
        repository = row['repository']
        digest, payload = inspect(repository, version, body=True)
        published_config(digest, payload, config)
        action = 'reuse'
        if not digest:
            execute(['docker','tag',row['local_image'],row['target']], check=True, stdout=sys.stderr)
            execute(['docker','push',row['target']], check=True, stdout=sys.stderr)
            digest, payload = inspect(repository, version, body=True)
            if not digest:
                raise ValueError('Pushed version has no verified registry manifest; stop and inspect registry state')
            published_config(digest, payload, config)
            action = 'push'
        if inspect(repository, version)[0] != digest:
            raise ValueError('Version manifest changed during verification; stop without rollback')
        record = {'image':row['target'],'digest':digest,'image_config_digest':config,
                  'source_commit':source_sha,'action':action}
        verified.append((row, digest))
        print(json.dumps(record), flush=True)
    # All three version tags must verify before moving any latest alias.
    for row, digest in verified:
        repository = row['repository']; target = f'docker.io/{repository}:latest'
        current = inspect(repository, 'latest')[0]
        if current != digest:
            execute(['docker','buildx','imagetools','create','--prefer-index=false','--tag',target,
                     f'docker.io/{repository}@{digest}'], check=True, stdout=sys.stderr)
        if inspect(repository, 'latest')[0] != digest:
            raise ValueError('Latest manifest verification failed; inspect registry state before retrying')
        print(json.dumps({'image':target,'digest':digest,'source_commit':source_sha,
                          'action':'reuse' if current == digest else 'update'}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bindings', type=Path, default=ROOT/'containers/release-images.json')
    parser.add_argument('--version', default='v0.2.0')
    parser.add_argument('--base-ref', choices=list(TARGETS))
    parser.add_argument('--validate-configuration', action='store_true')
    parser.add_argument('--check-source', action='store_true')
    parser.add_argument('--publish', action='store_true')
    parser.add_argument('--expected-sha')
    args = parser.parse_args()
    try:
        document = json.loads(args.bindings.read_text())
        if sum(bool(x) for x in [args.base_ref,args.validate_configuration,args.check_source,args.publish]) > 1:
            raise ValueError('Inspection flags cannot be combined with publication')
        if args.base_ref:
            print(candidate_base(document,args.base_ref));return
        if args.check_source:
            source_guard(args.expected_sha);print('PASS: exact clean source');return
        if args.validate_configuration:
            print('PASS: image configuration '+validate_configuration(document));return
        rows = plan(document,args.version)
        citation_ready(ROOT/'CITATION.cff',args.version)
        if args.publish:
            source_guard(args.expected_sha)
            publication_guard(args.version,args.expected_sha,os.environ)
            tag = subprocess.check_output(['git','rev-parse',args.version+'^{commit}'],cwd=ROOT,text=True).strip()
            if tag != args.expected_sha:
                raise ValueError('Version tag does not match the approved source SHA')
            subprocess.run(['git','merge-base','--is-ancestor',args.expected_sha,'origin/main'],cwd=ROOT,check=True)
            publish(rows,args.version,args.expected_sha)
        else:
            print(json.dumps({'images':rows},indent=2))
    except (OSError,ValueError,KeyError,RuntimeError,subprocess.SubprocessError) as error:
        parser.exit(2,f'Release blocked: {error}\n')


if __name__ == '__main__':
    main()
