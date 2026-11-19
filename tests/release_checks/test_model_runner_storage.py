"""Exercise runner preparation with fake commands; never delete software or run Docker."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
PREPARE = ROOT / '.github/scripts/prepare-model-runner.sh'


class ModelRunnerStorageTests(unittest.TestCase):
    def run_prepare(self, *, available=30 * 1024**3, inodes=200000,
                    environment='github-hosted', image='ubuntu24', actions='true'):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path / 'docker-data').mkdir()
            commands = {
                'docker': '#!/bin/sh\nif [ "$1" = info ]; then printf "%s\\n" "$TEST_DOCKER_DATA"; fi\nprintf "docker:%s\\n" "$*" >> "$TEST_COMMAND_LOG"\n',
                'sudo': '#!/bin/sh\nprintf "sudo:%s\\n" "$*" >> "$TEST_COMMAND_LOG"\n',
                'df': '#!/bin/sh\ncase "$*" in *--output=avail*) printf "Avail\\n%s\\n" "$TEST_AVAILABLE";; *--output=iavail*) printf "IFree\\n%s\\n" "$TEST_INODES";; *) printf "filesystem diagnostics fixture\\n";; esac\n',
            }
            for name, source in commands.items():
                binary = path / name
                binary.write_text(source)
                binary.chmod(0o755)
            log = path / 'commands.log'
            env = dict(os.environ, PATH=str(path)+os.pathsep+os.environ['PATH'],
                       TEST_DOCKER_DATA=str(path / 'docker-data'), TEST_COMMAND_LOG=str(log),
                       TEST_AVAILABLE=str(available), TEST_INODES=str(inodes),
                       GITHUB_ACTIONS=actions, PHYTOFORMER_RUNNER_ENVIRONMENT=environment, ImageOS=image)
            result = subprocess.run(['bash', str(PREPARE)], env=env, capture_output=True, text=True)
            return result, log.read_text().splitlines()

    def test_disposable_runner_cleanup_is_bounded_and_capacity_boundary_passes(self):
        result, calls = self.run_prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([x for x in calls if x.startswith('sudo:')],
                         ['sudo:rm -rf -- /usr/share/dotnet /usr/local/lib/android /opt/ghc /usr/local/.ghcup'])
        self.assertIn('docker:image prune --all --force', calls)
        self.assertIn('docker:builder prune --all --force', calls)
        self.assertNotIn('volume', ' '.join(calls))
        self.assertNotIn('build --', ' '.join(calls))

    def test_local_self_hosted_and_other_os_never_clean(self):
        for overrides in [dict(actions='false'), dict(environment='self-hosted'), dict(image='ubuntu22')]:
            with self.subTest(overrides=overrides):
                result, calls = self.run_prepare(**overrides)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse(any(x.startswith('sudo:') or 'prune' in x for x in calls))
                self.assertIn('Skipping cleanup', result.stdout)

    def test_low_space_fails_with_larger_runner_action_before_any_build(self):
        result, calls = self.run_prepare(available=30 * 1024**3 - 1, environment='self-hosted')
        self.assertEqual(result.returncode, 2)
        self.assertIn('PHYTOFORMER_MODEL_CPU_RUNNER', result.stderr)
        self.assertIn('No model build was started', result.stderr)
        self.assertFalse(any(x.startswith('sudo:') or 'prune' in x or 'build --' in x for x in calls))

    def test_low_inodes_and_unknown_capacity_fail_closed(self):
        for values in [dict(inodes=199999), dict(available='unknown')]:
            with self.subTest(values=values):
                result, _ = self.run_prepare(**values)
                self.assertEqual(result.returncode, 2)

    def test_every_model_build_workflow_prepares_storage_first(self):
        for name, build in [('container-candidates.yml', 'Build frozen-runtime'),
                            ('source-checks.yml', 'Build test layer'),
                            ('dockerhub-release.yml', 'Validate approved image environments')]:
            text = (ROOT / '.github/workflows' / name).read_text()
            self.assertEqual(text.count('run: bash .github/scripts/prepare-model-runner.sh'), 1)
            self.assertLess(text.index('run: bash .github/scripts/prepare-model-runner.sh'), text.index(build))
            self.assertIn('PHYTOFORMER_MODEL_CPU_RUNNER', text)


if __name__ == '__main__':
    unittest.main()
