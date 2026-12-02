#!/usr/bin/env python3
"""Check the memory bank: what is broken, what to re-verify, and what other sessions are doing.

Usage:  python3 scripts/check-memory.py [repo-root]

Needs only Python 3 and git. It is the same file in every repo: limits and paths to skip are read from the
index in memory-bank/README.md, and the defaults below apply to anything the index doesn't list.

FAIL (exit 1): AGENTS.md or a singleton missing; a named path that doesn't exist; a bank file or folder,
or a directory's AGENTS.md, missing from the index; an always-read file over its word budget; a line over 200
characters; a badly named entry file; a section reference (§N) to a section that doesn't exist; an
AGENTS.md with no CLAUDE.md beside it that imports it.

WARN (exit 0): a work file on the default branch or named for another branch; a status item with no date
or older than 14 days; work that landed on the default branch with no log entry; an always-read file past
80% of its budget, or past half of it and grown by a quarter since it last got smaller; a file read on demand
that is over its ceiling; a file this branch changes that another in-flight branch also changes; an AGENTS.md
whose Start or Hard rules have drifted from their form.

It then prints the size of each budgeted file, the work in flight on every unmerged branch, the decisions
those branches add or change, every decision title, and the newest log titles. Everything about other
branches is read from git when the check runs. Nothing is stored, so nothing here can go stale.
"""

import fnmatch
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
BANK = ROOT / "memory-bank"
BANK_REL = "memory-bank"

# Files that load without being asked have a budget (FAIL when over). Files read on demand have a ceiling
# (WARN when over). All in words. A number in the index's "Words" column overrides the default.
BUDGETS = {"AGENTS.md": 700, "memory-bank/context.md": 700, "memory-bank/status.md": 500,
           "memory-bank/notes.md": 1200}
NESTED_AGENTS_BUDGET = 300
CEILINGS = {"memory-bank/README.md": 1500, "memory-bank/work/": 300, "memory-bank/log/": 200,
            "memory-bank/decisions/": 600}
ENTRY_FOLDERS = ("work", "log", "decisions")
ALWAYS_READ = ("memory-bank/context.md", "memory-bank/status.md", "memory-bank/notes.md")
STATUS_SECTIONS = ("Works", "Next", "Known problems", "Open questions")

MAX_LINE = 200          # characters
STALE_DAYS = 14         # a status item older than this is re-verified
WARN_AT = 0.8           # share of a budget that triggers a reconcile warning
GROWTH = 0.25           # growth since the file last shrank that triggers one
HISTORY = 30            # commits of a file's history examined for growth
LANDINGS = 50           # commits on the default branch examined for unrecorded work
MAX_BRANCHES = 100      # newest unmerged branches examined
SHOW = 8                # items listed before "+N more"

PATH_EXTENSIONS = (".md", ".py", ".js", ".jsx", ".ts", ".tsx", ".html", ".css", ".txt", ".json", ".yml",
                   ".yaml", ".toml", ".ini", ".cfg", ".sh", ".ps1", ".bat", ".rb", ".go", ".rs", ".java",
                   ".kt", ".c", ".h", ".cpp", ".cs", ".php", ".sql", ".png", ".jpg", ".svg", ".csv", ".xml",
                   ".lock", ".env", ".ipynb")
CODE_SPAN = re.compile(r"`([^`\s]+)`")
IMPORT = re.compile(r"(?<![\w`@/.])@([\w~.-][\w./-]*)")
FENCE = re.compile(r"^(```|~~~).*?^\1[^\n]*$", re.MULTILINE | re.DOTALL)
COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
ITEM_DATE = re.compile(r"\((?:[^()\n]*\s)?(\d{4}-\d{2}-\d{2})\)")
SECTION_TARGET = re.compile(r"Section references \(§N\) point to `([^`]+)`")
SECTION_REF = re.compile(r"§\s?(\d+)")
LOG_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{4}-[a-z0-9][a-z0-9-]*\.md$")
ENTRY_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*\.md$")
NUMBERED = re.compile(r"^(?:adr[-_]?)?\d+[-_.]", re.IGNORECASE)
DEFAULT_BRANCH = re.compile(r"Default branch:\s*`([^`<>]+)`")

fails, warns = [], []
IN_GIT = False  # set in main()


# ---------------------------------------------------------------------------------------------- helpers

