#!/usr/bin/env python3
"""Fault-injection test for check-memory.py. Each case builds a fresh sample repo, breaks one thing, and
asserts the check reports it (and reports nothing else unexpected).

Usage:  python3 check-tests/test_check.py      (needs git; builds its repos in a temporary folder)"""
import os
import subprocess
import tempfile
import sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECK = HERE.parent / "scripts" / "check-memory.py"
WORK = Path(tempfile.mkdtemp(prefix="check-memory-cases-"))
TODAY = date.today()
D = lambda n: (TODAY - timedelta(days=n)).isoformat()
results = []


def build(name):
    repo = WORK / name
    subprocess.run([sys.executable, str(HERE / "make_sample.py"), str(repo)], check=True, capture_output=True)
    return repo


def git(repo, *args, author="Mae"):
    env = dict(os.environ, GIT_AUTHOR_NAME=author, GIT_AUTHOR_EMAIL="a@example.com",
               GIT_COMMITTER_NAME=author, GIT_COMMITTER_EMAIL="a@example.com")
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True, env=env).stdout


def commit(repo, msg="change"):
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", msg)


def put(repo, path, text):
    p = repo / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def append(repo, path, text):
    put(repo, path, (repo / path).read_text() + text)


def run(repo, cwd=None, arg=True):
    cmd = [sys.executable, str(CHECK)] + ([str(repo)] if arg else [])
    done = subprocess.run(cmd, cwd=cwd or repo, capture_output=True, text=True)
    return done.returncode, done.stdout + done.stderr


def case(name, expect, fails=0, warns=0, setup=None, exit_code=None, absent=()):
    repo = build(name)
    if setup:
        setup(repo)
    code, out = run(repo)
    problems = []
    for needle in ([expect] if isinstance(expect, str) else expect):
        if needle not in out:
            problems.append(f"missing: {needle!r}")
    for needle in absent:
        if needle in out:
            problems.append(f"unexpected: {needle!r}")
    n_fail = sum(1 for l in out.splitlines() if l.startswith("FAIL  "))
    n_warn = sum(1 for l in out.splitlines() if l.startswith("WARN  "))
    if (n_fail, n_warn) != (fails, warns):
        problems.append(f"counts: {n_fail} fail / {n_warn} warn, expected {fails} / {warns}")
    want = (1 if fails else 0) if exit_code is None else exit_code
    if code != want:
        problems.append(f"exit {code}, expected {want}")
    if "Traceback" in out:
        problems.append("crashed")
    results.append((name, problems, out))


# ---- FAIL cases
case("clean", "check-memory: 0 failed, 0 warning(s).")
case("broken-path", "memory-bank/notes.md: `src/missing.py` doesn't exist", fails=1,
     setup=lambda r: append(r, "memory-bank/notes.md", "- See `src/missing.py`.\n"))
case("broken-import", "AGENTS.md: `memory-bank/gone.md` doesn't exist", fails=1,
     setup=lambda r: append(r, "AGENTS.md", "\nAlso read @memory-bank/gone.md first.\n"))
case("not-in-map", "memory-bank/extra.md isn't in the index", fails=1,
     setup=lambda r: put(r, "memory-bank/extra.md", "# Extra\n"))
case("folder-not-in-map", "memory-bank/archive/ isn't in the index", fails=1,
     setup=lambda r: put(r, "memory-bank/archive/old.md", "# Old\n"))
case("over-budget", "memory-bank/context.md is 8", fails=1,
     setup=lambda r: append(r, "memory-bank/context.md", "\n".join(["word " * 12] * 60) + "\n"))
case("long-line", "memory-bank/notes.md: line 22 is over 200 characters", fails=1,
     setup=lambda r: append(r, "memory-bank/notes.md", "- " + "long " * 50 + "\n"))
case("bad-log-name", "memory-bank/log/add-thing.md: name a log entry", fails=1,
     setup=lambda r: put(r, "memory-bank/log/add-thing.md", "# Added a thing\n"))
case("numbered-decision", "memory-bank/decisions/0003-cache.md: name a decision for its topic", fails=1,
     setup=lambda r: put(r, "memory-bank/decisions/0003-cache.md", "# Cache\n\nStatus: active\n"))
case("bad-section", "memory-bank/notes.md: §9 isn't a section of docs/spec.md", fails=1,
     setup=lambda r: append(r, "memory-bank/notes.md", "- Refunds follow §9.\n"))
case("no-section-target", "uses § references, but memory-bank/README.md doesn't say", fails=1,
     setup=lambda r: put(r, "memory-bank/README.md", (r / "memory-bank/README.md").read_text()
                         .replace("Section references (§N) point to `docs/spec.md`.\n", "")))


