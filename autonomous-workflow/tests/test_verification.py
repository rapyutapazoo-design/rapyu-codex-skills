import os
from pathlib import Path
import stat
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from verification import run_checks, validate_checks


def check(identifier='check', code='print("checked")', **kwargs):
    return dict(id=identifier, argv=[sys.executable, '-c', code], **kwargs)


def config(*checks, **kwargs):
    return dict(version=1, checks=list(checks or [check()]), **kwargs)


class VerificationTests(unittest.TestCase):
    def test_normalization_and_schema(self):
        original = config()
        normalized = validate_checks(original)
        self.assertEqual(normalized['max_workers'], 2)
        self.assertEqual(normalized['checks'][0]['resources'], ['workspace'])
        normalized['checks'][0]['argv'].append('different')
        self.assertEqual(original, config())
        bad = [None, {}, config(version_typo=1), config(max_workers=True), config(max_workers=5),
               dict(version=True, checks=[check()]), dict(version=1, checks=[]),
               config(check(), check()), config(check('../escape')),
               config(check(resources=[])), config(check(resources=[' '])),
               config(check(timeout=True)), config(check(timeout=float('nan'))),
               config(check(timeout=float('inf'))), config(check(timeout=0)),
               config(check(timeout=3601)), config(check(unknown=True))]
        for argv in ([], [''], ['a\0b'], 'command', [3]):
            item = config()
            item['checks'][0]['argv'] = argv
            bad.append(item)
        for item in bad:
            with self.subTest(item=item), self.assertRaises(ValueError):
                validate_checks(item)

    def test_real_commands_failures_and_private_logs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            checks = config(check('good', 'import os; print(os.getcwd())'),
                            check('bad', 'import sys; print("failure"); sys.exit(7)'),
                            dict(id='missing', argv=[str(root / 'missing-executable')]),
                            check('after'))
            records = run_checks(root, checks, root / 'logs')
            self.assertEqual([r['status'] for r in records], ['passed', 'failed', 'error', 'passed'])
            self.assertEqual(records[1]['exit_code'], 7)
            self.assertIn(str(root.resolve()), Path(records[0]['log']).read_text())
            for record in records:
                self.assertEqual(stat.S_IMODE(Path(record['log']).stat().st_mode), 0o600)
                self.assertGreaterEqual(record['elapsed_seconds'], 0)
            with self.assertRaises(ValueError):
                run_checks(root, checks, root / 'logs')

    def test_symlink_output_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'real').mkdir()
            (root / 'link').symlink_to(root / 'real', target_is_directory=True)
            with self.assertRaises(ValueError):
                run_checks(root, config(), root / 'link')

    def test_timeout_and_independent_completion(self):
        with tempfile.TemporaryDirectory() as directory:
            records = run_checks(directory, config(
                check('slow', 'import time; time.sleep(30)', timeout=0.15, resources=['slow']),
                check('fast', resources=['fast'])), Path(directory) / 'logs')
            self.assertEqual([r['status'] for r in records], ['timeout', 'passed'])
            self.assertLess(records[0]['elapsed_seconds'], 5)

    def test_resource_scheduler_overlap_and_exclusion(self):
        active = set()
        overlaps = []
        lock = threading.Lock()
        barrier = threading.Barrier(2, timeout=5)

        def worker(repo, item, log, cancelled):
            with lock:
                self.assertNotIn(item['resources'][0], active)
                active.add(item['resources'][0])
                overlaps.append(len(active))
            if item['id'] in ('one', 'three'):
                barrier.wait()
            with lock:
                active.remove(item['resources'][0])
            return {'id': item['id']}

        with tempfile.TemporaryDirectory() as directory, patch('verification._run_check', worker):
            records = run_checks(directory, config(check('one', resources=['same']),
                check('two', resources=['same']), check('three', resources=['other'])),
                Path(directory) / 'logs')
        self.assertEqual([r['id'] for r in records], ['one', 'two', 'three'])
        self.assertIn(2, overlaps)

    @unittest.skipUnless(os.name == 'posix', 'POSIX process groups')
    def test_timeout_kills_descendants(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            code = ('import subprocess, sys, time; '
                    'subprocess.Popen([sys.executable,"-c",'
                    '"import time; from pathlib import Path; time.sleep(0.6); Path(\'escaped\').touch()"]); '
                    'time.sleep(30)')
            records = run_checks(root, config(check(code=code, timeout=0.25)), root / 'logs')
            self.assertEqual(records[0]['status'], 'timeout')
            time.sleep(0.7)
            self.assertFalse((root / 'escaped').exists())

    def test_log_creation_never_overwrites(self):
        from verification import _run_check
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'existing'
            path.write_text('preserve')
            with self.assertRaises(FileExistsError):
                _run_check(directory, validate_checks(config())['checks'][0], path, threading.Event())
            self.assertEqual(path.read_text(), 'preserve')

    @unittest.skipUnless(os.name == 'posix', 'POSIX process groups')
    def test_interrupt_cleans_up_running_processes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            code = ('from pathlib import Path; import time; '
                    'Path("started").touch(); time.sleep(0.6); Path("escaped").touch()')

            def interrupt(*args, **kwargs):
                deadline = time.monotonic() + 5
                while not (root / 'started').exists():
                    if time.monotonic() > deadline:
                        self.fail('check did not start')
                    time.sleep(0.01)
                raise KeyboardInterrupt

            with patch('verification.wait', interrupt), self.assertRaises(KeyboardInterrupt):
                run_checks(root, config(check(code=code)), root / 'logs')
            time.sleep(0.7)
            self.assertFalse((root / 'escaped').exists())


if __name__ == '__main__':
    unittest.main()
