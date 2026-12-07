#!/usr/bin/env python3
"""Scan git changes for obvious secrets and excluded files."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess


EXCLUDED_PATTERNS = [
    re.compile(r"(^|/)\.env(\..*)?$"),
    re.compile(r"\.(pem|key|p12|pfx)$", re.IGNORECASE),
    re.compile(r"(^|/)node_modules/"),
    re.compile(r"\.log$", re.IGNORECASE),
    re.compile(r"(^|/)\.DS_Store$"),
]

SECRET_PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][^'\"]{12,}['\"]"),
    re.compile(r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    re.compile(r"ghp_[A-Za-z0-9_]{30,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{40,}"),
    re.compile(r"sk-[A-Za-z0-9]{32,}"),
]


def run_git(args: list[str]) -> str:
    result = subprocess.run(
        ["git", *args],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "git command failed")
    return result.stdout


def changed_files() -> list[str]:
    # NUL separation handles spaces, newlines and quoted/renamed paths.
    changed = run_git(["diff", "--name-only", "--no-renames", "-z", "HEAD"])
    untracked = run_git(["ls-files", "--others", "--exclude-standard", "-z"])
    return sorted(set(p for p in (changed + untracked).split("\0") if p))


def diff_text() -> str:
    return run_git(["diff", "--no-ext-diff", "--cached"]) + "\n" + run_git(
        ["diff", "--no-ext-diff"]
    )


def main() -> int:
    findings: list[dict[str, str]] = []

    try:
        files = changed_files()
        diff = diff_text()
    except Exception as exc:  # pragma: no cover - defensive CLI boundary
        print(json.dumps({"status": "error", "message": str(exc)}, ensure_ascii=False))
        return 2

    for file_name in files:
        normalized = file_name.replace("\\", "/")
        for pattern in EXCLUDED_PATTERNS:
            if pattern.search(normalized):
                findings.append(
                    {
                        "severity": "red",
                        "type": "excluded-file",
                        "file": file_name,
                        "message": "Excluded or sensitive file appears in git changes.",
                    }
                )
                break

    for line_number, line in enumerate(diff.splitlines(), start=1):
        if not line.startswith("+") or line.startswith("+++"):
            continue
        for pattern in SECRET_PATTERNS:
            if pattern.search(line):
                findings.append(
                    {
                        "severity": "red",
                        "type": "possible-secret",
                        "file": "",
                        "message": f"Possible secret in added diff line {line_number}.",
                    }
                )
                break

    # Untracked file bodies do not occur in git diff. Scan them explicitly.
    try:
        for name in run_git(["ls-files", "--others", "--exclude-standard", "-z"]).split("\0"):
            if not name:
                continue
            path = Path(name)
            content = os.readlink(path) if path.is_symlink() else path.read_bytes().decode("utf-8", errors="replace")
            if any(pattern.search(content) for pattern in SECRET_PATTERNS):
                findings.append({"severity": "red", "type": "possible-secret", "file": name,
                                 "message": "Possible secret in untracked file."})
    except OSError as exc:
        print(json.dumps({"status": "error", "message": str(exc)}))
        return 2

    status = "red" if any(item["severity"] == "red" for item in findings) else "green"
    print(
        json.dumps(
            {
                "status": status,
                "changed_files": files,
                "findings": findings,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 1 if status == "red" else 0


if __name__ == "__main__":
    raise SystemExit(main())
