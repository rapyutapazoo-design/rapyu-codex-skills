"""Behavioral coverage for evidence gates, review isolation and explicit recovery."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import test_workflow as fixtures
from test_workflow import StubRuntime, output
from run_workflow import execute, phase_context, reconcile_readonly, snapshot, PHASES
from codex_runtime import CodexRuntime, RuntimeBlocked, RuntimeNeedsInput, request_details


class FeatureTests(unittest.TestCase):
    setUp = fixtures.WorkflowTests.setUp
    tearDown = fixtures.WorkflowTests.tearDown

    def configure_check(self, code):
        self.state['checks'] = {'version': 1, 'checks': [
            {'id': 'acceptance', 'argv': [sys.executable, '-c', code]}]}

    def test_successful_controller_check_records_exit_and_snapshot(self):
        self.configure_check("print('checked')")
        execute(self.repo, self.state, self.path, StubRuntime())
        record = next(h for h in self.state['history'] if h['phase'] == 'implement')
        evidence = record['verification']
        self.assertEqual(evidence['level'], 'controller')
        self.assertEqual(evidence['snapshot'], record['after'])
        self.assertEqual(evidence['checks'][0]['exit_code'], 0)
        self.assertIn('checked', Path(evidence['checks'][0]['log']).read_text())

    def test_failed_checks_never_reach_review_or_push(self):
        self.configure_check('raise SystemExit(7)')
        runtime = StubRuntime()
        with self.assertRaisesRegex(RuntimeBlocked, 'checks failed'):
            execute(self.repo, self.state, self.path, runtime)
        self.assertNotIn('review', runtime.calls)
        self.assertNotIn('push', runtime.calls)
        self.assertEqual(runtime.calls.count('implement'), 3)
        self.assertEqual(self.state['history'][-1]['verification']['checks'][0]['exit_code'], 7)

    def test_failed_check_returns_to_implementation_and_can_recover(self):
        flag = self.root / 'attempt'
        code = 'from pathlib import Path; p=Path(' + repr(str(flag)) + '); existed=p.exists(); p.touch(); raise SystemExit(0 if existed else 1)'
        self.configure_check(code)
        runtime = StubRuntime()
        execute(self.repo, self.state, self.path, runtime)
        self.assertEqual(runtime.calls.count('implement'), 2)
        self.assertEqual(self.state['status'], 'complete')

    def test_checks_that_modify_review_payload_stop(self):
        self.configure_check("from pathlib import Path; Path('unexpected').write_text('changed')")
        with self.assertRaisesRegex(RuntimeBlocked, 'Workspace changed'):
            execute(self.repo, self.state, self.path, StubRuntime())

    def test_no_checks_is_explicitly_model_reported(self):
        execute(self.repo, self.state, self.path, StubRuntime())
        evidence = next(h for h in self.state['history'] if h['phase'] == 'implement')['verification']
        self.assertEqual(evidence['level'], 'model_reported')

    def test_review_omits_implementation_claims_but_keeps_receipts(self):
        impl = output()
        impl['summary'] = 'Trust me, the code is perfect'
        self.state['history'] = [{'phase': 'plan', 'output': output()},
                                 {'phase': 'implement', 'output': impl,
                                  'runtime': {'commands': [{'exit_code': 0}]},
                                  'verification': {'level': 'controller'}}]
        context = phase_context(self.state, 'review')
        self.assertNotIn('Trust me', json.dumps(context))
        self.assertIn('plan', context['handoffs'])
        self.assertEqual(context['observed_commands'], [{'exit_code': 0}])

    def interrupted(self, phase):
        self.state.update(status='waiting_input', next=PHASES.index(phase),
                          required_action={'method': 'approval'},
                          history=[{'phase': phase, 'before': snapshot(self.repo)}])

    def test_explicit_readonly_recovery(self):
        self.interrupted('research')
        reconcile_readonly(self.repo, self.state, self.path)
        self.assertEqual(self.state['status'], 'ready')
        self.assertNotIn('required_action', self.state)
        execute(self.repo, self.state, self.path, StubRuntime())
        self.assertEqual(self.state['status'], 'complete')

    def test_mutable_and_drifted_recovery_rejected(self):
        self.interrupted('implement')
        with self.assertRaises(RuntimeBlocked):
            reconcile_readonly(self.repo, self.state, self.path)
        self.interrupted('review')
        (self.repo / 'external').write_text('user edit')
        with self.assertRaises(RuntimeBlocked):
            reconcile_readonly(self.repo, self.state, self.path)


class RuntimeEvidenceTests(unittest.TestCase):
    def test_close_kills_descendants_even_after_leader_exits(self):
        import os
        import tempfile
        import time
        if os.name != 'posix':
            self.skipTest('POSIX process groups')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            ready, escaped = root / 'ready', root / 'escaped'
            child = ('import signal,time; from pathlib import Path; '
                     'signal.signal(signal.SIGTERM,signal.SIG_IGN); '
                     'Path(' + repr(str(ready)) + ').touch(); time.sleep(0.8); '
                     'Path(' + repr(str(escaped)) + ').touch()')
            parent = ('import subprocess,sys,time; subprocess.Popen([sys.executable,"-c",'
                      + repr(child) + ']); time.sleep(30)')
            runtime = CodexRuntime([sys.executable, '-c', parent])
            def initialized(*args, **kwargs):
                deadline = time.monotonic() + 5
                while not ready.exists():
                    if time.monotonic() > deadline:
                        self.fail('child did not initialize')
                    time.sleep(0.01)
                return {}
            runtime.call = initialized
            with runtime:
                self.assertEqual(runtime.process_group, runtime.proc.pid)
            self.assertIsNone(runtime.process_group)
            time.sleep(0.9)
            self.assertFalse(escaped.exists())

    def test_actual_command_events_and_final_only_items_recorded_once(self):
        runtime = CodexRuntime()
        command = {'type': 'commandExecution', 'id': 'c', 'command': 'test-command',
                   'cwd': '/tmp', 'status': 'completed', 'exitCode': 0}
        final = {'type': 'agentMessage', 'id': 'f', 'phase': 'final_answer', 'text': json.dumps(output())}
        def call(method, params, timeout=None):
            if method == 'thread/start':
                return {'thread': {'id': 't'}, 'model': 'm', 'reasoningEffort': 'low', 'sandbox': {'type': 'readOnly'}}
            runtime.pending.extend([
                {'method': 'item/completed', 'params': {'threadId': 't', 'turnId': 'u', 'item': command}},
                {'method': 'turn/completed', 'params': {'threadId': 't', 'turn': {
                    'id': 'u', 'status': 'completed', 'items': [command, final]}}}])
            return {'turn': {'id': 'u'}}
        runtime.call = call
        receipts = []
        result = runtime.run_phase({'phase': 'research', 'model': 'm', 'effort': 'low'}, Path('/tmp'), '', {},
                                   lambda e: receipts.append(copy.deepcopy(e)))
        self.assertEqual(result['status'], 'complete')
        self.assertEqual(len(receipts[-1]['commands']), 1)
        self.assertEqual(receipts[-1]['commands'][0]['exit_code'], 0)

    def test_request_context_is_bounded_and_excludes_credentials(self):
        details = request_details({'threadId': 't', 'reason': 'r' * 2500,
            'token': 'private', 'command': 'private command',
            'questions': [{'id': 'q', 'question': 'Choose target',
                'options': [{'label': 'staging', 'description': 'Test environment'}]}]})
        self.assertEqual(details['threadId'], 't')
        self.assertNotIn('token', details)
        self.assertNotIn('command', details)
        self.assertLess(len(details['reason']), 2100)
        self.assertEqual(details['questions'][0]['options'][0]['label'], 'staging')

    def test_approval_is_distinct_and_not_approved(self):
        runtime = CodexRuntime()
        responses = []
        runtime.send = responses.append
        runtime.messages.put({'id': 9, 'method': 'approval'})
        with self.assertRaises(RuntimeNeedsInput) as ctx:
            runtime.receive(float('inf'))
        self.assertEqual(ctx.exception.method, 'approval')
        self.assertIn('error', responses[0])


if __name__ == '__main__':
    unittest.main()
