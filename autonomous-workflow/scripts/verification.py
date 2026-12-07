"""Run explicitly authorized checks, without a shell or automatic retries.

Resources are conservative exclusion labels shared within ONE invocation only.
They are not cross-process locks. Commands and their resource declarations must
come from trusted, authorized configuration, never an unreviewed model response.
"""

from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import threading
import time


def validate_checks(config):
    """Return a fresh normalized configuration, rejecting unknown schema fields."""
    if not isinstance(config, dict) or set(config) - {'version', 'max_workers', 'checks'}:
        raise ValueError('invalid check configuration fields')
    if type(config.get('version')) is not int or config['version'] != 1:
        raise ValueError('checks version must be 1')
    workers = config.get('max_workers', 2)
    if type(workers) is not int or not 1 <= workers <= 4:
        raise ValueError('max_workers must be an integer from 1 to 4')
    if not isinstance(config.get('checks'), list) or not config['checks']:
        raise ValueError('checks must be a nonempty list')
    checks, seen = [], set()
    for check in config['checks']:
        if not isinstance(check, dict) or set(check) - {'id', 'argv', 'resources', 'timeout'}:
            raise ValueError('invalid check fields')
        identifier = check.get('id')
        if not isinstance(identifier, str) or not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}', identifier):
            raise ValueError('check id must be a safe lowercase slug of at most 64 characters')
        if identifier in seen:
            raise ValueError('duplicate check id')
        seen.add(identifier)
        argv = check.get('argv')
        if not isinstance(argv, list) or not argv or any(
                not isinstance(arg, str) or not arg or '\0' in arg for arg in argv):
            raise ValueError('argv must contain nonempty strings without NUL')
        resources = check.get('resources', ['workspace'])
        if not isinstance(resources, list) or not resources or any(
                not isinstance(item, str) or not item.strip() or '\0' in item for item in resources):
            raise ValueError('resources must declare at least one nonempty resource')
        timeout = check.get('timeout', 300)
        if type(timeout) not in (int, float) or not 0 < timeout <= 3600 or not math.isfinite(timeout):
            raise ValueError('timeout must be a finite number greater than 0 and at most 3600')
        checks.append({'id': identifier, 'argv': list(argv),
                       'resources': sorted(set(resources)), 'timeout': timeout})
    return {'version': 1, 'max_workers': workers, 'checks': checks}


def _kill(process):
    if os.name == 'posix':
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    elif process.poll() is None:
        process.kill()
    process.wait()


def _run_check(repo, check, log_path, cancelled):
    started = time.monotonic()
    record = {'id': check['id'], 'argv': check['argv'], 'exit_code': None,
              'status': 'error', 'elapsed_seconds': 0, 'log': str(log_path)}
    process = None
    try:
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0)
        fd = os.open(str(log_path), flags, 0o600)
        with os.fdopen(fd, 'wb') as log:
            if cancelled.is_set():
                return record
            try:
                process = subprocess.Popen(check['argv'], cwd=str(repo), stdin=subprocess.DEVNULL,
                                           stdout=log, stderr=subprocess.STDOUT,
                                           start_new_session=(os.name == 'posix'), shell=False)
                deadline = started + check['timeout']
                while True:
                    if cancelled.is_set():
                        _kill(process)
                        record['exit_code'] = process.returncode
                        break
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        _kill(process)
                        record.update(status='timeout', exit_code=process.returncode)
                        break
                    try:
                        code = process.wait(timeout=min(0.1, remaining))
                        record.update(status='passed' if code == 0 else 'failed', exit_code=code)
                        break
                    except subprocess.TimeoutExpired:
                        pass
            except OSError as error:
                log.write(('check launch error: ' + str(error) + '\n').encode())
    finally:
        if process is not None and process.poll() is None:
            _kill(process)
        record['elapsed_seconds'] = round(time.monotonic() - started, 6)
    return record


def run_checks(repo, config, output_dir):
    """Run all checks; return records in configuration order, including failures.

    The output directory must be new or empty, and cannot be a symlink. Logs are
    exclusive mode-0600 files. Interrupts cancel running process groups on POSIX.
    A shared resource serializes checks; disjoint resources permit concurrency.
    """
    config = validate_checks(config)
    repo, output_dir = Path(repo).resolve(), Path(output_dir).absolute()
    if not repo.is_dir():
        raise ValueError('repository directory does not exist')
    if output_dir.is_symlink():
        raise ValueError('output directory cannot be a symlink')
    output_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    if any(output_dir.iterdir()):
        raise ValueError('output directory must be empty')
    cancelled = threading.Event()
    pending, active, results = list(config['checks']), {}, {}
    executor = ThreadPoolExecutor(max_workers=config['max_workers'])
    try:
        while pending or active:
            occupied = {resource for check in active.values() for resource in check['resources']}
            for check in list(pending):
                if len(active) >= config['max_workers']:
                    break
                if occupied.intersection(check['resources']):
                    continue
                future = executor.submit(_run_check, repo, check,
                                         output_dir / (check['id'] + '.log'), cancelled)
                active[future] = check
                occupied.update(check['resources'])
                pending.remove(check)
            done, _ = wait(active, timeout=0.1, return_when=FIRST_COMPLETED)
            for future in done:
                check = active.pop(future)
                results[check['id']] = future.result()
    except BaseException:
        cancelled.set()
        raise
    finally:
        executor.shutdown(wait=True)
    return [results[check['id']] for check in config['checks']]
