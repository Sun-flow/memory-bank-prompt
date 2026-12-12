#!/usr/bin/env python3
"""Tests for check-memory.py: a clean sample bank passes, and each injected fault is reported.

Usage: python3 test_check.py   (needs Python 3 and git; builds throwaway repos in a temp folder)
"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

CHECK = Path(__file__).resolve().parent / "check-memory.py"
UTC_TODAY = datetime.now(timezone.utc).date()
TODAY = UTC_TODAY.isoformat()
OLD = (UTC_TODAY - timedelta(days=40)).isoformat()

FILES = {
    "AGENTS.md": """# Sample

A sample CLI that counts words, for people who test this check.

Read these three files in full before acting:

@memory-bank/context.md
@memory-bank/status.md
@memory-bank/notes.md

`memory-bank/README.md` explains the bank and its rules.

## Hard rules

- Never publish a release; the maintainer does. No tool enforces this.
""",
    "CLAUDE.md": "@AGENTS.md\n",
    "src/app.py": "print('hi')\n",
    "memory-bank/README.md": """# Memory bank

Run `python3 scripts/check-memory.py` at the start of every session.

| Path | Holds | Limit |
|---|---|---|
| `AGENTS.md` | Entry point | 700 words |
| `memory-bank/README.md` | This manual | 1,500 words |
| `memory-bank/context.md` | Orientation | 700 words |
| `memory-bank/status.md` | State | 500 words |
| `memory-bank/notes.md` | Notes | 1,200 words |
| `memory-bank/log/` | Merged work | 200 words |
| `memory-bank/decisions/` | Decisions | 600 words |
| `memory-bank/work/` | Work in flight | 300 words |
""",
    "memory-bank/context.md": """# Context

The app lives in `src/app.py`. Work merges into `main` by pull request.
""",
    "memory-bank/status.md": f"""# Status

- The app prints a greeting. (`python3 src/app.py`) ({TODAY})
""",
    "memory-bank/notes.md": f"""# Notes

