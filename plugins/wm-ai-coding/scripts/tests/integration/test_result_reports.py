"""Exit zero, reported tests and current acceptance are distinct evidence."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

from support.runtime import write_change
from wm_ai_coding.evidence.runs import run_check, verification_findings


class ResultReportTests(unittest.TestCase):
    def make_check(self, repo, xml, **extra):
        change = write_change(repo, task_count=1)
        script = "from pathlib import Path;p=Path('.wm/results.xml');p.parent.mkdir(exist_ok=True);p.write_text(" + repr(xml) + ")"
        check = {'id':'task-1','task':'task-1','argv':[sys.executable,'-c',script],
                 'requirements':['capability::R1'],'scenarios':['capability::R1::success'],
                 'test_report':{'format':'junit','path':'.wm/results.xml', **extra}}
        (change/'verification-plan.json').write_text(json.dumps({'checks':[check]}))
        return change

    def test_nested_report_counts_only_real_cases_and_records_skips(self):
        with tempfile.TemporaryDirectory() as directory:
            repo=Path(directory)
            change=self.make_check(repo,'<testsuites><testsuite><testcase name="ok"/><testsuite><testcase name="optional"><skipped/></testcase></testsuite></testsuite></testsuites>', allow_skips=True)
            result=run_check(repo,change,'task-1')
            self.assertEqual('passed', result['status'])
            self.assertEqual({'total':2,'executed':1,'passed':1,'failed':0,'errors':0,'skipped':1},result['test_results']['counts'])
            self.assertTrue((repo/'.wm/runs'/result['id']/'test-report.xml').is_file())
            self.assertEqual([],verification_findings(repo,change))

    def test_skipped_empty_failed_or_invalid_reports_cannot_pass_on_exit_zero(self):
        for xml in ['<testsuite><testcase><skipped/></testcase></testsuite>', '<testsuite/>', '<testsuite><testcase><failure/></testcase></testsuite>', '<testsuite failures="1"><testcase/></testsuite>', 'invalid XML']:
            with self.subTest(report=xml), tempfile.TemporaryDirectory() as directory:
                repo=Path(directory);change=self.make_check(repo,xml)
                result=run_check(repo,change,'task-1')
                self.assertEqual(0,result['exit_code'])
                self.assertEqual('failed',result['status'])
                self.assertTrue(result['test_results']['findings'])
                self.assertTrue(verification_findings(repo,change))

    def test_stale_report_cannot_be_reused_by_a_command_that_did_not_run_tests(self):
        with tempfile.TemporaryDirectory() as directory:
            repo=Path(directory);change=self.make_check(repo,'<testsuite><testcase/></testsuite>')
            first=run_check(repo,change,'task-1')
            self.assertEqual('passed',first['status'])
            data=json.loads((change/'verification-plan.json').read_text())
            data['checks'][0]['argv']=[sys.executable,'-c','pass']
            (change/'verification-plan.json').write_text(json.dumps(data))
            second=run_check(repo,change,'task-1')
            self.assertEqual('failed',second['status'])

    def test_snapshot_report_tampering_invalidates_acceptance(self):
        with tempfile.TemporaryDirectory() as directory:
            repo=Path(directory);change=self.make_check(repo,'<testsuite><testcase/></testsuite>')
            result=run_check(repo,change,'task-1')
            self.assertEqual([],verification_findings(repo,change))
            (repo/'.wm/runs'/result['id']/'test-report.xml').write_text('<changed/>')
            self.assertTrue(verification_findings(repo,change))

    def test_failed_environment_precondition_stops_before_starting_the_check(self):
        with tempfile.TemporaryDirectory() as directory:
            repo=Path(directory);change=self.make_check(repo,'<testsuite><testcase/></testsuite>')
            data=json.loads((change/'verification-plan.json').read_text())
            data['checks'][0]['preflight']=[{'kind':'env','name':'WM_TEST_UNSET_ENV_93127'}]
            (change/'verification-plan.json').write_text(json.dumps(data))
            result=run_check(repo,change,'task-1')
            self.assertEqual('failed',result['status'])
            self.assertIsNone(result['exit_code'])
            self.assertFalse((repo/'.wm/results.xml').exists())
            self.assertFalse(result['preflight']['ready'])

    def test_verification_summary_counts_and_archive_snapshot_remain_auditable(self):
        from wm_ai_coding.evidence.reviews import record_review, write_verification_summary, verification_summary
        from wm_ai_coding.lifecycle.archives import export_evidence, write_manifest, verify_archive
        with tempfile.TemporaryDirectory() as directory:
            repo=Path(directory)
            change=self.make_check(repo,'<testsuite><testcase/><testcase><skipped/></testcase></testsuite>',allow_skips=True)
            first=run_check(repo,change,'task-1')
            record_review(repo,change,reviewer='test-self-review',mode='self',findings=[])
            result=write_verification_summary(repo,change,frontend_changed=False)
            counts=result['execution_summary']['reported_test_counts']
            self.assertEqual(1,counts['executed'])
            self.assertEqual(1,counts['skipped'])
            self.assertEqual(0,result['execution_summary']['checks_without_test_counts'])
            self.assertEqual([],verification_summary(repo,change))
            export_evidence(repo,change)
            report=change/'evidence/runs'/first['id']/'test-report.xml'
            self.assertTrue(report.is_file())
            write_manifest(change)
            self.assertTrue(verify_archive(change)['valid'])
            report.write_text('<changed/>')
            self.assertFalse(verify_archive(change)['valid'])

    def test_unreported_test_counts_are_unknown_not_zero_executions_or_assumed_passes(self):
        from wm_ai_coding.evidence.result_reports import evidence_totals
        result=evidence_totals([{'status':'passed','exit_code':0}])
        self.assertEqual(1,result['checks_without_test_counts'])
        self.assertEqual(0,result['reported_test_counts']['executed'])
