"""A missing host hook must have a useful, non-mutating recovery path."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from support.paths import PLUGIN_ROOT


class BootstrapTests(unittest.TestCase):
    def test_read_only_bootstrap_returns_usable_launcher_without_initializing_project(self):
        from wm_ai_coding.integrations.bootstrap import inspect_startup
        with tempfile.TemporaryDirectory(prefix='wm project ') as directory:
            repo = Path(directory)
            result = inspect_startup(repo, root=PLUGIN_ROOT)
            self.assertTrue(result['ready'])
            self.assertEqual('unverified', result['hook_activation'])
            launcher = result['launcher']
            process = subprocess.run(launcher['argv_prefix'] + ['--help'], cwd=launcher['workdir'], capture_output=True, text=True)
            self.assertEqual(0, process.returncode, process.stderr)
            self.assertFalse((repo / '.wm').exists())

    def test_missing_yaml_is_reported_without_traceback_from_the_public_entry(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([sys.executable, '-S', str(PLUGIN_ROOT / 'scripts/wm.py'), '--repo', directory, 'bootstrap'], cwd=directory, capture_output=True, text=True)
            self.assertEqual(4, result.returncode, result.stderr)
            data = json.loads(result.stdout)
            self.assertFalse(data['ready'])
            self.assertIsNone(data['launcher'])
            self.assertIn('pyyaml', [check['id'] for check in data['checks'] if not check['available']])
            self.assertNotIn('Traceback', result.stderr)

    def test_degraded_record_requires_authorized_scope_and_does_not_advance_state(self):
        from wm_ai_coding.integrations.bootstrap import record_degraded, reconcile_degraded
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            (repo / '.wm').mkdir()
            state = repo / '.wm/state.json'
            state.write_text('{"active_change":"existing","stage":"clarify"}')
            before = state.read_bytes()
            (repo / 'src').mkdir()
            (repo / 'src/a.py').write_text('original')
            with self.assertRaises(ValueError):
                record_degraded(repo, reason='hook absent', authorization='', scope=['src'])
            with self.assertRaises(ValueError):
                record_degraded(repo, reason='hook absent', authorization='user: optimize', scope=['../outside'])
            packet = record_degraded(repo, reason='hook absent', authorization='user: optimize', scope=['src'])
            self.assertFalse(packet['formal_acceptance'])
            (repo / 'src/a.py').write_text('changed')
            (repo / 'src/b.py').write_text('new')
            report = reconcile_degraded(repo, Path(packet['record_path']))
            self.assertEqual(['src/a.py', 'src/b.py'], report['changed_files'])
            self.assertFalse(report['formal_acceptance'])
            self.assertEqual(before, state.read_bytes())
            record = Path(packet['record_path'])
            content = json.loads(record.read_text())
            content['formal_acceptance'] = True
            record.write_text(json.dumps(content))
            with self.assertRaises(ValueError):
                reconcile_degraded(repo, record)

    def test_missing_bundle_module_never_produces_a_ready_launcher(self):
        from wm_ai_coding.integrations.bootstrap import inspect_startup
        with tempfile.TemporaryDirectory() as directory:
            result = inspect_startup(Path(directory), root=Path(directory))
            self.assertFalse(result['ready'])
            self.assertIsNone(result['launcher'])

    def test_typed_preflight_does_not_run_commands_or_disclose_environment_values(self):
        from wm_ai_coding.integrations.preconditions import inspect_preconditions
        with tempfile.TemporaryDirectory() as directory, patch.dict('os.environ', {'WM_TEST_SECRET': 'do-not-print'}):
            checks = [{'kind':'env','name':'WM_TEST_SECRET'}, {'kind':'file','path':'missing.txt'}]
            result = inspect_preconditions(Path(directory), checks)
            self.assertFalse(result['ready'])
            self.assertTrue(result['checks'][0]['available'])
            self.assertNotIn('do-not-print', json.dumps(result))
            with self.assertRaises(ValueError):
                inspect_preconditions(Path(directory), [{'kind':'shell','argv':['anything']}])

    def test_tcp_preflight_is_local_and_explicit_and_does_not_resolve_arbitrary_dns(self):
        import socket
        from wm_ai_coding.integrations.preconditions import inspect_preconditions
        with tempfile.TemporaryDirectory() as directory, socket.socket() as listener:
            listener.bind(('127.0.0.1',0));listener.listen(1)
            result=inspect_preconditions(Path(directory),[{'kind':'tcp','host':'127.0.0.1','port':listener.getsockname()[1]}])
            self.assertTrue(result['ready'])
            with self.assertRaises(ValueError):
                inspect_preconditions(Path(directory),[{'kind':'tcp','host':'unbounded.example','port':5432}])

    def test_plan_preflight_uses_public_command_and_missing_environment_is_nonzero(self):
        with tempfile.TemporaryDirectory() as directory:
            repo=Path(directory)
            plan=repo/'verification-plan.json'
            plan.write_text(json.dumps({'checks':[{'id':'db','argv':[sys.executable,'-c','pass'],
                'preflight':[{'kind':'env','name':'WM_TEST_UNSET_ENV_93127'}]}]}))
            result=subprocess.run([sys.executable,str(PLUGIN_ROOT/'scripts/wm.py'),
                'preflight','--project',str(repo),'--plan',str(plan),'--json'],capture_output=True,text=True)
            self.assertEqual(1,result.returncode,result.stderr)
            self.assertFalse(json.loads(result.stdout)['ok'])
            self.assertFalse((repo/'.wm').exists())