- Prefer small pull requests. ({TODAY})
""",
    f"memory-bank/log/2026-01-01-0000-bank-created.md": "# Bank created\n\nMentions `src/gone.py`, now removed.\n",
    "memory-bank/decisions/use-python.md": "# Use Python\n\nStatus: active\n",
    "scripts/check-memory.py": None,  # copied from CHECK
}


def run(cwd, *args):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True).stdout


class Bank:
    """A repo with a clean bank, pushed to a bare remote as its default branch (main unless given)."""

    def __init__(self, remote=True, branch="main", set_head=True, history=False):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "repo"
        self.root.mkdir()
        run(self.root, "git", "init", "-q", "-b", branch)
        run(self.root, "git", "config", "user.email", "t@example.com")
        run(self.root, "git", "config", "user.name", "Tester")
        if history:  # an earlier bank with no log folder, then work merged before the first log entry
            self.write("memory-bank/README.md", "# Old bank\n")
            self.commit("earlier bank")
            self.write("src/old.txt", "before the bank\n")
            self.commit("work before the bank")
        for rel, text in FILES.items():
            self.write(rel, text if text is not None else CHECK.read_text())
        self.commit("bank")
        if remote:
            run(self.tmp, "git", "init", "-q", "--bare", "-b", branch, "remote.git")
            run(self.root, "git", "remote", "add", "origin", str(self.tmp / "remote.git"))
            run(self.root, "git", "push", "-q", "-u", "origin", branch)
            if set_head:
                run(self.root, "git", "remote", "set-head", "origin", branch)

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def commit(self, message):
        run(self.root, "git", "add", "-A")
        run(self.root, "git", "commit", "-q", "-m", message)

    def check(self):
        out = subprocess.run([sys.executable, str(self.root / "scripts/check-memory.py")], cwd=self.root,
                             capture_output=True, text=True)
        return out.returncode, out.stdout

    def close(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.bank = Bank()

    def tearDown(self):
        self.bank.close()

    def assertFails(self, needle):
        code, out = self.bank.check()
        self.assertEqual(code, 1, out)
        self.assertIn(needle, out)

    def assertWarns(self, needle):
        code, out = self.bank.check()
        self.assertIn("WARN", out)
        self.assertIn(needle, out)
        return code, out

    # ---- clean
    def test_clean_bank_passes(self):
        code, out = self.bank.check()
        self.assertEqual(code, 0, out)
        self.assertNotIn("FAIL", out)
        self.assertNotIn("WARN", out)
        self.assertIn("Default branch: origin/main", out)
        self.assertIn("use-python.md: Use Python", out)

    def test_no_remote_still_works(self):
        local = Bank(remote=False)
        try:
            code, out = local.check()
            self.assertEqual(code, 0, out)
            self.assertIn("Default branch: main", out)
        finally:
            local.close()

    # ---- fails
    def test_missing_required_file(self):
        (self.bank.root / "memory-bank/notes.md").unlink()
        self.assertFails("Missing: memory-bank/notes.md")

    def test_agents_without_claude(self):
        self.bank.write("src/AGENTS.md", "# src\n\nKeep functions pure.\n")
        self.bank.write("memory-bank/README.md", FILES["memory-bank/README.md"] + "| `src/AGENTS.md` | x | 300 words |\n")
        self.assertFails("src/AGENTS.md has no CLAUDE.md")

    def test_dangling_path(self):
        self.bank.write("memory-bank/notes.md", FILES["memory-bank/notes.md"] + "- See `src/missing.py`. ({})\n".format(TODAY))
        self.assertFails("`src/missing.py` doesn't exist")

    def test_paths_that_are_not_tested(self):
        extra = ("- Branch `origin/main`, pattern `saves/<date>.json`, command `python3 src/app.py`, "
                 "site `github.com/a/b`, version `v1.2`, gone src/old.py. ({})\n").format(TODAY)
        self.bank.write("memory-bank/notes.md", FILES["memory-bank/notes.md"] + extra)
        code, out = self.bank.check()
        self.assertEqual(code, 0, out)

    def test_log_entries_exempt_from_paths(self):
        code, out = self.bank.check()
        self.assertNotIn("gone.py", out)

    def test_missing_from_index(self):
        self.bank.write("memory-bank/README.md", FILES["memory-bank/README.md"].replace(
            "| `memory-bank/context.md` | Orientation | 700 words |\n", ""))
        self.assertFails("Not in the index in memory-bank/README.md: memory-bank/context.md")

    def test_index_accepts_short_paths(self):
        self.bank.write("memory-bank/README.md", FILES["memory-bank/README.md"].replace(
            "`memory-bank/context.md`", "`context.md`").replace("`memory-bank/log/`", "`log/`"))
        code, out = self.bank.check()
        self.assertEqual(code, 0, out)

    def test_extra_bank_file_needs_index_row(self):
        self.bank.write("memory-bank/glossary.md", "# Glossary\n")
        self.assertFails("memory-bank/glossary.md")

    def test_always_read_over_limit(self):
        self.bank.write("AGENTS.md", FILES["AGENTS.md"] + ("word " * 720) + "\n")
        self.assertFails("AGENTS.md is")

    def test_index_limit_overrides_default(self):
        self.bank.write("AGENTS.md", FILES["AGENTS.md"] + "\n".join(["word " * 10] * 75) + "\n")
        self.bank.write("memory-bank/README.md", FILES["memory-bank/README.md"].replace(
            "| `AGENTS.md` | Entry point | 700 words |", "| `AGENTS.md` | Entry point | 1,000 words |"))
        code, out = self.bank.check()
        self.assertEqual(code, 0, out)

    def test_long_line_fails_but_table_row_does_not(self):
        self.bank.write("memory-bank/README.md", FILES["memory-bank/README.md"] + "| `src/` | " + "x " * 150 + "|\n")
        code, out = self.bank.check()
        self.assertEqual(code, 0, out)
        self.bank.write("memory-bank/context.md", FILES["memory-bank/context.md"] + "y" * 210 + "\n")
        self.assertFails("memory-bank/context.md:4 is 210 characters")

    def test_misnamed_entries(self):
        self.bank.write("memory-bank/log/today.md", "# x\n")
        self.bank.write("memory-bank/decisions/0001-use-git.md", "# x\n")
        self.bank.write("memory-bank/work/claude/fix.md", "# x\n")
        code, out = self.bank.check()
        self.assertEqual(code, 1)
        self.assertIn("log/today.md is misnamed", out)
        self.assertIn("0001-use-git.md is misnamed", out)
        self.assertIn("work/claude/ is a folder", out)

    # ---- warns
    def test_on_demand_over_limit_only_warns(self):
        self.bank.write("memory-bank/decisions/big.md", "# Big\n\n" + "\n".join(["word " * 10] * 70) + "\n")
        code, out = self.assertWarns("memory-bank/decisions/ has 1 over its limit of 600 words per entry")
        self.assertIn("big.md (", out)
        self.assertEqual(code, 0, out)

    def test_near_limit_warns(self):
        self.bank.write("memory-bank/status.md", FILES["memory-bank/status.md"] + "\n".join(["word " * 10] * 42) + "\n")
        self.assertWarns("memory-bank/status.md is")

    def test_undated_status_item(self):
        self.bank.write("memory-bank/status.md", FILES["memory-bank/status.md"] + "- Tests pass.\n")
        self.assertWarns("undated item")

    def test_old_status_item_after_default_moved(self):
        self.bank.write("memory-bank/status.md", f"# Status\n\n- Old fact. ({OLD})\n")
        self.bank.commit("old status")
        run(self.bank.root, "git", "push", "-q", "origin", "main")
        self.assertWarns("Old fact.")

    def test_continuation_line_carries_date(self):
        self.bank.write("memory-bank/status.md", f"# Status\n\n- A long item that wraps\n  onto a second line. ({TODAY})\n")
        code, out = self.bank.check()
        self.assertNotIn("undated", out)

    def test_work_file_on_default_branch(self):
        self.bank.write("memory-bank/work/fix-x.md", "Fix x\n")
        self.bank.commit("oops")
        run(self.bank.root, "git", "push", "-q", "origin", "main")
        self.assertWarns("work/fix-x.md is on the default branch")

    def test_merged_work_without_log_entry(self):
        self.bank.write("src/app.py", "print('hello')\n")
        self.bank.commit("change greeting")
        run(self.bank.root, "git", "push", "-q", "origin", "main")
        self.assertWarns("Merged with no log entry")

    # ---- lists and in-flight
    def test_in_flight_listing_and_overlap(self):
        root = self.bank.root
        run(root, "git", "checkout", "-q", "-b", "claude/add-flag")
        self.bank.write("memory-bank/work/claude-add-flag.md", "# Add a --loud flag\n\nState: started.\n")
        self.bank.write("src/app.py", "print('HI')\n")
        self.bank.write("memory-bank/decisions/flags.md", "# Flags\n")
        self.bank.commit("claim")
        run(root, "git", "push", "-q", "-u", "origin", "claude/add-flag")
        run(root, "git", "checkout", "-q", "main")
        run(root, "git", "checkout", "-q", "-b", "other")
        self.bank.write("src/app.py", "print('other')\n")
        self.bank.commit("other change")
        run(root, "git", "checkout", "-q", "-b", "bare-branch", "main")
        self.bank.write("README.txt", "x\n")
        self.bank.commit("bare")
        run(root, "git", "checkout", "-q", "other")
        code, out = self.bank.check()
        self.assertIn("claude/add-flag: Add a --loud flag", out)
        self.assertIn("git show origin/claude/add-flag:memory-bank/work/claude-add-flag.md", out)
        self.assertIn("Unmerged branches with no work file", out)
        self.assertIn("bare-branch", out)
        self.assertIn("flags.md on claude/add-flag", out)
        self.assertIn("claude/add-flag also changes src/app.py", out)

    def test_merged_branch_not_in_flight(self):
        root = self.bank.root
        run(root, "git", "checkout", "-q", "-b", "done")
        self.bank.write("src/app.py", "print('done')\n")
        self.bank.write("memory-bank/log/2026-02-01-1200-done.md", "# Done\n")
        self.bank.commit("done")
        run(root, "git", "checkout", "-q", "main")
        run(root, "git", "merge", "-q", "--no-ff", "-m", "merge done", "done")
        run(root, "git", "push", "-q", "origin", "main")
        code, out = self.bank.check()
        self.assertEqual(code, 0, out)
        self.assertNotIn("done (", out)
        self.assertNotIn("Merged with no log entry", out)


    # ---- added in v5.4
    def test_index_row_without_limit_fails(self):
        self.bank.write("memory-bank/README.md", FILES["memory-bank/README.md"].replace(
            "| `memory-bank/notes.md` | Notes | 1,200 words |", "| `memory-bank/notes.md` | Notes | - |"))
        self.assertFails("No limit in the index for: memory-bank/notes.md")

    def test_directory_agents_needs_its_own_limit(self):
        self.bank.write("src/AGENTS.md", "# src\n\nKeep functions pure.\n")
        self.bank.write("src/CLAUDE.md", "@AGENTS.md\n")
        self.bank.write("memory-bank/README.md", FILES["memory-bank/README.md"] + "| `src/AGENTS.md` | Conventions | x |\n")
        self.assertFails("No limit in the index for: src/AGENTS.md")
        self.bank.write("memory-bank/README.md", FILES["memory-bank/README.md"] + "| `src/AGENTS.md` | Conventions | 250 words |\n")
        code, out = self.bank.check()
        self.assertEqual(code, 0, out)

    def test_limits_come_only_from_the_index(self):
        # 650 words in AGENTS.md: under the old built-in 700, but over a repo-set 400.
        self.bank.write("AGENTS.md", FILES["AGENTS.md"] + "\n".join(["word " * 10] * 62) + "\n")
        self.bank.write("memory-bank/README.md", FILES["memory-bank/README.md"].replace(
            "| `AGENTS.md` | Entry point | 700 words |", "| `AGENTS.md` | Entry point | 400 words |"))
        self.assertFails("over its limit of 400")

    def test_total_of_always_read_files_listed(self):
        code, out = self.bank.check()
        self.assertIn("Total read before acting:", out)
        self.assertIn("of 3100 words", out)

    def test_near_limit_named_in_warning(self):
        self.bank.write("memory-bank/status.md", FILES["memory-bank/status.md"] + "\n".join(["word " * 10] * 42) + "\n")
        self.assertWarns("near its limit")

    def test_history_before_first_log_entry_not_flagged(self):
        old = Bank(history=True)
        try:
            code, out = old.check()
            self.assertEqual(code, 0, out)
            self.assertNotIn("Merged with no log entry", out)
            old.write("src/app.py", "print('later')\n")
            old.commit("later change, no log entry")
            run(old.root, "git", "push", "-q", "origin", "main")
            code, out = old.check()
            self.assertIn("Merged with no log entry", out)
            self.assertIn("later change", out)
            self.assertNotIn("work before the bank", out)
        finally:
            old.close()

    def test_default_branch_asked_from_remote(self):
        cloud = Bank(branch="production", set_head=False)
        try:
            run(cloud.root, "git", "branch", "main")  # a decoy a guess would pick
            code, out = cloud.check()
            self.assertEqual(code, 0, out)
            self.assertIn("Default branch: origin/production (asked origin", out)
            self.assertNotIn("Can't determine", out)
        finally:
            cloud.close()

    def test_unreachable_remote_is_not_guessed(self):
        lost = Bank(set_head=False)
        try:
            shutil.rmtree(lost.tmp / "remote.git")
            code, out = lost.check()
            self.assertIn("Can't determine the default branch", out)
            self.assertNotIn("Default branch: origin/main", out)
        finally:
            lost.close()

    def test_slash_free_tokens_need_a_file_extension(self):
        self.bank.write("web/package.json", "{}\n")
        extra = ("- Markup follows `schema.org`; see `example.io` and `v1.2`; `package.json` lives in the web "
                 "folder. ({})\n").format(TODAY)
        self.bank.write("memory-bank/notes.md", FILES["memory-bank/notes.md"] + extra)
        code, out = self.bank.check()
        self.assertEqual(code, 0, out)
        self.bank.write("memory-bank/notes.md", FILES["memory-bank/notes.md"] + "- Run `missing.py`. ({})\n".format(TODAY))
        self.assertFails("`missing.py` doesn't exist")

    def test_branch_awaiting_merge_listed(self):
        root = self.bank.root
        run(root, "git", "checkout", "-q", "-b", "fix-greeting")
        self.bank.write("memory-bank/work/fix-greeting.md", "# Fix the greeting\n")
        self.bank.commit("claim")
        (root / "memory-bank/work/fix-greeting.md").unlink()
        self.bank.write("src/app.py", "print('hello there')\n")
        self.bank.write("memory-bank/log/2026-03-01-1200-fix-greeting.md", "# Fix the greeting\n")
        self.bank.commit("ready for review")
        run(root, "git", "checkout", "-q", "main")
        code, out = self.bank.check()
        self.assertIn("Awaiting merge", out)
        self.assertIn("fix-greeting: 2026-03-01-1200-fix-greeting.md", out)
        self.assertNotIn("Unmerged branches with no work file", out)

    # ---- added in v5.5
    def test_dated_decision_name_is_not_a_number(self):
        self.bank.write("memory-bank/decisions/2026-12-09-use-git.md", "# Use git\n")
        code, out = self.bank.check()
        self.assertEqual(code, 0, out)
        self.bank.write("memory-bank/decisions/2026-use-git.md", "# Use git\n")
        self.assertFails("2026-use-git.md is misnamed")

    def test_broken_markdown_link_fails(self):
        self.bank.write("memory-bank/notes.md", FILES["memory-bank/notes.md"]
                        + "- See [the app](../src/missing.py). ({})\n".format(TODAY))
        self.assertFails("memory-bank/notes.md:4: the link to ../src/missing.py leads nowhere")

    def test_markdown_links_that_pass_or_are_not_tested(self):
        self.bank.write("docs/My Spec.md", "# Spec\n")
        extra = ("- [App](../src/app.py#L1), [root form](/src/app.py), [spec](../docs/My%20Spec.md \"The spec\").\n"
                 "- [site](https://example.com/x), [mail](mailto:a@example.com), [here](#notes), "
                 "[work](work/some-branch.md), [pattern](saves/<date>.json). ({})\n").format(TODAY)
        self.bank.write("memory-bank/notes.md", FILES["memory-bank/notes.md"] + extra)
        code, out = self.bank.check()
        self.assertEqual(code, 0, out)

    def test_links_in_log_entries_are_exempt(self):
        self.bank.write("memory-bank/log/2026-02-01-0000-old.md", "# Old\n\nSee [gone](../../src/gone.py).\n")
        code, out = self.bank.check()
        self.assertEqual(code, 0, out)

    def test_entries_over_limit_give_one_warning_per_folder(self):
        for n in range(5):
            self.bank.write(f"memory-bank/log/2026-02-0{n + 1}-0000-big.md", "# Big\n\n" + "word\n" * (210 + n))
        code, out = self.bank.check()
        self.assertEqual(code, 0, out)
        self.assertEqual(out.count("WARN"), 1, out)
        self.assertIn("memory-bank/log/ has 5 over its limit of 200 words per entry", out)
        self.assertIn("2026-02-05-0000-big.md (216), 2026-02-04-0000-big.md (215), 2026-02-03-0000-big.md (214)", out)


if __name__ == "__main__":
    unittest.main(verbosity=1)
