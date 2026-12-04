"""The CI privacy step for pull-request text: which text reaches the guard.

The step's own shell script is taken from ci.yml and run with the guard call replaced by
``cat``, so the test checks the real script, not a copy of its logic.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
STEP = "Privacy guard (PR title, body and branch name)"
GUARD = "uv run --frozen python scripts/privacy_guard.py pr-text.txt"
BASH = shutil.which("bash") or "bash"


def _python_steps() -> list[dict[str, Any]]:
    workflow = yaml.safe_load((ROOT / ".github" / "workflows" / "ci.yml").read_text())
    steps: list[dict[str, Any]] = workflow["jobs"]["python"]["steps"]
    return steps


def _pr_text_seen_by_guard(tmp_path: Path, author: str) -> str:
    step = next(s for s in _python_steps() if s.get("name") == STEP)
    script: str = step["run"]
    assert GUARD in script
    env = {
        "PATH": "/usr/bin:/bin",
        "PR_AUTHOR": author,
        "PR_BRANCH": "branch-x",
        "PR_TITLE": "title-x",
        "PR_BODY": "body-x",
    }
    r = subprocess.run(
        [BASH, "-c", script.replace(GUARD, "cat pr-text.txt")],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return r.stdout


@pytest.mark.parametrize("author", ["a-person", "dependabot"])
def test_people_have_branch_title_and_body_checked(tmp_path: Path, author: str) -> None:
    seen = _pr_text_seen_by_guard(tmp_path, author)
    assert "branch-x" in seen and "title-x" in seen and "body-x" in seen


def test_dependabot_has_branch_and_title_checked_but_not_body(tmp_path: Path) -> None:
    seen = _pr_text_seen_by_guard(tmp_path, "dependabot[bot]")
    assert "branch-x" in seen and "title-x" in seen
    assert "body-x" not in seen


def test_python_job_checks_out_the_pull_request_head() -> None:
    checkout = next(s for s in _python_steps() if str(s.get("uses", "")).startswith("actions/"))
    assert checkout["with"]["ref"] == "${{ github.event.pull_request.head.sha || github.sha }}"
    assert checkout["with"]["fetch-depth"] == 0
    assert checkout["with"]["persist-credentials"] is False
