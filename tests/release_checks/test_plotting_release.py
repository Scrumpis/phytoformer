"""Offline plotting-publication failure tests; no Docker, registry writes or scientific changes."""
from contextlib import ExitStack, redirect_stdout, redirect_stderr
import copy
import hashlib
import json
import io
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
import urllib.error
import urllib.request
from unittest import mock

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import plotting_release as plots

DIGEST='sha256:'+'a'*64
CONFIG='sha256:'+'b'*64


class PlottingReleaseTests(unittest.TestCase):
    def setUp(self):
        self.doc=json.loads((ROOT/'containers/release-images.json').read_text())
        self.cfg=self.doc['supplemental_images']['plots']
        self.image={'config_digest':CONFIG}
        self.receipt={'schema_version':1,'status':'passed','version':self.doc['version'],
            'source_commit':self.cfg['source_commit'],'source_tag_object':self.cfg['source_tag_object'],
            'image_digest':DIGEST,'config_digest':CONFIG,'fonts_sha256':dict(plots.FONTS),
            'sif_sha256':'c'*64,'outputs':{name:'d'*64 for name in plots.EXPECTED_OUTPUTS},
            'checks':dict.fromkeys(['packages','external_fonts','scientific_geometry_and_numbers',
                                   'all_formats','core_images_unchanged'],True)}

    def check_receipt(self,receipt):
        plots.receipt_check(receipt,DIGEST,self.doc,self.cfg,self.image)

    def test_config_blob_authentication_stays_at_registry_and_bytes_still_verify(self):
        payload=json.dumps({'os':'linux','architecture':'amd64','config':{'Labels':{
            'org.opencontainers.image.revision':self.cfg['source_commit'],
            'org.opencontainers.image.version':'0.2.0',
            'org.opencontainers.image.base.digest':self.cfg['base_ref'].rsplit('@',1)[1]}}}).encode()
        config='sha256:'+hashlib.sha256(payload).hexdigest()
        manifest=json.dumps({'config':{'digest':config}}).encode()
        def opened(request,**kwargs):
            if isinstance(request,str):return io.BytesIO(b'{"token":"registry-fixture"}')
            self.assertEqual(request.host,'registry-1.docker.io')
            self.assertEqual(request.get_header('Authorization'),'Bearer registry-fixture')
            redirected=urllib.request.HTTPRedirectHandler().redirect_request(
                request,None,307,'Temporary Redirect',{},'https://cdn.example.invalid/config?signature=fixture')
            if redirected.has_header('Authorization'):
                raise urllib.error.HTTPError(redirected.full_url,400,'Multiple authentication mechanisms',{},None)
            return io.BytesIO(body)
        for body in [payload,payload+b'corrupted']:
            with mock.patch.object(plots.registry,'registry_manifest',return_value=(DIGEST,manifest)), \
                 mock.patch.object(plots.urllib.request,'urlopen',side_effect=opened):
                if body==payload:
                    self.assertEqual(plots.registry_config(DIGEST,self.cfg,'v0.2.0')['config_digest'],config)
                else:
                    with self.assertRaisesRegex(ValueError,'configuration bytes differ'):
                        plots.registry_config(DIGEST,self.cfg,'v0.2.0')

    def test_http_diagnostic_identifies_host_without_disclosing_signed_url(self):
        error=urllib.error.HTTPError('https://cdn.example.invalid/config?signature=secret',400,'Bad Request',{},None)
        stderr=io.StringIO()
        with mock.patch.object(sys,'argv',['plotting_release.py','build','--source','fixture','--out','fixture']), \
             mock.patch.object(plots,'settings',return_value=(self.doc,self.cfg)), \
             mock.patch.object(plots,'build',side_effect=error),redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as stopped:plots.main()
        self.assertEqual(stopped.exception.code,2)
        self.assertIn('HTTP 400 from cdn.example.invalid',stderr.getvalue())
        self.assertIn('preserve any uploaded candidate',stderr.getvalue())
        self.assertNotIn('signature',stderr.getvalue())
        self.assertNotIn('secret',stderr.getvalue())

    def test_receipt_binds_exact_source_tag_image_config_and_fonts(self):
        self.check_receipt(self.receipt)
        for key in ['image_digest','config_digest','source_commit','source_tag_object','fonts_sha256','status']:
            receipt=copy.deepcopy(self.receipt);receipt[key]='wrong'
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,'bind'):
                self.check_receipt(receipt)

    def test_receipt_requires_every_format_of_every_panel(self):
        for change in ['missing','renamed','bad_hash','failed_check','missing_sif']:
            receipt=copy.deepcopy(self.receipt)
            if change in {'missing','renamed'}:
                key=next(iter(receipt['outputs']));value=receipt['outputs'].pop(key)
                if change=='renamed':receipt['outputs']['unrelated.png']=value
            elif change=='bad_hash':receipt['outputs']['fig1/Fig1.png']='invalid'
            elif change=='failed_check':receipt['checks']['scientific_geometry_and_numbers']=False
            else:receipt.pop('sif_sha256')
            with self.subTest(change=change),self.assertRaises(ValueError):self.check_receipt(receipt)

    def test_non_main_or_automatic_events_cannot_write(self):
        env={'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':'Scrumpis/phytoformer',
             'GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_REF':'refs/heads/main'}
        with mock.patch.dict(os.environ,env,clear=True):plots.ci_write_guard()
        for key in ['GITHUB_REPOSITORY','GITHUB_EVENT_NAME','GITHUB_REF']:
            wrong={**env,key:'wrong'}
            with self.subTest(key=key),mock.patch.dict(os.environ,wrong,clear=True),self.assertRaises(ValueError):
                plots.ci_write_guard()

    def test_core_version_and_latest_are_checked_without_mutation(self):
        known={row['target_repository']:row['published_digest'] for row in self.doc['images'].values()}
        with mock.patch.object(plots.registry,'manifest_digest',side_effect=lambda repo,ref:known[repo]) as query:
            state=plots.core_unchanged(self.doc)
        self.assertEqual(len(state),6)
        self.assertEqual(query.call_count,6)
        with mock.patch.object(plots.registry,'manifest_digest',return_value=DIGEST),self.assertRaisesRegex(ValueError,'changed'):
            plots.core_unchanged(self.doc)

    def promote_fixture(self,existing=None):
        stack=ExitStack();self.addCleanup(stack.close)
        stack.enter_context(mock.patch.object(plots,'source_check'))
        stack.enter_context(mock.patch.object(plots,'ci_write_guard'))
        stack.enter_context(mock.patch.object(plots,'registry_config',return_value=self.image))
        stack.enter_context(mock.patch.object(plots,'core_unchanged',return_value={'core':'unchanged'}))
        stack.enter_context(mock.patch.object(plots.registry,'verify_version_policies'))
        stack.enter_context(mock.patch.dict(os.environ,{'PLOTS_VALIDATION_JSON':json.dumps(self.receipt)}))
        versions={'v0.2.0':existing,'latest':None};commands=[]
        def inspect(repo,ref):
            self.assertEqual(repo,plots.REPOSITORY)
            return versions.get(ref)
        def execute(command,**kwargs):
            commands.append(command)
            self.assertEqual(command[:4],['docker','buildx','imagetools','create'])
            self.assertIn('--prefer-index=false',command)
            target=command[command.index('--tag')+1]
            self.assertTrue(target.startswith('docker.io/'+plots.REPOSITORY+':'))
            self.assertEqual(command[-1],'docker.io/'+plots.REPOSITORY+'@'+DIGEST)
            versions[target.rsplit(':',1)[1]]=DIGEST
        stack.enter_context(mock.patch.object(plots.registry,'manifest_digest',side_effect=inspect))
        stack.enter_context(mock.patch.object(plots.subprocess,'run',side_effect=execute))
        temp=stack.enter_context(tempfile.TemporaryDirectory())
        args=SimpleNamespace(source=Path(temp),digest=DIGEST,receipt_from_env=True,record=Path(temp)/'published.json')
        return args,commands

    def test_conflicting_immutable_version_prevents_all_writes(self):
        args,commands=self.promote_fixture(existing='sha256:'+'e'*64)
        with self.assertRaisesRegex(ValueError,'different contents'):plots.promote(args,self.doc,self.cfg)
        self.assertEqual(commands,[])

    def test_promote_reuses_manifest_only_for_plots_and_never_builds(self):
        args,commands=self.promote_fixture()

        with redirect_stdout(io.StringIO()):plots.promote(args,self.doc,self.cfg)
        self.assertEqual(len(commands),2)
        self.assertEqual(json.loads(args.record.read_text())['digest'],DIGEST)

    def test_existing_identical_version_is_reused(self):
        args,commands=self.promote_fixture(existing=DIGEST)

        with redirect_stdout(io.StringIO()):plots.promote(args,self.doc,self.cfg)
        self.assertEqual(len(commands),1)
        self.assertTrue(commands[0][-2].endswith(':latest'))

    def test_bad_receipt_prevents_all_registry_writes(self):
        args,commands=self.promote_fixture()
        self.receipt['image_digest']='sha256:'+'e'*64
        with mock.patch.dict(os.environ,{'PLOTS_VALIDATION_JSON':json.dumps(self.receipt)}),self.assertRaises(ValueError):
            plots.promote(args,self.doc,self.cfg)
        self.assertEqual(commands,[])

    def test_failed_digest_verification_never_updates_latest(self):
        args,commands=self.promote_fixture()
        with mock.patch.object(plots.registry,'manifest_digest',side_effect=[None,None,'sha256:'+'e'*64]):
            with self.assertRaisesRegex(ValueError,'Promoted digest differs'):plots.promote(args,self.doc,self.cfg)
        self.assertEqual(len(commands),1)
        self.assertTrue(commands[0][-2].endswith(':v0.2.0'))

    def test_wrong_or_dirty_source_stops_before_build_or_publication(self):
        for answers in [['0'*40],[self.cfg['source_commit'],' M plots/Dockerfile']]:
            with mock.patch.object(plots,'run',side_effect=answers),self.assertRaisesRegex(ValueError,'clean checkout'):
                plots.source_check(ROOT,self.doc,self.cfg)
        with mock.patch.object(plots,'run',side_effect=[self.cfg['source_commit'],'','0'*40]):
            with self.assertRaisesRegex(ValueError,'tag identity'):plots.source_check(ROOT,self.doc,self.cfg)

    def test_svg_contract_detects_scientific_geometry_labels_and_positions(self):
        base='<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0 L1 1"/><text x="2" y="3">Pearson r = 0.7</text></svg>'
        with tempfile.TemporaryDirectory() as folder:
            a=Path(folder)/'a.svg';b=Path(folder)/'b.svg';a.write_text(base)
            for altered in [base.replace('L1 1','L2 1'),base.replace('0.7','0.8'),base.replace('Pearson','Spearman'),base.replace('x="2"','x="4"')]:
                b.write_text(altered)
                self.assertNotEqual(plots.svg_contract(a),plots.svg_contract(b))
            b.write_text(base.replace('</svg>','<path data-pearson-italic="true" d="M1 1"/></svg>'))
            self.assertEqual(plots.svg_contract(a),plots.svg_contract(b))

    def test_output_cannot_overwrite_or_enter_source(self):
        with tempfile.TemporaryDirectory() as folder:
            source=Path(folder)/'source';source.mkdir()
            with self.assertRaises(FileExistsError):plots.new_output(source,source)
            with self.assertRaisesRegex(ValueError,'outside'):plots.new_output(source/'new',source)


if __name__=='__main__':unittest.main()
