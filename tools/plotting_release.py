"""Build one plotting candidate, validate its exact digest on HPCC, and promote it without rebuilding."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
import xml.etree.ElementTree as ET

import prepare_container_release as registry

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = 'scrumpis/phytoformer-plots'
FONTS = {'arial.ttf': '413c78f91bd39e134f3c0bb204b1d5a90f29df9efddc8fd26950a178058d5d74',
         'ArialBold.ttf': 'd72db21f9242aedd6b917d8549ad5921766b24d5f8d0becfda2ff4c620b3c2e0'}
PACKAGES = {'systemfonts':'1.3.1','textshaping':'1.0.4','svglite':'2.2.2','patchwork':'1.2.0',
            'ggplot2':'3.5.0','rtracklayer':'1.62.0','Rsamtools':'2.18.0'}
FIGURES = {'fig1':['Fig1'], 'fig2':['Fig2','Fig2c'], 'ed5':['Extended_Data_scratch_vs_fine_tuning']}
ARTWORK = {'fig1': ['Fig1', *['panels/Fig1'+p for p in 'abcd']],
           'fig2': ['Fig2', 'Fig2c', *['panels/Fig2'+p for p in 'abc']],
           'ed5': ['Extended_Data_scratch_vs_fine_tuning']}
EXPECTED_OUTPUTS = {f'{figure}/{stem}.{ext}' for figure, stems in ARTWORK.items()
                    for stem in stems for ext in ['svg', 'pdf', 'png']}


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(8<<20), b''): h.update(block)
    return h.hexdigest()


def run(args, **kwargs):
    return subprocess.check_output([str(x) for x in args], text=True, **kwargs).strip()


def settings():
    doc=json.loads((ROOT/'containers/release-images.json').read_text())
    cfg=doc['supplemental_images']['plots']
    if cfg['target_repository'] != REPOSITORY or cfg['recipe']!='plots/Dockerfile' or cfg['build_context']!='plots':
        raise ValueError('Only the independent plotting image is supported')
    if not re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+',doc['version']): raise ValueError('Invalid release version')
    for key in ['source_commit','source_tag_object']:
        if not re.fullmatch('[0-9a-f]{40}',cfg[key]): raise ValueError('Missing exact source/tag identity')
    registry.citation_ready(ROOT/'CITATION.cff',doc['version'])
    return doc,cfg


def source_check(source, doc, cfg):
    source=Path(source).resolve()
    if run(['git','-C',source,'rev-parse','HEAD'])!=cfg['source_commit'] or run(['git','-C',source,'status','--porcelain']):
        raise ValueError('Use a clean checkout of the approved source commit')
    if (run(['git','-C',source,'rev-parse','refs/tags/'+doc['version']])!=cfg['source_tag_object'] or
        run(['git','-C',source,'rev-parse',doc['version']+'^{commit}'])!=cfg['source_commit']):
        raise ValueError('Approved immutable tag identity differs')
    remote=run(['git','ls-remote','--tags','https://github.com/Scrumpis/phytoformer.git','refs/tags/'+doc['version']])
    if not remote or remote.split()[0]!=cfg['source_tag_object']: raise ValueError('Public release tag changed')
    base=re.search(r'^FROM\s+(\S+)',(source/cfg['recipe']).read_text(),re.M).group(1)
    if 'docker.io/'+base.removeprefix('docker.io/')!=cfg['base_ref']: raise ValueError('Plotting base identity differs')
    subprocess.run([sys.executable,'-B',str(source/'tools/validate_repository_structure.py')],check=True)
    return source


def new_output(path, source):
    path=Path(path).absolute()
    if os.path.lexists(path): raise FileExistsError(path)
    path=path.resolve()
    if path.is_relative_to(source) or path.is_relative_to(ROOT): raise ValueError('Outputs must be outside source/control checkouts')
    path.mkdir(parents=True)
    return path


def core_unchanged(doc):
    state={}
    for row in doc['images'].values():
        repo=row['target_repository']; wanted=row['published_digest']
        for ref in [doc['version'],'latest']:
            actual=registry.manifest_digest(repo,ref)
            if actual!=wanted: raise ValueError('Existing computational image changed: '+repo+':'+ref)
            state[repo+':'+ref]=actual
    return state


def ci_write_guard():
    if os.environ.get('GITHUB_ACTIONS')=='true':
        if (os.environ.get('GITHUB_REPOSITORY')!='Scrumpis/phytoformer' or
            os.environ.get('GITHUB_EVENT_NAME')!='workflow_dispatch' or
            os.environ.get('GITHUB_REF')!='refs/heads/main'):
            raise ValueError('Registry writes require manual dispatch of the reviewed main-branch workflow')


def registry_config(digest, cfg, version):
    if not registry.DIGEST.fullmatch(digest): raise ValueError('Use an immutable OCI manifest digest')
    actual,payload=registry.registry_manifest(REPOSITORY,digest,body=True)
    if actual!=digest: raise ValueError('Candidate manifest identity differs')
    manifest=json.loads(payload); config=manifest.get('config',{}).get('digest','')
    if not registry.DIGEST.fullmatch(config): raise ValueError('Expected a single-platform image manifest')
    params=urllib.parse.urlencode({'service':'registry.docker.io','scope':'repository:'+REPOSITORY+':pull'})
    with urllib.request.urlopen('https://auth.docker.io/token?'+params,timeout=30) as response: token=json.load(response)['token']
    req=urllib.request.Request('https://registry-1.docker.io/v2/'+REPOSITORY+'/blobs/'+config)
    # Blob storage redirects use signed URLs; registry credentials must not follow them.
    req.add_unredirected_header('Authorization','Bearer '+token)
    with urllib.request.urlopen(req,timeout=60) as response: body=response.read()
    if 'sha256:'+hashlib.sha256(body).hexdigest()!=config: raise ValueError('Image configuration bytes differ')
    image=json.loads(body); labels=image.get('config',{}).get('Labels',{})
    if (image.get('os')!='linux' or image.get('architecture')!='amd64' or
        labels.get('org.opencontainers.image.revision')!=cfg['source_commit'] or
        labels.get('org.opencontainers.image.version')!=version.removeprefix('v') or
        labels.get('org.opencontainers.image.base.digest')!=cfg['base_ref'].rsplit('@',1)[1]):
        raise ValueError('Candidate platform, source, version or base differs')
    return {'digest':digest,'config_digest':config,'labels':labels}


def r_probe(prefix):
    checks=[]
    for package,version in PACKAGES.items():
        checks.append("stopifnot(as.character(packageVersion('%s'))=='%s');cat('%s=%s\\n')"%(package,version,package,version))
    for package in ['systemfonts','textshaping','svglite','patchwork']:
        checks.append("stopifnot(startsWith(find.package('%s'),'/opt/phytoformer-r-library/'))"%package)
    text=run(prefix+['Rscript','-e',';'.join(checks)])
    families=run(prefix+['fc-list','-f','%{family}\n'])
    if re.search(r'\bArial\b',families,re.I): raise ValueError('Proprietary Arial is present inside the image')
    return text


def build(args, doc, cfg):
    source=source_check(args.source,doc,cfg); out=new_output(args.out,source)
    before=core_unchanged(doc)
    image='phytoformer-plots:candidate'
    subprocess.run(['docker','build','--platform','linux/amd64','--provenance=false',
        '--label','org.opencontainers.image.revision='+cfg['source_commit'],
        '--label','org.opencontainers.image.version='+doc['version'].removeprefix('v'),
        '--label','org.opencontainers.image.base.digest='+cfg['base_ref'].rsplit('@',1)[1],
        '--tag',image,'--file',str(source/cfg['recipe']),str(source/cfg['build_context'])],check=True)
    info=json.loads(run(['docker','image','inspect','--format','{{json .}}',image]))
    (out/'r-packages.txt').write_text(r_probe(['docker','run','--rm','--network','none','--entrypoint','env',info['Id']])+'\n')
    record={'source_commit':cfg['source_commit'],'config_digest':info['Id'],'candidate_tag':None,'digest':None}
    if args.push_candidate:
        ci_write_guard(); registry.verify_version_policies([{'repository':REPOSITORY}],doc['version'])
        token=os.environ.get('GITHUB_RUN_ID') or uuid.uuid4().hex[:12]
        tag='candidate-'+cfg['source_commit'][:12]+'-'+token
        target='docker.io/'+REPOSITORY+':'+tag
        subprocess.run(['docker','tag',info['Id'],target],check=True)
        subprocess.run(['docker','push',target],check=True)
        digest=registry.manifest_digest(REPOSITORY,tag); check=registry_config(digest,cfg,doc['version'])
        if check['config_digest']!=info['Id']: raise ValueError('Pushed candidate differs from tested local image')
        record.update(candidate_tag=target,digest=digest)
    if core_unchanged(doc)!=before: raise ValueError('Computational images changed during plotting build')
    (out/'candidate.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record,indent=2))


def svg_contract(path):
    root=ET.parse(path).getroot()
    geometry=[];numbers=[]
    for node in root.iter():
        name=node.tag.rsplit('}',1)[-1]
        if name=='text':
            text=''.join(node.itertext())
            if text != 'r': numbers.append((text, *(node.get(k,'') for k in ['x','y','transform','text-anchor'])))
        if name not in {'text','tspan'} and node.get('data-pearson-italic')!='true':
            geometry.append((node.tag,sorted(node.attrib.items())))
    return geometry,Counter(numbers)


def compare_figures(result, source, figure):
    for name in FIGURES[figure]:
        actual=result/(name+'.svg'); reference=source/'reproducibility/figures'/figure/'reference'/(name+'.svg')
        if svg_contract(actual)!=svg_contract(reference): raise ValueError('Scientific SVG geometry/numerical labels differ: '+name)


def validate(args, doc, cfg):
    source=source_check(args.source,doc,cfg);out=new_output(args.out,source)
    fonts=Path(args.font_dir).resolve()
    for name,wanted in FONTS.items():
        if sha(fonts/name)!=wanted: raise ValueError('Licensed manuscript font identity differs: '+name)
    image=registry_config(args.digest,cfg,doc['version']);before=core_unchanged(doc)
    runtime=shutil.which('singularity') or shutil.which('apptainer')
    if not runtime: raise FileNotFoundError('Singularity/Apptainer is required for HPCC validation')
    sif=out/'phytoformer-plots.sif';(out/'tmp').mkdir();(out/'cache').mkdir()
    env={**os.environ,'SINGULARITY_TMPDIR':str(out/'tmp'),'SINGULARITY_CACHEDIR':str(out/'cache'),
         'APPTAINER_TMPDIR':str(out/'tmp'),'APPTAINER_CACHEDIR':str(out/'cache')}
    subprocess.run([runtime,'pull','--disable-cache',str(sif),'docker://docker.io/'+REPOSITORY+'@'+args.digest],env=env,check=True)
    prefix=[runtime,'exec','--containall','--cleanenv','--no-home',str(sif)]
    packages=r_probe(prefix);(out/'r-packages.txt').write_text(packages+'\n')
    figures=out/'figures';figures.mkdir()
    for figure in FIGURES:
        command=[runtime,'exec','--containall','--cleanenv','--no-home','--env','PYTHONDONTWRITEBYTECODE=1',
                 '--bind',str(source)+':/repo:ro,'+str(fonts)+':/fonts:ro,'+str(figures)+':/outputs',
                 '--pwd','/repo',str(sif),'python3','-B','reproducibility/render.py',figure,
                 '--out','/outputs/'+figure,'--font-dir','/fonts','--svg-only']
        subprocess.run(command,env=env,check=True)
        result=figures/figure;compare_figures(result,source,figure)
        # The approved workflow explicitly uses HPCC native librsvg/Cairo for vector export.
        export=[sys.executable,'-B',str(source/'reproducibility/figures/export_svg.py'),
                '--folder',str(result),'--font-dir',str(fonts)]
        if figure in {'fig2','ed5'}:export+=['--pixel-fit-white']
        subprocess.run(export,check=True)
        compare_figures(result,source,figure)
        for svg in result.rglob('*.svg'):
            root=ET.parse(svg).getroot();_,_,w,h=map(float,root.get('viewBox').split())
            png=svg.with_suffix('.png').read_bytes();pdf=svg.with_suffix('.pdf').read_bytes()
            if png[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',png[16:24])!=(round(w*450/72),round(h*450/72)):
                raise ValueError('PNG export dimensions differ: '+str(svg))
            if not pdf.startswith(b'%PDF-') or len(pdf)<1000:raise ValueError('Invalid PDF export')
    files={str(p.relative_to(figures)):sha(p) for p in figures.rglob('*') if p.suffix in {'.svg','.pdf','.png'}}
    if set(files)!=EXPECTED_OUTPUTS:raise ValueError('Expected all 33 R-figure/panel SVG/PDF/PNG files')
    source_check(source,doc,cfg)
    if core_unchanged(doc)!=before:raise ValueError('Computational images changed during validation')
    receipt={'schema_version':1,'status':'passed','version':doc['version'],'source_commit':cfg['source_commit'],
             'source_tag_object':cfg['source_tag_object'],'image_digest':args.digest,'config_digest':image['config_digest'],
             'sif_sha256':sha(sif),'fonts_sha256':FONTS,'outputs':files,'export_environment':'HPCC native librsvg/Cairo',
             'checks':{'packages':True,'external_fonts':True,'scientific_geometry_and_numbers':True,'all_formats':True,'core_images_unchanged':True}}
    (out/'validation.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('PASS: exact OCI candidate validated on HPCC; receipt: '+str(out/'validation.json'))


def receipt_check(receipt, digest, doc, cfg, image):
    expected={'schema_version':1,'status':'passed','version':doc['version'],'source_commit':cfg['source_commit'],
              'source_tag_object':cfg['source_tag_object'],'image_digest':digest,'config_digest':image['config_digest'],'fonts_sha256':FONTS}
    if any(receipt.get(k)!=v for k,v in expected.items()):raise ValueError('Validation receipt does not bind this approved image/source/fonts')
    required={'packages','external_fonts','scientific_geometry_and_numbers','all_formats','core_images_unchanged'}
    if set(receipt.get('checks',{}))!=required or not all(v is True for v in receipt['checks'].values()):raise ValueError('Incomplete validation checks')
    outputs=receipt.get('outputs',{})
    if set(outputs)!=EXPECTED_OUTPUTS or not all(isinstance(v,str) and re.fullmatch('[0-9a-f]{64}',v) for v in outputs.values()):raise ValueError('Missing full-format validation identities')
    if not re.fullmatch('[0-9a-f]{64}',receipt.get('sif_sha256','')):raise ValueError('Missing converted SIF identity')


def promote(args, doc, cfg):
    source_check(args.source,doc,cfg);ci_write_guard()
    image=registry_config(args.digest,cfg,doc['version'])
    receipt=json.loads(os.environ['PLOTS_VALIDATION_JSON']) if args.receipt_from_env else json.loads(Path(args.receipt).read_text())
    receipt_check(receipt,args.digest,doc,cfg,image)
    before=core_unchanged(doc)
    registry.verify_version_policies([{'repository':REPOSITORY}],doc['version'])
    existing=registry.manifest_digest(REPOSITORY,doc['version'])
    if existing is not None and existing!=args.digest: raise ValueError('Immutable plotting version already has different contents')
    for ref in [doc['version'],'latest']:
        current=registry.manifest_digest(REPOSITORY,ref)
        if current!=args.digest:
            subprocess.run(['docker','buildx','imagetools','create','--prefer-index=false','--tag','docker.io/'+REPOSITORY+':'+ref,
                            'docker.io/'+REPOSITORY+'@'+args.digest],check=True)
        if registry.manifest_digest(REPOSITORY,ref)!=args.digest: raise ValueError('Promoted digest differs; stop without rollback')
    if core_unchanged(doc)!=before: raise ValueError('Computational images changed during plotting publication')
    result={'image':REPOSITORY+':'+doc['version'],'digest':args.digest,'config_digest':image['config_digest'],
            'source_commit':cfg['source_commit'],'validation_sha256':hashlib.sha256(json.dumps(receipt,sort_keys=True).encode()).hexdigest(),
            'computational_images_unchanged':True}
    Path(args.record).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    for name in ['build','validate','promote']:
        p=sub.add_parser(name);p.add_argument('--source',type=Path,required=True)
        if name in {'build','validate'}:p.add_argument('--out',type=Path,required=True)
        if name in {'validate','promote'}:p.add_argument('--digest',required=True)
        if name=='build':p.add_argument('--push-candidate',action='store_true')
        if name=='validate':p.add_argument('--font-dir',type=Path,required=True)
        if name=='promote':
            g=p.add_mutually_exclusive_group(required=True);g.add_argument('--receipt',type=Path);g.add_argument('--receipt-from-env',action='store_true')
            p.add_argument('--record',type=Path,required=True)
    args=parser.parse_args()
    try:
        doc,cfg=settings();{'build':build,'validate':validate,'promote':promote}[args.command](args,doc,cfg)
    except urllib.error.HTTPError as error:
        host=urllib.parse.urlsplit(error.url).hostname or 'unknown host'
        parser.exit(2,f'Plotting registry verification blocked: HTTP {error.code} from {host}; '
                      'preserve any uploaded candidate and retry verification by digest.\n')
    except (OSError,ValueError,KeyError,RuntimeError,subprocess.SubprocessError) as error:
        parser.exit(2,'Plotting release blocked: '+str(error)+'\n')


if __name__=='__main__':main()