def nested_no_claude(r):
    put(r, "src/worker/AGENTS.md", "# Rules for src/worker/\n\n- Jobs are idempotent. (advisory)\n")
    append(r, "memory-bank/README.md", "")
    text = (r / "memory-bank/README.md").read_text().replace(
        "| `src/api/AGENTS.md` |", "| `src/worker/AGENTS.md` | Rules for the worker | There | Rarely | 300 |\n| `src/api/AGENTS.md` |")
    put(r, "memory-bank/README.md", text)


case("nested-no-claude", "src/worker/AGENTS.md has no CLAUDE.md beside it", fails=1, setup=nested_no_claude)
case("nested-unmapped", "src/api/v2/AGENTS.md isn't in the index", fails=1,
     setup=lambda r: (put(r, "src/api/v2/AGENTS.md", "# v2\n"), put(r, "src/api/v2/CLAUDE.md", "@AGENTS.md\n")))
case("root-no-claude", "AGENTS.md has no CLAUDE.md beside it", fails=1,
     setup=lambda r: (r / "CLAUDE.md").unlink())
case("claude-symlink", "check-memory: 0 failed, 0 warning(s).",
     setup=lambda r: ((r / "CLAUDE.md").unlink(), os.symlink("AGENTS.md", r / "CLAUDE.md")))
case("nested-over-budget", "src/api/AGENTS.md is 635 words (budget 300)", fails=1,
     setup=lambda r: append(r, "src/api/AGENTS.md", "\n".join(["- word " * 10] * 31) + "\n"))
case("missing-singleton", "FAIL  missing: memory-bank/status.md", fails=1,
     setup=lambda r: (r / "memory-bank/status.md").unlink())

# ---- WARN cases
case("work-on-default", "memory-bank/work/old-thing.md is on the default branch", warns=1,
     setup=lambda r: put(r, "memory-bank/work/old-thing.md", "# Old thing\n"))


def other_work(r):
    git(r, "checkout", "-q", "fix/login")
    put(r, "memory-bank/work/feature-payments.md", "# Payments\n")


case("work-other-branch", "memory-bank/work/feature-payments.md is named for another branch", warns=2,
     setup=other_work)
case("status-undated", 'memory-bank/status.md: 1 item(s) with no (YYYY-MM-DD) date: "Seat maps render"', warns=1,
     setup=lambda r: put(r, "memory-bank/status.md", (r / "memory-bank/status.md").read_text()
                         .replace("## Next", "- Seat maps render\n\n## Next")))
case("status-old", "memory-bank/status.md: 1 item(s) not verified in 14 days", warns=1,
     setup=lambda r: put(r, "memory-bank/status.md", (r / "memory-bank/status.md").read_text()
                         .replace("## Next", f"- Seat maps render ({D(30)})\n\n## Next")))
case("status-no-section", "memory-bank/status.md has no 'Open questions' section", warns=1,
     setup=lambda r: put(r, "memory-bank/status.md", (r / "memory-bank/status.md").read_text()
                         .split("## Open questions")[0]))


def unlogged(r):
    put(r, "src/app.py", "print('changed')\n")
    commit(r, "Quick fix straight to main")
    put(r, "memory-bank/notes.md", (r / "memory-bank/notes.md").read_text() + "- Another gotcha.\n")
    commit(r, "Bank only")


case("unlogged-landing", ["1 change(s) landed on main with no log entry", "Quick fix straight to main"], warns=1,
     setup=unlogged, absent=["Bank only"])


def logged(r):
    put(r, "src/app.py", "print('changed')\n")
    put(r, "memory-bank/log/" + D(0) + "-1000-quick-fix.md", "# Quick fix\n")
    commit(r, "Quick fix with a log entry")


case("logged-landing", "check-memory: 0 failed, 0 warning(s).", setup=logged)


def many_logs(r):
    for i in range(12):
        put(r, f"memory-bank/log/{D(40 + i)}-0900-entry-{i}.md", f"# Entry {i}\n")


case("many-logs-allowed", ["Log entries (14)", "check-memory: 0 failed, 0 warning(s)."], setup=many_logs)
case("near-budget", "memory-bank/status.md is at 8", warns=1,
     setup=lambda r: append(r, "memory-bank/status.md", "- " + "\n  ".join(["word " * 10] * 35) + f"({D(1)})\n"))


def grown(r):
    append(r, "memory-bank/notes.md", "\n".join(["- " + "word " * 10] * 58) + "\n")   # ~645 words
    commit(r, "Notes grow\n\nwith memory-bank/log/")
    put(r, "memory-bank/log/" + D(0) + "-1100-notes.md", "# Notes grew\n")
    commit(r, "log")
    append(r, "memory-bank/notes.md", "\n".join(["- " + "word " * 10] * 18) + "\n")   # ~825 words