def git(*args, ok_codes=(0,)):
    """Output of a git command run in the repo, or None if git, the repo or the command failed."""
    try:
        done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.rstrip("\n") if done.returncode in ok_codes else None


def git_true(*args):
    """True when the git command exits 0."""
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def read(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def rel(path):
    return path.relative_to(ROOT).as_posix()


def words(text):
    return len(text.split())


def some(items, limit=SHOW):
    items = list(items)
    extra = f" (+{len(items) - limit} more)" if len(items) > limit else ""
    return ", ".join(items[:limit]) + extra


def title_of(text):
    """The first line of a file that isn't blank or a comment, without its heading marks."""
    for line in COMMENT.sub("", text).splitlines():
        line = line.strip()
        if line:
            return re.sub(r"^(?:#+\s*|Goal:\s*)", "", line)[:140]
    return "(empty)"


def is_skeleton(text):
    return "<!-- SKELETON" in text


# -------------------------------------------------------------------------------------------- the index

def read_map(text):
    """Return (paths listed in the index, {path: word limit}, paths the check should not test)."""
    listed, limits, skip = set(), {}, set()
    header = None
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        named = re.search(r"`([^`]+)`", cells[0])
        if not named:
            continue
        path = named.group(1).lstrip("./")
        forms = {path, path.rstrip("/"), path.rstrip("/") + "/"}
        if not path.startswith(BANK_REL + "/") and path != "AGENTS.md" and not path.endswith("/AGENTS.md"):
            forms |= {f"{BANK_REL}/{f}" for f in forms}
        listed |= forms
        if "words" in header and header.index("words") < len(cells):
            digits = re.sub(r"\D", "", cells[header.index("words")])
            if digits:
                for form in forms:
                    limits[form] = int(digits)
    section = re.search(r"^##\s+Skip[^\n]*$(.*?)(?=^##\s|\Z)", text, re.MULTILINE | re.IGNORECASE | re.DOTALL)
    for line in COMMENT.sub("", section.group(1) if section else "").splitlines():
        line = line.strip().lstrip("-*+ ").strip("`").strip()
        if line and line.lower() not in ("none", "none."):
            skip.add(line.lstrip("./"))
    return listed, limits, skip


# ---------------------------------------------------------------------------------------------- paths

def looks_like_path(token):
    if token.startswith(("http", "-", "/", "~", "$", "#")) or "*" in token or "..." in token or ":" in token:
        return False  # a URL, a flag, a path outside the repo, a pattern, or host:path
    if any(ch in token for ch in "<>{}[]()|\\"):
        return False  # a placeholder such as saves/<date>.json
    return token.endswith("/") or token.lower().endswith(PATH_EXTENSIONS)


def named_paths(text):
    """Paths a document names: in `code spans` and as bare @imports."""
    body = FENCE.sub("", text)
    found = [t for t in CODE_SPAN.findall(body) if looks_like_path(t.lstrip("@"))]
    found = [t.lstrip("@") for t in found]
    for token in IMPORT.findall(CODE_SPAN.sub("", body)):
        token = token.rstrip(".,;:")
        if looks_like_path(token):
            found.append(token)
    return found


def path_ok(token, doc, skip):
    token = token.split("#")[0]
    if not token or any(token == s or token.startswith(s.rstrip("/") + "/") for s in skip):
        return True
    for base in (ROOT, BANK, doc.parent):
        if (base / token).exists():
            return True
    bank_form = token if token.startswith(BANK_REL + "/") else f"{BANK_REL}/{token}"
    for folder in ENTRY_FOLDERS:
        prefix = f"{BANK_REL}/{folder}"
        if bank_form.rstrip("/") == prefix:
            return True  # an entry folder is created with its first entry
    if bank_form.startswith(f"{BANK_REL}/work/"):
        return True      # a work file lives only on its own branch
    return ignored(token)  # generated or git-ignored output


def ignored(token):
    """True when git ignores the path. Outside a git repo, a plain reading of the root .gitignore."""
    if IN_GIT:
        return git_true("check-ignore", "-q", "--no-index", token)
    parts = token.strip("/").split("/")
    for line in read(ROOT / ".gitignore").splitlines():
        pattern = line.strip().strip("/")
        if not pattern or pattern.startswith(("#", "!")):
            continue
        for i in range(len(parts)):
            if fnmatch.fnmatch(parts[i], pattern) or fnmatch.fnmatch("/".join(parts[:i + 1]), pattern):
                return True
    return False


# ---------------------------------------------------------------------------------------------- git state

def default_branch(context_text):
    """The default branch's name, from context.md first, then from git."""
    named = DEFAULT_BRANCH.search(context_text)
    candidates = [named.group(1).strip()] if named else []
    head = git("symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if head:
        candidates.append(head.split("/", 1)[-1])
    candidates += ["main", "master", "trunk", "develop"]
    for name in candidates:
        if git_true("rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{name}") or \
           git_true("rev-parse", "--verify", "--quiet", f"refs/heads/{name}"):
            return name
    return None


def default_ref(name, current):
    """What to compare against: HEAD when we are on the default branch, else its newest known tip."""
    if name == current:
        return "HEAD"
    if git_true("rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{name}"):
        return f"origin/{name}"
    return name


def unmerged_branches(default, base):
    """[(name, tip, author, age)] for local and remote branches not merged into the default, newest first."""
    out = git("for-each-ref", "--sort=-committerdate", f"--no-merged={base}",
              "--format=%(refname)%09%(objectname)%09%(authorname)%09%(committerdate:relative)",
              "refs/heads", "refs/remotes") or ""
    seen, found = set(), []
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) != 4:
            continue
        ref, tip, author, age = parts
        if ref.startswith("refs/heads/"):
            name = ref[len("refs/heads/"):]
        else:
            name = ref[len("refs/remotes/"):].split("/", 1)[-1]
        if name in ("HEAD", default) or name in seen:
            continue
        seen.add(name)  # sorted newest first, so the newer of a local and remote pair is kept
        found.append((name, tip, author, age))
    return found


def changed_files(base, tip=None):
    """Files changed since the branch left the default. With no tip, the working tree is compared."""
    fork = git("merge-base", base, tip or "HEAD")
    if not fork:
        return set()
    out = git("diff", "--name-only", fork, *([tip] if tip else []))
    return {f for f in (out or "").splitlines() if f}


def unrecorded_work(base):
    """Landings on the default branch, newest first, back to the last one that added a log entry."""
    out = git("log", "--first-parent", "-m", "--name-status", f"-n{LANDINGS}", "--date=short",
              "--format=%x00%h%x09%ad%x09%s", base)
    found = []
    for record in (out or "").split("\x00")[1:]:
        head, _, rows = record.partition("\n")
        short, day, subject = (head.split("\t", 2) + ["", ""])[:3]
        logged = outside = False
        for row in rows.splitlines():
            cells = row.split("\t")
            if len(cells) < 2:
                continue
            status, path = cells[0], cells[-1]
            if status.startswith("A") and path.startswith(f"{BANK_REL}/log/"):
                logged = True
            if status.startswith("A") and path == f"{BANK_REL}/context.md":
                logged = True  # the bank was created here; nothing earlier can be unrecorded
            if not path.startswith(BANK_REL + "/") and Path(path).name not in ("AGENTS.md", "CLAUDE.md"):
                outside = True
        if logged:
            break
        if outside:
            found.append(f"{short} {day} {subject[:70]}")
    return found


def growth_baseline(path, now):
    """Word count the file had when it last got smaller, or its oldest known size if it never did."""
    shas = (git("log", f"-n{HISTORY}", "--format=%H", "--", path) or "").split()
    counts = [now] + [words(git("show", f"{sha}:{path}") or "") for sha in shas]
    for newer, older in zip(counts, counts[1:]):
        if newer < older:
            return newer
    return counts[-1]


# ---------------------------------------------------------------------------------------------- checks

def check_documents(docs, skip, readme_text):
    for doc in docs:
        text = read(doc)
        name = rel(doc)
        long_lines = [i for i, line in enumerate(text.splitlines(), 1) if len(line) > MAX_LINE]
        if long_lines:
            fails.append(f"{name}: line {some(map(str, long_lines))} is over {MAX_LINE} characters. "
                         "Wrap it; git merges line by line.")
        if is_skeleton(text):
            warns.append(f"{name} is an unfilled skeleton: fill it in and delete its comments.")
            continue
        for token in sorted(set(named_paths(text))):
            if not path_ok(token, doc, skip):
                fails.append(f"{name}: `{token}` doesn't exist. Fix the path, or list it under Skip in the index.")

    target = SECTION_TARGET.search(COMMENT.sub("", readme_text))
    refs = {}
    for doc in docs:
        if is_skeleton(read(doc)):
            continue
        for n in SECTION_REF.findall(read(doc)):
            refs.setdefault(n, rel(doc))
    if refs and not target:
        fails.append(f"{refs[min(refs, key=int)]}: uses § references, but memory-bank/README.md doesn't say "
                     "which document they point to.")
    elif refs:
        spec = ROOT / target.group(1)
        if not spec.exists():
            fails.append(f"memory-bank/README.md: section references point to `{target.group(1)}`, "
                         "which doesn't exist.")
        else:
            numbers = set(re.findall(r"^#+\s+§?\s?(\d+)[.):\s]", read(spec), re.MULTILINE))
            for n in sorted(refs, key=int):
                if n not in numbers and ROOT / refs[n] != spec:
                    fails.append(f"{refs[n]}: §{n} isn't a section of {target.group(1)}.")


def check_map(listed, nested):
    for child in sorted(BANK.iterdir()):
        if child.name.startswith(".") or child.name == "README.md":
            continue
        name = rel(child) + ("/" if child.is_dir() else "")
        if name not in listed:
            fails.append(f"{name} isn't in the index in memory-bank/README.md. Add it, or remove it.")
    for agents in nested:
        if rel(agents) not in listed and not is_skeleton(read(agents)):
            fails.append(f"{rel(agents)} isn't in the index in memory-bank/README.md. Add it, or list its "
                         "folder under Skip if it isn't this project's own.")


def check_entry_points(agents_files):
    for agents in agents_files:
        claude = agents.parent / "CLAUDE.md"
        same = claude.is_symlink() and claude.resolve() == agents.resolve()
        if not same and not re.search(r"^[^`\n]*@AGENTS\.md", read(claude), re.MULTILINE):
            fails.append(f"{rel(agents)} has no CLAUDE.md beside it holding `@AGENTS.md`, "
                         "so Claude Code won't load it.")
    root_text = read(ROOT / "AGENTS.md")
    if is_skeleton(root_text):
        return
    missing = [p for p in ALWAYS_READ if p not in root_text]
    if missing:
        warns.append(f"AGENTS.md doesn't name {some(missing)} in its Start section, so sessions may not read it.")
    rules = re.search(r"^##\s+Hard rules\s*$(.*?)(?=^##\s|\Z)", root_text, re.MULTILINE | re.DOTALL)
    if not rules:
        warns.append("AGENTS.md has no 'Hard rules' section.")
        return
    items = list_items(COMMENT.sub("", rules.group(1)))
    loose = [i for i in items if "enforced" not in i.lower() and "advisory" not in i.lower()]
    if loose:
        warns.append(f"AGENTS.md: {len(loose)} hard rule(s) don't say what enforces them, or `advisory`.")


def check_sizes(nested, limits):
    """Budgets fail and ceilings warn. Returns the report lines for the budgeted files."""
    report = []
    budgeted = [(ROOT / p, limits.get(p, n)) for p, n in BUDGETS.items()]
    budgeted += [(a, limits.get(rel(a), NESTED_AGENTS_BUDGET)) for a in nested]
    for path, budget in budgeted:
        if not path.exists():
            continue
        name, count = rel(path), words(read(path))
        report.append(f"{name} {count}/{budget} words ({round(100 * count / budget)}%)")
        how = "Remove what is stale or move what has a better home. Don't compress the wording."
        if count > budget:
            fails.append(f"{name} is {count} words (budget {budget}). {how}")
        elif count > WARN_AT * budget:
            warns.append(f"{name} is at {round(100 * count / budget)}% of its budget. Reconcile it. {how}")
        elif count > budget / 2 and IN_GIT:
            was = growth_baseline(name, count)
            if was and count >= was * (1 + GROWTH):
                warns.append(f"{name} has grown from {was} to {count} words with nothing removed. Reconcile it.")

    on_demand = [(BANK / "README.md", limits.get("memory-bank/README.md", CEILINGS["memory-bank/README.md"]))]
    for folder in ENTRY_FOLDERS:
        key = f"{BANK_REL}/{folder}/"
        for entry in sorted((BANK / folder).glob("*.md")):
            on_demand.append((entry, limits.get(key, CEILINGS[key])))
    known = {p for p, _ in budgeted} | {p for p, _ in on_demand}
    for extra in sorted(BANK.glob("*.md")):
        if extra not in known and rel(extra) in limits:
            on_demand.append((extra, limits[rel(extra)]))
    for path, ceiling in on_demand:
        count = words(read(path))
        if path.exists() and count > ceiling:
            warns.append(f"{rel(path)} is {count} words (ceiling {ceiling}). It probably holds two topics: "
                         "split it. Don't cut its reasoning to fit.")
    return report


def check_entries():
    for entry in sorted((BANK / "log").glob("*")):
        if entry.is_file() and not LOG_NAME.match(entry.name) and not is_skeleton(read(entry)):
            fails.append(f"{rel(entry)}: name a log entry YYYY-MM-DD-HHMM-slug.md, in UTC.")
    for folder in ("decisions", "work"):
        for entry in sorted((BANK / folder).glob("*")):
            if not entry.is_file() or is_skeleton(read(entry)):
                continue
            if not ENTRY_NAME.match(entry.name):
                fails.append(f"{rel(entry)}: name it with letters, digits and dashes, ending in .md.")
            elif folder == "decisions" and NUMBERED.match(entry.name):
                fails.append(f"{rel(entry)}: name a decision for its topic, not a sequence number. "
                             "Two branches will take the same number.")
    logs = sorted(p.name for p in (BANK / "log").glob("*.md"))
    return logs


def list_items(text):
    """List items of a Markdown text, each joined with its continuation lines."""
    items, current = [], None
    for line in text.splitlines():
        if ITEM.match(line):
            if current is not None:
                items.append(current)
            current = ITEM.sub("", line).strip()
        elif current is not None and line.strip() and line.startswith((" ", "\t")):
            current += " " + line.strip()
        else:
            if current is not None:
                items.append(current)
            current = None
    if current is not None:
        items.append(current)
    return items


def check_status():
    text = read(BANK / "status.md")
    if not text or is_skeleton(text):
        return
    text = COMMENT.sub("", text)
    for heading in STATUS_SECTIONS:
        if not re.search(rf"^##\s+{re.escape(heading)}\s*$", text, re.MULTILINE | re.IGNORECASE):
            warns.append(f"memory-bank/status.md has no '{heading}' section.")
    undated, old = [], []
    today = date.today()
    for item in list_items(text):
        stamps = ITEM_DATE.findall(item)
        short = item[:60] + ("..." if len(item) > 60 else "")
        try:
            age = (today - date.fromisoformat(stamps[-1])).days if stamps else None
        except ValueError:
            age = None
        if age is None:
            undated.append(f'"{short}"')
        elif age > STALE_DAYS:
            old.append(f'"{short}" ({age} days)')
    if undated:
        warns.append(f"memory-bank/status.md: {len(undated)} item(s) with no (YYYY-MM-DD) date: {some(undated, 4)}")
    if old:
        warns.append(f"memory-bank/status.md: {len(old)} item(s) not verified in {STALE_DAYS} days. "
                     f"Re-verify and re-date, or remove: {some(old, 4)}")


def check_branches(context_text):
    """Warn about work files and overlap; return the lines describing work in flight."""
    lines = []
    if not IN_GIT:
        return ["Not a git repository: no branch, history or overlap checks were run."]
    if git("rev-parse", "--is-shallow-repository") == "true":
        lines.append("Note: this clone is shallow, so the history and branch checks below are incomplete.")
    current = git("rev-parse", "--abbrev-ref", "HEAD") or "HEAD"
    default = default_branch(context_text)
    if default is None:
        return lines + ["Could not tell which branch is the default. Name it in memory-bank/context.md as: "
                        "Default branch: `<name>`"]
    base = default_ref(default, current)

    mine = current.replace("/", "-") + ".md"
    for work in sorted((BANK / "work").glob("*.md")):
        if current == default:
            warns.append(f"{rel(work)} is on the default branch. A work file is deleted before its work merges.")
        elif work.name != mine and current != "HEAD":
            warns.append(f"{rel(work)} is named for another branch (this one is {current}). "
                         "Delete it if that work has merged.")

    landed = unrecorded_work(base)
    if landed:
        warns.append(f"{len(landed)} change(s) landed on {default} with no log entry. Check that status.md "
                     "and notes.md still hold:" + "".join(f"\n        {c}" for c in landed[:SHOW])
                     + (f"\n        (+{len(landed) - SHOW} more)" if len(landed) > SHOW else ""))

    branches = unmerged_branches(default, base)
    if len(branches) > MAX_BRANCHES:
        lines.append(f"Note: {len(branches)} unmerged branches; only the newest {MAX_BRANCHES} were examined.")
        branches = branches[:MAX_BRANCHES]
    ours = changed_files(base) if current not in (default, "HEAD") else set()
    quiet = (f"{BANK_REL}/work/", f"{BANK_REL}/log/")
    flight = []
    for name, tip, author, age in branches:
        files = (git("ls-tree", "--name-only", tip, f"{BANK_REL}/work/") or "").splitlines()
        files = [f for f in files if f.endswith(".md")]
        if not files:
            continue
        here = " (this branch)" if name == current else ""
        for f in files:
            flight.append(f"  {name}{here}: {title_of(git('show', f'{tip}:{f}') or '')}\n"
                          f"      {author}, {age}; {f}")
        theirs = changed_files(base, tip)
        fork = git("merge-base", base, tip) or base
        for d in sorted(f for f in theirs if f.startswith(f"{BANK_REL}/decisions/")):
            text = git("show", f"{tip}:{d}")
            if text is None:
                what = "removes a decision"
            elif git_true("cat-file", "-e", f"{fork}:{d}"):
                what = f"changes the decision: {title_of(text)}"
            else:
                what = f"adds a decision: {title_of(text)}"
            flight.append(f"      {what} ({d})")
        if name != current:
            both = sorted(f for f in ours & theirs if not f.startswith(quiet))
            if both:
                warns.append(f"branch {name} also changes {some(both, 5)}. Read its work file before you go on.")
    lines.append(f"In flight ({len(flight) and len([f for f in flight if not f.startswith('      ')])} "
                 f"branch work file(s), default branch {default}):")
    lines += flight or ["  none"]
    return lines


# ---------------------------------------------------------------------------------------------- main

def find_nested_agents(skip):
    out = git("ls-files", "-co", "--exclude-standard")
    if out is not None:
        names = [n for n in out.splitlines() if n.endswith("/AGENTS.md")]
    else:
        names = []
        for folder, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("node_modules", "vendor")]
            if "AGENTS.md" in files and Path(folder) != ROOT:
                names.append((Path(folder) / "AGENTS.md").relative_to(ROOT).as_posix())
    keep = [n for n in names if not any(n.startswith(s.rstrip("/") + "/") for s in skip)]
    return [ROOT / n for n in sorted(keep) if (ROOT / n).exists()]


