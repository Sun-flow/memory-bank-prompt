"""Check the memory bank for drift.

Fails (exit 1) on: broken paths, memory files missing from the map, missing "Last updated" lines,
files over budget, too many log entries, and section references (§N) that don't exist.

Warns (exit 0) on stale state, which is the drift a path check can't see:
  - commits, including merges, made after memory-bank/ was last changed;
  - pull requests or branches that status.md lists under "In progress" but git shows as merged;
  - entries in decisions.md still marked "pending" on a pull request that has merged.

Usage: python3 scripts/check-memory.py

The script is the same in every repo. Anything repo-specific goes in memory-bank/check.json (optional):
  {
    "line_budgets":   {"decisions.md": 150},       # merged over the defaults below
    "planned_paths":  ["docs/archive/memory-bank-log.md"],  # paths named on purpose before they exist
    "living_docs":    ["docs/plan.md"],            # other maintained docs to check for paths and §N
    "log_max_entries": 15,
    "log_archive":    "docs/archive/memory-bank-log.md"
  }
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "memory-bank"
ENTRY_FILES = [ROOT / "AGENTS.md", ROOT / "CLAUDE.md"]

DEFAULTS = {
    "line_budgets": {"README.md": 120, "context.md": 100, "status.md": 80, "notes.md": 100, "decisions.md": 150},
    "planned_paths": [],
    "living_docs": [],
    "log_max_entries": 15,
    "log_archive": "docs/archive/memory-bank-log.md",
}

PATH_EXTENSIONS = (".md", ".py", ".js", ".ts", ".tsx", ".html", ".txt", ".json", ".yml", ".yaml",
                   ".toml", ".png", ".sh", ".css", ".ps1")
CODE_SPAN = re.compile(r"`([^`\s]+)`")
# memory-bank/README.md names the document that bare "§N" references point to, in a line like:
#   Section references (§N) point to `docs/spec.md`.
SECTION_TARGET = re.compile(r"Section references \(§N\) point to `([^`]+)`")
SECTION_REF = re.compile(r"§\s?(\d+)")
PR_REF = re.compile(r"PR #(\d+)")
BRANCH_REF = re.compile(r"branch `?([\w.\-]+/[\w./\-]+)`?")
MERGE_SUBJECT = re.compile(r"Merge pull request #(\d+) from [^/\s]+/(\S+)")


def load_config():
    config = json.loads(json.dumps(DEFAULTS))
    path = BANK / "check.json"
    if path.exists():
        custom = json.loads(path.read_text(encoding="utf-8"))
        config["line_budgets"].update(custom.pop("line_budgets", {}))
        config.update(custom)
    config["planned_paths"] = set(config["planned_paths"]) | {config["log_archive"]}
    return config


def git(*args):
    """Run git in the repo and return its output, or None if git or the repo isn't available."""
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def looks_like_path(token):
    if token.startswith(("http", "@", "-")) or "*" in token or "..." in token:
        return False
    if any(ch in token for ch in "<>{}[]"):
        return False  # a placeholder such as reservations/<date>.json
    return token.endswith("/") or token.lower().endswith(PATH_EXTENSIONS)


def path_exists(token, doc):
    token = token.split("#")[0]
    if any((base / token).exists() for base in (ROOT, BANK, doc.parent)):
        return True
    # Generated or git-ignored output (dist/, build/) is real even when this checkout hasn't built it.
    return git("check-ignore", "-q", "--no-index", token) is not None


def section(text, heading):
    """The body of a '## heading' section, up to the next '## '."""
    match = re.search(rf"^##\s+{re.escape(heading)}\s*$(.*?)(?=^##\s|\Z)", text, re.MULTILINE | re.DOTALL)
    return match.group(1) if match else ""


def section_problems(docs, readme):
    match = SECTION_TARGET.search(readme)
    if not match:
        return []
    target = ROOT / match.group(1)
    if not target.exists():
        return [f"memory-bank/README.md: section references point to `{match.group(1)}`, which doesn't exist"]
    numbers = set(re.findall(r"^#+\s+(\d+)\.", target.read_text(encoding="utf-8"), re.MULTILINE))
    problems = []
    for doc in docs:
        if doc == target:
            continue
        for n in sorted(set(SECTION_REF.findall(doc.read_text(encoding="utf-8"))), key=int):
            if n not in numbers:
                problems.append(f"{doc.relative_to(ROOT)}: §{n} isn't a section of {match.group(1)}")
    return problems


