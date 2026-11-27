"""Fallback reconciliation feeds normal recovery but cannot backfill gates."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from support.runtime import machine_for, write_change
from wm_ai_coding.commands.workflow import main
from wm_ai_coding.integrations.bootstrap import record_degraded


class DegradedRecoveryTests(unittest.TestCase):
    def test_recovery_attaches_actual_changes_without_mutating_stage_or_receipts(self):
        with tempfile.TemporaryDirectory() as directory:
            repo=Path(directory)
            write_change(repo)
            machine=machine_for(repo)
            machine.init(gitignore=False)
            (repo/'src').mkdir()
            record=record_degraded(repo,reason='host hook absent',authorization='user: scoped fix',scope=['src'])
            (repo/'src/new.py').write_text('accepted input, not an accepted task')
            before=(repo/'.wm/state.json').read_bytes()
            output=io.StringIO()
            with contextlib.redirect_stdout(output):
                relative=Path(record['record_path']).relative_to(repo.resolve())
                code=main(['--repo',str(repo),'recovery','--change','c1','--degraded-record',str(relative)])
            self.assertEqual(0,code)
            packet=json.loads(output.getvalue())
            self.assertEqual('clarify',packet['stage'])
            self.assertEqual(['src/new.py'],packet['degraded_reconciliation']['changed_files'])
            self.assertFalse(packet['degraded_reconciliation']['formal_acceptance'])
            self.assertEqual(before,(repo/'.wm/state.json').read_bytes())
