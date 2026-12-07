import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from resolve_model import load_policy, resolve, PHASES, validate
from codex_runtime import CodexRuntime, RuntimeBlocked
from run_workflow import execute, snapshot, save, git, finalize, scan


def catalog():
    policy = load_policy()
    models = {pair['model'] for values in policy['profiles'].values() for pair in values}
    return {'data': [{'model': model, 'supportedReasoningEfforts': [
        {'reasoningEffort': e} for e in ('low', 'medium', 'high', 'xhigh')]} for model in models]}


def output(status='complete'):
    return {'status': status, 'summary': 'Result with evidence', 'decisions': [], 'artifacts': [],
            'validation': ['test command passed'], 'findings': [], 'unresolved': [],
            'complexity': 'simple', 'signals': {p: [] for p in PHASES}}


class RoutingTests(unittest.TestCase):
    def test_levels_and_escalation(self):
        policy = load_policy()
        for phase, expected in zip(PHASES, ('light', 'high', 'balanced', 'standard', 'balanced', 'light')):
            self.assertEqual(resolve(policy, phase, catalog())['profile'], expected)
        self.assertEqual(resolve(policy, 'research', catalog(), 'complex')['profile'], 'standard')
        self.assertEqual(resolve(policy, 'review', catalog(), signals=['data_loss'])['profile'], 'high')
        with self.assertRaises(ValueError):
            resolve(policy, 'review', catalog(), signals=['network_error'])
        with self.assertRaises(ValueError):
            resolve(policy, 'review', catalog(), escalation=2)

    def test_fixed_and_override(self):
        policy = load_policy()
        policy['phases']['review']['fixed'] = {'model': 'gpt-5.6-sol', 'effort': 'medium'}
        self.assertEqual(resolve(policy, 'review', catalog(), signals=['data_loss'])['effort'], 'medium')
        with self.assertRaises(ValueError):
            resolve(policy, 'review', catalog(), escalation=1)
        policy['mode'] = 'auto'
        self.assertEqual(resolve(policy, 'review', catalog())['effort'], 'high')
        self.assertEqual(resolve(policy, 'review', catalog(), override={'model': 'gpt-5.6-luna', 'effort': 'low'})['model'], 'gpt-5.6-luna')

    def test_precedence_and_bad_schema(self):
        with tempfile.TemporaryDirectory() as d:
            project, request = Path(d)/'p.json', Path(d)/'r.json'
            project.write_text(json.dumps({'phases': {'implement': {'fixed': {'model': 'gpt-5.6-sol', 'effort': 'medium'}}}}))
            request.write_text(json.dumps({'phases': {'implement': {'fixed': {'effort': 'high'}}}}))
            self.assertEqual(load_policy(project, request)['phases']['implement']['fixed']['effort'], 'high')
        policy = load_policy()
        policy['phases']['typo'] = {}
        with self.assertRaises(ValueError):
            validate(policy)

    def test_unavailable_never_silently_falls_back(self):
        policy = load_policy()
        with self.assertRaises(ValueError):
            resolve(policy, 'research', {'data': []})
        policy['phases']['research']['fixed'] = {'model': 'missing', 'effort': 'low'}
        with self.assertRaises(ValueError):
            resolve(policy, 'research', catalog())
        policy['phases']['research']['fallbacks'] = [{'model': 'gpt-5.6-luna', 'effort': 'low'}]
        self.assertTrue(resolve(policy, 'research', catalog())['fallback'])
        with self.assertRaises(ValueError):
            resolve(policy, 'research', catalog(), override={'model': 'other-missing', 'effort': 'low'})


