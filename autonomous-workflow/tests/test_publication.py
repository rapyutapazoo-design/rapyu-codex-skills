"""Outgoing history must not include unaudited pre-run commits."""
import sys
import unittest

import test_workflow as fixtures
from run_workflow import execute, git, snapshot, verify_publication_baseline
from codex_runtime import RuntimeBlocked


class PublicationTests(unittest.TestCase):
    setUp = fixtures.WorkflowTests.setUp
    tearDown = fixtures.WorkflowTests.tearDown
    setup_remote = fixtures.WorkflowTests.setup_remote

    def test_unpublished_baseline_stops_before_model_work(self):
        self.setup_remote()
        (self.repo / 'private').write_text('unreviewed earlier work')
        git(self.repo, 'add', 'private')
        git(self.repo, 'commit', '-m', 'private prior work')
        self.state.update(base_commit=git(self.repo, 'rev-parse', 'HEAD').decode().strip(), checkpoint=snapshot(self.repo))
        runtime = fixtures.StubRuntime()
        with self.assertRaisesRegex(RuntimeBlocked, 'starting commit'):
            execute(self.repo, self.state, self.path, runtime)
        self.assertEqual(runtime.calls, [])

    def test_new_branch_from_published_tip_allowed(self):
        remote = self.setup_remote()
        git(self.repo, 'switch', '-c', 'codex/new')
        self.state['push']['branch'] = 'codex/new'
        self.state['checkpoint'] = snapshot(self.repo)
        execute(self.repo, self.state, self.path, fixtures.StubRuntime())
        self.assertEqual(self.state['status'], 'complete')
        self.assertIn(self.state['commit'], git(remote, 'show-ref', 'refs/heads/codex/new').decode())

    def test_new_branch_with_unpublished_root_rejected(self):
        self.setup_remote()
        self.state['push']['branch'] = 'codex/new'
        self.state['base_commit'] = '0' * 40
        with self.assertRaisesRegex(RuntimeBlocked, 'published'):
            verify_publication_baseline(self.repo, self.state)

    def test_check_timeout_does_not_repeat_implementation(self):
        self.state['checks'] = {'version': 1, 'checks': [{'id': 'slow',
            'argv': [sys.executable, '-c', 'import time; time.sleep(3)'], 'timeout': 0.05}]}
        runtime = fixtures.StubRuntime()
        with self.assertRaisesRegex(RuntimeBlocked, 'timed out'):
            execute(self.repo, self.state, self.path, runtime)
        self.assertEqual(runtime.calls.count('implement'), 1)
        self.assertNotIn('review', runtime.calls)


if __name__ == '__main__':
    unittest.main()