case("grown", "memory-bank/notes.md has grown from", warns=1, setup=grown)
case("decision-over-ceiling", "memory-bank/decisions/storage-format.md is 6", warns=1,
     setup=lambda r: append(r, "memory-bank/decisions/storage-format.md", "\n".join(["word " * 10] * 60) + "\n"))
case("agents-no-start", "AGENTS.md doesn't name memory-bank/status.md", warns=1,
     setup=lambda r: put(r, "AGENTS.md", (r / "AGENTS.md").read_text().replace("   - @memory-bank/status.md\n", "")))
case("rule-no-enforcement", "1 hard rule(s) don't say what enforces them", warns=1,
     setup=lambda r: put(r, "AGENTS.md", (r / "AGENTS.md").read_text().replace(" (advisory)", "")))
case("eight-rules-allowed", "check-memory: 0 failed, 0 warning(s).",
     setup=lambda r: put(r, "AGENTS.md", (r / "AGENTS.md").read_text().replace(
         "Details and reasons", "".join(f"- Rule {i}. (advisory)\n" for i in range(6)) + "\nDetails and reasons")))

# ---- things that must not be reported
case("skips", "check-memory: 0 failed, 0 warning(s).",
     setup=lambda r: append(r, "memory-bank/notes.md",
                            "- Logs are on `prod:/var/log/seatmap.log`, see `https://example.com/a.md`,\n"
                            "  `tests/*.py`, `saves/<date>.json`, `build/cache/x.json`, `--config.toml`,\n"
                            "  `/etc/seatmap.yml`, `~/notes.md`, `pytest -q`, `legacy/old-notes.md`,\n"
                            "  `memory-bank/work/some-branch.md` and email a@example.com.\n"
                            "```\ncat nothing/here.md\n```\n"))
case("fragment", "check-memory: 0 failed, 0 warning(s).",
     setup=lambda r: append(r, "memory-bank/notes.md", "- See `docs/spec.md#2-storage` and `notes.md`.\n"))

def squash(r):
    git(r, "checkout", "-q", "fix/login")
    (r / "memory-bank/work/fix-login.md").unlink()
    put(r, "memory-bank/log/" + D(0) + "-1200-fix-login.md", "# Login loop fixed\n")
    commit(r, "Ready to merge")
    git(r, "checkout", "-q", "main")
    git(r, "merge", "-q", "--squash", "fix/login")
    commit(r, "Fix login (squashed)")


case("squash-merged-branch", ["In flight (1 branch", "check-memory: 0 failed, 0 warning(s)."], setup=squash,
     absent=["fix/login"])

# ---- repo shapes
repo = build("no-arg")
code, out = run(repo, arg=False)                       # ROOT taken from the script's own location
repo_script = subprocess.run([sys.executable, "scripts/check-memory.py"], cwd=repo, capture_output=True, text=True)
results.append(("root-from-script-location",
                [] if "0 failed, 0 warning(s)" in repo_script.stdout else ["did not pass"], repo_script.stdout))
sub = subprocess.run([sys.executable, "../scripts/check-memory.py"], cwd=repo / "src", capture_output=True, text=True)
results.append(("run-from-subfolder", [] if "0 failed, 0 warning(s)" in sub.stdout else ["did not pass"], sub.stdout))

repo = build("detached")
git(repo, "checkout", "-q", "--detach", "feature/export-csv")
code, out = run(repo)
results.append(("detached-head", (["crashed"] if "Traceback" in out else []) +
                ([] if "In flight (2" in out else ["no in-flight list"]), out))

src = build("origin")
clone = WORK / "clone"
subprocess.run(["rm", "-rf", str(clone)])
subprocess.run(["git", "clone", "-q", str(src), str(clone)], check=True, capture_output=True)
code, out = run(clone)
results.append(("clone-remote-branches-only",
                [] if ("In flight (2" in out and "Dana" in out and "0 failed, 0 warning(s)" in out)
                else ["remote branches not listed"], out))

shallow = WORK / "shallow"
subprocess.run(["rm", "-rf", str(shallow)])
subprocess.run(["git", "clone", "-q", "--depth", "1", f"file://{src}", str(shallow)], check=True, capture_output=True)
code, out = run(shallow)
results.append(("shallow-clone", [] if ("shallow" in out and "Traceback" not in out) else ["no shallow note"], out))

nogit = build("nogit")
subprocess.run(["rm", "-rf", str(nogit / ".git")])
code, out = run(nogit)
results.append(("not-a-git-repo", [] if ("Not a git repository" in out and code == 0 and "Traceback" not in out)
                else ["bad"], out))

bad = 0
for name, problems, out in results:
    print(("ok    " if not problems else "FAILED ") + name + ("" if not problems else ": " + "; ".join(problems)))
    if problems:
        bad += 1
        print("    | " + out.replace("\n", "\n    | "))
print(f"{len(results) - bad}/{len(results)} cases pass")
sys.exit(1 if bad else 0)