class StubRuntime:
    def __init__(self, statuses=None, mutate=True):
        self.statuses = statuses or {}
        self.calls = []
        self.mutate = mutate

    def catalog(self):
        return catalog()

    def run_phase(self, selection, repo, prompt, schema, callback):
        phase = selection['phase']
        self.calls.append(phase)
        callback({'verified': True, 'model': selection['model'], 'effort': selection['effort']})
        if phase == 'implement' and self.mutate:
            (repo/'change.txt').write_text('implemented\n')
        statuses = self.statuses.get(phase, [])
        return output(statuses.pop(0) if statuses else 'complete')


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.repo = self.root/'repo'
        self.repo.mkdir()
        git(self.repo, 'init', '-b', 'test')
        git(self.repo, 'config', 'user.email', 'test@example.invalid')
        git(self.repo, 'config', 'user.name', 'Test')
        (self.repo/'initial').write_text('base')
        git(self.repo, 'add', 'initial')
        git(self.repo, 'commit', '-m', 'initial')
        self.path = self.root/'state.json'
        self.state = {'version': 1, 'repo': str(self.repo), 'task': 'Write change.txt',
                      'policy': load_policy(), 'base_commit': git(self.repo, 'rev-parse', 'HEAD').decode().strip(),
                      'checkpoint': snapshot(self.repo), 'status': 'ready', 'next': 0,
                      'history': [], 'escalations': {}, 'review_cycles': 0, 'push': None}

    def tearDown(self):
        self.tmp.cleanup()

    def test_complete_without_push(self):
        runtime = StubRuntime()
        execute(self.repo, self.state, self.path, runtime)
        self.assertEqual(runtime.calls, list(PHASES[:-1]))
        self.assertEqual(self.state['status'], 'complete')
        self.assertEqual(git(self.repo, 'rev-parse', 'HEAD').decode().strip(), self.state['base_commit'])

    def test_review_returns_to_implementation(self):
        runtime = StubRuntime({'review': ['needs_changes', 'complete']})
        execute(self.repo, self.state, self.path, runtime)
        self.assertEqual(runtime.calls[-4:], ['implement', 'review', 'implement', 'review'])
        self.assertEqual(self.state['review_cycles'], 1)

    def test_escalation_and_limit(self):
        runtime = StubRuntime({'research': ['escalate', 'complete']})
        execute(self.repo, self.state, self.path, runtime)
        self.assertEqual(self.state['escalations']['research'], 1)
        self.assertEqual(self.state['history'][1]['selection']['profile'], 'high')

    def test_reject_stale_or_interrupted_resume(self):
        (self.repo/'external').write_text('user change')
        with self.assertRaises(RuntimeBlocked):
            execute(self.repo, self.state, self.path, StubRuntime())
        self.state['checkpoint'] = snapshot(self.repo)
        self.state['status'] = 'running'
        with self.assertRaises(RuntimeBlocked):
            execute(self.repo, self.state, self.path, StubRuntime())

    def test_scan_untracked_and_newline_filename(self):
        (self.repo/'normal\nname.txt').write_text('fine')
        scan(self.repo)
        (self.repo/'normal\nname.txt').write_text('ghp_' + 'a'*35)
        with self.assertRaises(RuntimeBlocked):
            scan(self.repo)

    def test_fixed_mode_requires_all_phases(self):
        self.state['policy']['mode'] = 'fixed'
        with self.assertRaises(ValueError):
            validate(self.state['policy'])

    def setup_remote(self):
        remote = self.root/'remote.git'
        remote.mkdir()
        git(remote, 'init', '--bare')
        git(self.repo, 'remote', 'add', 'origin', str(remote))
        git(self.repo, 'push', '--', str(remote), 'HEAD:refs/heads/test')
        self.state['push'] = {'remote': 'origin', 'branch': 'test', 'message': 'feat: change', 'url': str(remote)}
        return remote

    def test_authorized_push_and_idempotent_resume(self):
        remote = self.setup_remote()
        execute(self.repo, self.state, self.path, StubRuntime())
        self.assertEqual(self.state['status'], 'complete')
        commit = self.state['commit']
        self.assertIn(commit, git(remote, 'show-ref').decode())
        self.state['status'] = 'pushing'  # Simulate lost successful push response.
        finalize(self.repo, self.state, self.path)
        self.assertEqual(self.state['status'], 'complete')
        self.assertEqual(git(self.repo, 'rev-list', '--count', 'HEAD').strip(), b'2')

    def test_separate_fetch_push_url_and_no_tags(self):
        destination = self.setup_remote()
        fetch = self.root/'fetch.git'
        fetch.mkdir()
        git(fetch, 'init', '--bare')
        git(self.repo, 'remote', 'set-url', 'origin', str(fetch))
        git(self.repo, 'remote', 'set-url', '--push', 'origin', str(destination))
        git(self.repo, 'tag', '-a', 'private-tag', '-m', 'private')
        git(self.repo, 'config', 'push.followTags', 'true')
        execute(self.repo, self.state, self.path, StubRuntime())
        self.assertIn(self.state['commit'], git(destination, 'show-ref').decode())
        self.assertEqual(git(destination, 'tag'), b'')
        self.state['status'] = 'pushing'
        finalize(self.repo, self.state, self.path)
        self.assertEqual(self.state['status'], 'complete')

    def test_additional_push_url_rejected(self):
        self.setup_remote()
        extra = self.root/'extra.git'
        extra.mkdir()
        git(extra, 'init', '--bare')
        git(self.repo, 'remote', 'set-url', '--add', '--push', 'origin', self.state['push']['url'])
        git(self.repo, 'remote', 'set-url', '--add', '--push', 'origin', str(extra))
        with self.assertRaises(RuntimeBlocked):
            finalize(self.repo, self.state, self.path)

    def test_no_push_after_review_snapshot_changes(self):
        self.setup_remote()
        def changed_scan(repo):
            (repo/'late').write_text('not reviewed')
        with patch('run_workflow.scan', side_effect=changed_scan):
            with self.assertRaises(RuntimeBlocked):
                execute(self.repo, self.state, self.path, StubRuntime())
        self.assertEqual(git(self.repo, 'rev-list', '--count', 'HEAD').strip(), b'1')

    def test_uncertain_commit_is_not_replayed(self):
        self.setup_remote()
        self.state['status'] = 'committing'
        with self.assertRaises(RuntimeBlocked):
            finalize(self.repo, self.state, self.path)


class RuntimeTests(unittest.TestCase):
    def test_mismatch_prevents_turn_start(self):
        runtime = CodexRuntime()
        calls = []
        def call(method, params, timeout=None):
            calls.append(method)
            return {'thread': {'id': 't'}, 'model': 'other', 'reasoningEffort': 'low', 'sandbox': {'type': 'readOnly'}}
        runtime.call = call
        evidence = []
        with self.assertRaises(RuntimeBlocked):
            runtime.run_phase({'phase': 'research', 'model': 'gpt-5.6-luna', 'effort': 'low'}, Path('/tmp'), 'test', {}, evidence.append)
        self.assertEqual(calls, ['thread/start'])
        self.assertFalse(evidence[0]['verified'])

    def test_approval_request_stops(self):
        runtime = CodexRuntime()
        runtime.send = lambda msg: None
        runtime.messages.put({'id': 4, 'method': 'item/commandExecution/requestApproval'})
        with self.assertRaises(RuntimeBlocked):
            runtime.receive(float('inf'))


if __name__ == '__main__':
    unittest.main()
