"""Commit checks: commit-msg rules, identities, +0000 offsets, pre-push and CI ranges.

Each test builds a throwaway repository in tmp_path with global/system git config
disabled, so the developer's own git settings and hooks never take part.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from conftest import git_commit as commit

from sepsiscope.audit.denylist import DENYLIST_FILE, load_allowed_author_names, load_denylist
from sepsiscope.audit.gitchecks import (
    ZERO_SHA,
    check_commit,
    check_format,
    check_message,
    outgoing_rev_args,
    read_commits,
)
from sepsiscope.audit.hooks import main as hooks_main

BOT = "49699333+dependabot[bot]@users.noreply.github.com"
FOREIGN = "zq" + "@" + "mail.example-domain.net"


@pytest.fixture
def repo(git_repo: Path) -> Path:
    return git_repo


# --- commit messages -----------------------------------------------------------------


@pytest.mark.parametrize(
    "message",
    [
        "feat(audit): add a check",
        "docs: mention Claude Code in the AI-assistance notes",  # subject, not a trailer
        "fix: thing\n\nBody text.\n# Please enter the commit message (git comment)",
        f"build(deps): bump x\n\nCo-authored-by: dependabot[bot] <{BOT}>",
        "build(deps): bump x\n\nSigned-off-by: dependabot[bot] <" + "support" + "@github.com>",
    ],
)
def test_clean_messages(message: str) -> None:
    assert check_message(message) == []


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("feat: x\n\nCo-Authored-By: Someone <a" + "@example.com>", "Co-Authored-By"),
        ("feat: x\n\nco-authored-by: AI <noreply" + "@anthropic.com>", "Co-Authored-By"),
        ("feat: x\n\nClaude-Session: abc123", "AI tool trailer"),
        ("feat: x\n\nAssisted-by: ChatGPT", "AI tool trailer"),
        ("feat: x\n\nGenerated with Claude Code", "'generated with' AI line"),
        ("feat: x\n\nsee https://claude" + ".ai/chat/abc", "chat session URL"),
        (f"feat: x\n\nmail {FOREIGN}", "email address not allowed: z****@"),
        ("feat: wait for the Student " + "Pack", "account-tier wording"),
    ],
)
def test_blocked_messages(message: str, expected: str) -> None:
    problems = check_message(message)
    assert any(expected in p for p in problems), problems


def test_message_denylist_is_masked() -> None:
    problems = check_message("fix: typo\n\nThanks Zorblax", ("Zorblax",))
    assert problems == ["message line 3: personal value from the local denylist (Z****)"]


# --- identities and offsets ----------------------------------------------------------


def test_utc_commit_is_clean(repo: Path) -> None:
    commit("feat: one")
    (c,) = read_commits(repo, ["HEAD"])
    assert (c.author_offset, c.committer_offset) == ("+0000", "+0000")
    assert c.message.strip() == "feat: one"
    assert check_commit(c) == []


def test_local_offset_is_flagged_and_masked(repo: Path) -> None:
    commit("feat: one", tz="ABC-1")  # POSIX TZ "ABC-1" = UTC+01:00
    (c,) = read_commits(repo, ["HEAD"])
    assert c.author_offset == "+0100"
    assert check_commit(c) == [
        "author offset +0*** is not +0000",
        "committer offset +0*** is not +0000",
    ]


def test_foreign_identity_is_flagged_and_masked(repo: Path) -> None:
    commit("feat: one", email=FOREIGN)
    (c,) = read_commits(repo, ["HEAD"])
    problems = check_commit(c)
    assert "author email not allowed: z****@mail.example-domain.net" in problems
    assert "committer email not allowed: z****@mail.example-domain.net" in problems


def test_bot_commits_are_exempt_from_the_offset_rule(repo: Path) -> None:
    commit("build(deps): bump", tz="ABC-1", email=BOT, committer="noreply" + "@github.com")
    (c,) = read_commits(repo, ["HEAD"])
    assert check_commit(c) == []


def test_author_names_with_personal_values(repo: Path) -> None:
    commit("feat: a", name="Zq Fakename")
    commit("feat: b", name="Zq")
    commit("feat: c", name="Maintainer")
    c_plain, c_short, c_full = read_commits(repo, ["HEAD"])  # newest first
    deny = ("Zq", "Fakename")
    # Without a local denylist (CI) names are not checked.
    assert check_commit(c_full) == []
    # The full name fails even when the short name is allowed; masked in the message.
    assert check_commit(c_full, deny, ("Zq",)) == [
        "author name contains a personal value (Z****)",
        "author name contains a personal value (F****)",
        "committer name contains a personal value (Z****)",
        "committer name contains a personal value (F****)",
    ]
    # Exactly the allowed name passes; it is not allowed unless declared.
    assert check_commit(c_short, deny, ("Zq",)) == []
    assert check_commit(c_short, deny) != []
    assert check_commit(c_plain, deny) == []


def test_allowed_author_name_line_is_not_a_denied_value(tmp_path: Path) -> None:
    (tmp_path / DENYLIST_FILE).write_text("# local\nZq\nallow-author-name: Zq  # metadata\n")
    assert load_denylist(tmp_path) == ("Zq",)
    assert load_allowed_author_names(tmp_path) == ("Zq",)
    assert load_allowed_author_names(tmp_path / "missing") == ()


def test_outgoing_rev_args() -> None:
    assert outgoing_rev_args("a" * 40, "b" * 40) == [f"{'a' * 40}..{'b' * 40}"]
    assert outgoing_rev_args(ZERO_SHA, "b" * 40) == ["b" * 40, "--not", "--remotes"]
    assert outgoing_rev_args("", "b") == ["b", "--not", "--remotes"]
    # Unknown old tip (force-push after a rewrite): check everything reachable from `to`.
    assert outgoing_rev_args("a" * 40, "b" * 40, from_known=False) == ["b" * 40]


# --- hook entry points ---------------------------------------------------------------


def test_commit_msg_hook(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    good = repo / "good.txt"
    good.write_text("feat: fine\n")
    bad = repo / "bad.txt"
    bad.write_text("feat: x\n\nCo-Authored-By: AI <a" + "@example.com>\n")
    assert hooks_main(["commit-msg", str(good)]) == 0
    assert hooks_main(["commit-msg", str(bad)]) == 1
    assert "commit blocked" in capsys.readouterr().out


def test_commit_msg_hook_uses_local_denylist(repo: Path) -> None:
    (repo / DENYLIST_FILE).write_text("Zorblax\n")
    msg = repo / "msg.txt"
    msg.write_text("fix: thanks zorblax\n")
    assert hooks_main(["commit-msg", str(msg)]) == 1


def test_pre_push_checks_only_outgoing_commits(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    old = commit("feat: legacy", tz="ABC-1")  # already pushed in this scenario
    new = commit("feat: new")
    monkeypatch.setenv("PRE_COMMIT_FROM_REF", old)
    monkeypatch.setenv("PRE_COMMIT_TO_REF", new)
    assert hooks_main(["pre-push"]) == 0
    assert "1 commit(s) checked, all clean" in capsys.readouterr().out

    bad = commit("feat: local time", tz="ABC-1")
    monkeypatch.setenv("PRE_COMMIT_TO_REF", bad)
    assert hooks_main(["pre-push"]) == 1
    out = capsys.readouterr().out
    assert f"{bad[:7]}: author offset +0*** is not +0000" in out
    assert "+0100" not in out


def test_pre_push_new_branch_and_delete(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    head = commit("feat: one", tz="ABC-1")
    monkeypatch.setenv("PRE_COMMIT_FROM_REF", ZERO_SHA)  # new branch: nothing on a remote
    monkeypatch.setenv("PRE_COMMIT_TO_REF", head)
    assert hooks_main(["pre-push"]) == 1
    monkeypatch.setenv("PRE_COMMIT_TO_REF", ZERO_SHA)  # branch deletion pushes no commits
    assert hooks_main(["pre-push"]) == 0


def test_ci_commits_subcommand(repo: Path) -> None:
    base = commit("feat: base", tz="ABC-1")
    head = commit("feat: next\n\nCo-Authored-By: AI <a" + "@example.com>")
    assert hooks_main(["commits", "--from", base, "--to", base]) == 0
    assert hooks_main(["commits", "--from", base, "--to", head]) == 1


def test_ci_commits_unknown_from_checks_all(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    bad = commit("feat: local time", tz="ABC-1")
    head = commit("feat: clean")
    unknown = "f" * 40  # the old tip after a history rewrite is not in the checkout
    assert hooks_main(["commits", "--from", unknown, "--to", head]) == 1
    assert f"{bad[:7]}: author offset" in capsys.readouterr().out


# --- commit format (Conventional Commits) --------------------------------------------


@pytest.mark.parametrize(
    "message",
    [
        "feat(audit): add a check",
        "fix: thing\n\nBody.",
        "docs(adr)!: breaking wording",
        "# git comment first\nci: pin actions",
        "Merge branch 'x'",
    ],
)
def test_format_ok(message: str) -> None:
    assert check_format(message) == []


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("Add a check", "Conventional Commits"),
        ("feature: add a check", "Conventional Commits"),
        ("feat(Audit): add a check", "Conventional Commits"),
        ("feat:missing space", "Conventional Commits"),
        ("feat: " + "x" * 70, "76 characters (max 72)"),
    ],
)
def test_format_problems(message: str, expected: str) -> None:
    assert any(expected in p for p in check_format(message))


def test_commit_msg_hook_checks_format(repo: Path) -> None:
    msg = repo / "msg.txt"
    msg.write_text("updated stuff\n")
    assert hooks_main(["commit-msg", str(msg)]) == 1


def test_range_format_only_for_new_human_commits(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    base = commit("feat: base")
    old = commit("old style subject", date="2026-11-01T10:00:00+0000")
    bot = commit("bump the python group across 1 directory", email=BOT)
    assert hooks_main(["commits", "--from", base, "--to", bot]) == 0
    new = commit("new style subject", date="2026-12-02T10:00:00+0000")
    assert hooks_main(["commits", "--from", bot, "--to", new]) == 1
    out = capsys.readouterr().out
    assert f"{new[:7]}: subject is not" in out
    assert old[:7] not in out