def main():
    global IN_GIT
    IN_GIT = git("rev-parse", "--git-dir") is not None
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # titles may hold any character
    required = [ROOT / "AGENTS.md", BANK / "README.md", BANK / "context.md", BANK / "status.md", BANK / "notes.md"]
    missing = [rel(p) for p in required if not p.exists()]
    if missing:
        print(f"FAIL  missing: {', '.join(missing)}. The memory bank is incomplete: restore the file from "
              "git history, or tell the person.")
        return 1

    readme_text = read(BANK / "README.md")
    listed, limits, skip = read_map(readme_text)
    nested = find_nested_agents(skip)
    bank_docs = sorted(p for p in BANK.rglob("*.md") if not any(part.startswith(".") for part in p.parts))
    docs = [ROOT / "AGENTS.md"] + [p for p in [ROOT / "CLAUDE.md"] if p.exists()] + bank_docs + nested

    check_documents(docs, skip, readme_text)
    check_map(listed, nested)
    check_entry_points([ROOT / "AGENTS.md"] + nested)
    sizes = check_sizes(nested, limits)
    logs = check_entries()
    check_status()
    flight = check_branches(read(BANK / "context.md"))

    for line in fails:
        print(f"FAIL  {line}")
    for line in warns:
        print(f"WARN  {line}")
    print("Sizes: " + "; ".join(sizes))
    print("\n".join(flight))
    decisions = sorted((BANK / "decisions").glob("*.md"))
    print(f"Decisions ({len(decisions)}):" + ("" if decisions else " none"))
    for d in decisions:
        status = re.search(r"^Status:\s*(.+)$", read(d), re.MULTILINE)
        print(f"  {d.stem}: {title_of(read(d))}" + (f" [{status.group(1).strip()[:40]}]" if status else ""))
    print(f"Log entries ({len(logs)}), newest first:" + ("" if logs else " none"))
    for name in sorted(logs, reverse=True)[:3]:
        print(f"  {name[:-3]}: {title_of(read(BANK / 'log' / name))}")
    print(f"check-memory: {len(fails)} failed, {len(warns)} warning(s)."
          + (" Fix every FAIL before you ask for a merge." if fails else ""))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