def merges():
    """[(pr_number, branch, commit_time, short_hash)] for every 'Merge pull request' commit on HEAD."""
    out = git("log", "--merges", "--format=%h\t%ct\t%s")
    found = []
    for line in (out or "").splitlines():
        short, date, subject = line.split("\t", 2)
        m = MERGE_SUBJECT.match(subject)
        if m:
            found.append((m.group(1), m.group(2), int(date), short))
    return found


def stale_state_warnings():
    warnings = []
    last = git("log", "-1", "--format=%H", "--", "memory-bank")
    if not last:
        return warnings
    later = git("log", "--format=%h %ad %s", "--date=short", f"{last}..HEAD", "--", ".", ":(exclude)memory-bank")
    if later:
        warnings.append("commit(s) changed the repo after memory-bank/ was last updated. Check whether the "
                        "memory still holds, then update it:\n" + "\n".join(f"        {l}" for l in later.splitlines()))
    later_merges = git("log", "--merges", "--format=%h %ad %s", "--date=short", f"{last}..HEAD")
    if later_merges:
        warnings.append("merge(s) landed after memory-bank/ was last updated, so status.md was written before "
                        "they merged. Move finished work to Works and update Next:\n"
                        + "\n".join(f"        {l}" for l in later_merges.splitlines()))

    merged = merges()
    merged_prs = {pr: short for pr, _, _, short in merged}
    last_date = int(git("log", "-1", "--format=%ct", last) or 0)

    status = BANK / "status.md"
    if status.exists():
        in_progress = section(status.read_text(encoding="utf-8"), "In progress")
        for pr in sorted(set(PR_REF.findall(in_progress)), key=int):
            if pr in merged_prs:
                warnings.append(f"status.md lists PR #{pr} under In progress, but it merged in {merged_prs[pr]}")
        for branch in sorted(set(BRANCH_REF.findall(in_progress))):
            hits = [(d, s) for _, b, d, s in merged if b == branch and d > last_date]
            if hits:
                warnings.append(f"status.md lists branch {branch} under In progress, but it merged in "
                                f"{hits[0][1]} after the memory was last updated")

    decisions = BANK / "decisions.md"
    if decisions.exists():
        for line in decisions.read_text(encoding="utf-8").splitlines():
            if "pending" in line.lower():
                for pr in PR_REF.findall(line):
                    if pr in merged_prs:
                        warnings.append(f"decisions.md says a decision is pending on PR #{pr}, which merged: "
                                        "set its status to active (or revised)")
    return warnings


def main():
    if not (BANK / "README.md").exists():
        print("FAIL  memory-bank/README.md is missing: set up the memory bank first")
        return 1
    config = load_config()
    problems = []
    bank_files = sorted(BANK.glob("*.md"))
    living = [ROOT / p for p in config["living_docs"]]

    for doc in ENTRY_FILES + bank_files + living:
        if not doc.exists():
            problems.append(f"{doc.relative_to(ROOT)} is missing")
            continue
        for token in CODE_SPAN.findall(doc.read_text(encoding="utf-8")):
            if looks_like_path(token) and token not in config["planned_paths"] and not path_exists(token, doc):
                problems.append(f"{doc.relative_to(ROOT)}: `{token}` doesn't exist")

    readme = (BANK / "README.md").read_text(encoding="utf-8")
    for f in bank_files:
        text = f.read_text(encoding="utf-8")
        if f"| `{f.name}` |" not in readme:
            problems.append(f"memory-bank/{f.name} isn't in the map in memory-bank/README.md")
        if "Last updated" not in text:
            problems.append(f"memory-bank/{f.name} has no 'Last updated' line")
        budget = config["line_budgets"].get(f.name)
        lines = len(text.splitlines())
        if budget and lines > budget:
            problems.append(f"memory-bank/{f.name} is {lines} lines (budget {budget}): trim, archive or split it")

    problems += section_problems([d for d in ENTRY_FILES + bank_files + living if d.exists()], readme)

    log = BANK / "log.md"
    if log.exists():
        entries = sum(1 for line in log.read_text(encoding="utf-8").splitlines() if line.startswith("### "))
        if entries > config["log_max_entries"]:
            problems.append(f"memory-bank/log.md has {entries} entries (max {config['log_max_entries']}): "
                            f"move the oldest to {config['log_archive']}")

    for p in problems:
        print(f"FAIL  {p}")
    for w in stale_state_warnings():
        print(f"WARN  {w}")
    print(f"{'OK' if not problems else f'{len(problems)} problem(s)'}: "
          f"checked {len(bank_files)} memory files, {len(ENTRY_FILES)} entry files and {len(living)} living docs")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
