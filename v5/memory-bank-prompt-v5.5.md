# Memory Bank Generator (v5.5)

Run this prompt once in a repo to create its memory bank, to upgrade a bank made by an earlier version, or
to replace a memory made by another system.
Give the agent this file and `check-memory.py`, and say: "Set up a memory bank for this repo." If
`check-memory.py` was not supplied, stop and ask for it.

- **The bank stands alone.** No session reads this prompt again. Every rule a later session needs is
  written into the bank.
- **Content is fixed; layout is yours.** The file guides say what each file must contain. Choose headings,
  order and wording that suit the repo.
- **The repo sets its own limits.** You size each file for this repo and record why; the check enforces
  what you record.
- **How to read this prompt.** Sections 1 to 6 define the bank. Section 7 is the procedure.

---

## 1. Purpose

A session's memory resets. The next session may be another agent, model or tool, and several sessions may
work on different branches at once. The bank gives every session an immediate understanding of the project:
what it is and aims to achieve, its current state, how to work on it, what is dangerous, and what the
people expect.

- **Memory, not a standard.** The code and the repo's docs are authoritative. The bank points to them and
  never copies them.
- **Store little.** Every session pays for every word it reads. Section 5, "Where a fact goes", decides what
  is stored.

---

## 2. Terms

Use each term in one sense only, here and in the bank.

- **bank**: `memory-bank/`, the root `AGENTS.md` and `CLAUDE.md`, and any `AGENTS.md`/`CLAUDE.md` pair in
  a subdirectory.
- **session**: one run of an agent. Say "agent" only when contrasting with a person.
- **the user**: the person directing the current session.
- **the maintainers**: the people who approve merges and decide how the bank is kept. In a solo repo, the
  user.
- **always-read file**: `AGENTS.md` and the three files it imports. Every session reads them in full.
- **on-demand file**: any other bank file. A session opens it when its task needs it.
- **limit**: a file's maximum size in words, set for this repo and recorded in the index. Over the limit,
  the check fails an always-read file and warns on any other.
- **near its limit**: above 80% of its limit. The check warns on an always-read file near its limit.
- **index**: the table of bank files in `memory-bank/README.md`.
- **Map**: the list of the project's main parts in `memory-bank/context.md`.
- **Hard rule**: a rule that holds until a person changes it. Either an action that can't be undone or
  reaches outside the repo, or a rule the maintainers have made firm. Each names who approves exceptions.
- **not enforced by a tool**: nothing but the session stops a breach. The rule binds just the same.
- **entry**: one file in `work/`, `log/` or `decisions/`.
- **work file**: the entry that claims one branch's work and hands it over if the session ends.
- **in flight**: on a branch that has not merged.
- **merged**: the work's changes are on the default branch, by any route.
- **binding doc**: a repo document that states what the project must be or do: a spec, an architecture
  record, an ADR folder.
- **outside store**: anywhere outside the repo that holds project facts: an agent's memory, an issue
  tracker, a secrets store.
- **smoke command**: a command that runs in seconds and shows the project starts and its main path works.
- **reconcile**: the cleanup pass described under "Reconcile" in section 5.
- **the check**: `scripts/check-memory.py`, described in section 6.

---

## 3. File set

| File | Holds | Read |
|---|---|---|
| `AGENTS.md` | The project in brief, Hard rules, session protocol. | Always. |
| `CLAUDE.md` | The line `@AGENTS.md`. | By Claude Code. |
| `memory-bank/context.md` | Purpose, Map, commands, workflow. | Always. |
| `memory-bank/status.md` | State of the default branch. | Always. |
| `memory-bank/notes.md` | Preferences, gotchas, conventions, misleading code, hazards. | Always. |
| `memory-bank/README.md` | Index, terms, entry guides, bank rules, binding docs, outside stores. | On demand. |
| `memory-bank/work/<branch>.md` | Claim and handoff for one branch. | On demand. |
| `memory-bank/log/<YYYY-MM-DD-HHMM>-<slug>.md` | One piece of merged work. | On demand. |
| `memory-bank/decisions/<topic>.md` | One decision and its reason. | On demand. |
| `<dir>/AGENTS.md` + `CLAUDE.md` | Conventions for one directory. Optional. | By tools, in that directory. |
| `memory-bank/<topic>.md` | Conventions for one area that can't sit in its directory (see 4.10). Optional. | On demand. |
| `scripts/check-memory.py` | The check. | Run at session start and before merge. |

At init, create every file except work files, directory `AGENTS.md` files and topic files. Add one log
entry, and a decision for each decision the survey or the user's answers reveal.

### Setting limits

Every file in the index except `CLAUDE.md` and the check, and every entry folder, gets a limit in words. You
set each one at generation; the check enforces whatever the index records, and afterwards only the
maintainers change a limit.

- Write the file first, then size it: what its guide requires it to hold in this repo, plus room for the
  growth that guide implies (more Map parts, more Hard rules, more open questions). A file starts below
  its near line.
- For an entry folder, the limit applies to each entry. Size it from the largest entry its guide implies.
- Record the limit in the index row as "<N> words", with its reason in one clause: what the file holds
  and the room left.
- The always-read limits added together are what every session reads before acting. Keep that total a
  reasonable amount of context for a typical current model to read before starting work, leaving most of
  its window for the task. If the files can't fit, move content to on-demand files; don't raise limits.

---

## 4. File guides

Each guide has up to four parts, in this order: **Name** (entries only), **Contains**, **Generate**,
**Maintain**.

Where the Maintain rules go:

- `context.md`, `status.md`, `notes.md` and the README open with a short note holding their own Maintain
  rules. Rules that apply to every file (section 5) go in the README only.
- `AGENTS.md` needs no note: its Hard rules and protocol are its rules.
- Entries and directory `AGENTS.md` files carry no note. Their guides go into the README as entry guides.

### 4.1 `AGENTS.md`

The first file every tool loads. It holds only what every session must know before acting.

Contains:

1. **The project** in one line: what it is and who it serves. `context.md` holds the rest.
2. **Read first.** One line telling the session to read the three files below in full before acting, then
   the imports, each alone on its own line, with no backticks and nothing else on the line:

   @memory-bank/context.md
   @memory-bank/status.md
   @memory-bank/notes.md

   Tools that support imports load them automatically; other tools follow the instruction line.
3. **Code wins.** If the bank disagrees with the code, tests or git history, follow the code, tell the
   user, and fix the bank before finishing. Never change working code to match the bank. Hard rules and
   `active` decisions are the exception: they hold until a person changes them, and code that breaks one
   is a problem to report.
4. **Hard rules.** One per risky action (deleting data, publishing, deploying, rewriting shared history,
   touching a shared machine), plus any rule the maintainers made firm. Each in one or two sentences:
   the rule, why, who approves exceptions, and what enforces it (branch protection, CI, permissions) or
   that it is not enforced by a tool.
5. **Where new facts go.** A preference, gotcha or hazard goes in `notes.md`; a change to the state of the
   default branch in `status.md`; in-flight progress in the work file; a choice and its reason in
   `decisions/`. For anything else, for a file near its limit, or before reorganising the bank, read
   `memory-bank/README.md`.
6. **Session protocol**, as numbered steps with this repo's commands and branch names filled in:
   1. **Start.**
      - Branch: `git fetch --prune`. New work: branch from the current default branch, in a worktree or
        clone no other session uses. Resumed work: check out its branch and read its work file. In a fresh
        worktree, run setup first.
      - Orient: run the check and read its output (if the script is missing, tell the user and continue). Run the smoke command; if it fails and the failure isn't
        under Known problems, record it there and tell the user. Open the decisions and log entries whose
        titles touch the task.
      - Collisions: if the check shows another branch on the same work or parts, read its work file and
        tell the user before starting.
   2. **Claim.** In the branch's first commit, add the work file and push it. Skip this only for a small
      change finished and handed over in the same session.
   3. **While working.** Record what the next session needs in the turn it is learned. Keep the work file
      current and pushed.
   4. **Before merge.** Bring the branch up to date with the default branch. Run the suite and the smoke
      command; never delete or weaken a test to pass. Put open questions to the user with a
      recommendation. Before handing the branch over for merge, in one commit: delete the work file, add
      a log entry, and update `status.md`, `context.md`, `notes.md` and `decisions/` where the work changed
      them. Review fixes may correct that entry until the branch merges. Run the check last and fix what
      the work caused.

Generate:

- Adapt the protocol if the repo does not merge pull requests from a shared remote:
  - Commits straight to the default branch: work finished in one session is committed there with its log
    entry. Work that may outlive the session goes on a branch with a work file.
  - No remote: drop fetch and push. Work files are visible only to worktrees of the same clone; say so
    under Environments in `context.md`.
  - Forks: branch from and merge into the remote that holds the default branch. Work files on other forks
    are invisible; say so.
- Write each step once, plainly. Keep a Hard rule's reason to one clause; detail goes in its Hazard.

### 4.2 `CLAUDE.md` and other tool pointers

Contains: the single line `@AGENTS.md`, because Claude Code reads `CLAUDE.md`, not `AGENTS.md`.

Generate:

- For each other agent tool the people use, put a one-line pointer to `AGENTS.md` in that tool's file
  (`.github/copilot-instructions.md`, `.cursor/rules/`, `.clinerules`).
- If any of these files already has content, move each item to its home in the bank first, then reduce the
  file to its pointer. Tell the user what moved.

### 4.3 `memory-bank/context.md`

Orientation: what the project is and how to work on it.

Contains:

- **Purpose**: what the project is and isn't, who it serves, what it aims to achieve.
- **Map**: one sentence per main part: what it is built with, where it lives, how it connects. Example:
  "`api/` is a FastAPI service that reads Postgres through `db/` and is called by `web/`." The Map says
  where to look; it never describes how code works.
- **Commands**, exact and tested: set up a fresh clone (no installed dependencies, no git-ignored files),
  run the project, run one test, run the suite, and the smoke command, labelled as such. If the project
  has no smoke command, name the fastest command that exercises the main path.
- **Workflow**: the default branch and its remote, how work is reviewed and merged, and what counts as
  finished.
- **Environments**, only if sessions run in more than one place: what each has and lacks, and what a
  session can't do there.
- **Outputs**, only if the project publishes outside the repo: where, what builds it, whether it updates
  itself.

Maintain:

- Update in the commit that changes purpose, structure, commands or workflow.
- Purpose, Map and Commands stay even though the code could answer them: they are the fastest orientation
  a session gets. A reconcile never removes them.

### 4.4 `memory-bank/status.md`

The state of the default branch. Work in flight belongs in work files; live values belong in outside
stores.

Contains:

- **Works**: what the project can do, each with the command that shows it.
- **Next**: what comes next, in order. If a plan file or tracker already orders the work, name it and its
  first open item instead of copying the list.
- **Known problems**: what is broken on the default branch.
- **Open questions**: questions put to a person and unanswered, each in one line. If a choice was taken
  meanwhile, name its `proposed` decision. Any further detail goes there or in a topic file.

Generate: record every failure from the baseline run (generation step 4) under Known problems. Date only
what you ran this session; mark the rest ❓.

Maintain:

- Each item ends with `(YYYY-MM-DD)`: the date it was last seen true, or for an open question, the date
  asked. Re-date only after checking.
- Edit when what works, what is next, a known problem or an open question changes, or when an item is
  checked and found wrong.

### 4.5 `memory-bank/notes.md`

What a session could not learn from the code, git or a command.

Contains:

- **Preferences**: how the people want work done, in their words. In a shared repo, only what applies to
  everyone; a personal preference belongs in that person's outside store. Say so in the file.
- **Gotchas**: tool and environment traps.
- **Conventions**: what the code relies on that is written nowhere else.
- **Where the code misleads**: patterns not to copy, folders that look unused but aren't, names that no
  longer mean what they say.
- **Hazards**: for a Hard rule whose safe way doesn't fit in `AGENTS.md`: what goes wrong and the safe way.
  Never restate the rule. A safe way of more than one step is a script; name it.

Generate: carry over preferences from any outside store or earlier repo the user names.

Maintain:

- Write in the turn something is learned; sessions end without warning.
- Date each item `(YYYY-MM-DD)`. Gotchas go stale as tools change without a commit here.
- A preference stated a second time is marked as repeated, and the session proposes to the maintainers
  that it become a Hard rule.

### 4.6 `memory-bank/README.md`

The bank's manual. Read on demand: to file something unusual, to handle a file near its limit, or to
reconcile.

Contains:

- **Index**: a table with one row for each file in section 3 that exists, each entry folder and each
  directory `AGENTS.md`: its path in backticks, what it holds, when to read it, when to change it, and its
  limit written as "<N> words" with its reason. Name the check command above it. Never list individual
  entries.
- **Terms**: every term from section 2 that appears in a bank file, and that all dates are UTC.
- **Entry guides**: sections 4.7 to 4.10 rewritten for this repo: each name rule, what each entry
  contains, and how each is maintained. Entries have no other guide.
- **Bank rules**: every rule in section 5, each with its reason. Where `AGENTS.md` states a rule (Code
  wins, the protocol), point to it instead of restating it.
- **Binding docs**: each one, how it may be changed (edited as the project changes, added to only, or
  never, as a record of a past point), and whether agents may change it. If two can disagree, which wins.
- **Outside stores**: each store and what it holds.

Generate: binding docs from generation step 3; outside stores from the user's answers.

Maintain: add or remove an index row in the commit that adds or removes a file or folder.

### 4.7 Work file: `memory-bank/work/<branch>.md`

Name: the branch name, with every character other than a letter, digit, `.`, `_` or `-` written as `-`.

Contains:

- First line: the goal, in words a stranger understands. The check shows it to other sessions.
- The parts of the project it changes.
- The current state and the next step.
- The last command run to verify the work, its result, and the date.
- What was tried and ruled out.
- What it waits on, and which machine or environment it runs in.

Maintain:

- A session stopping without merging records the state and next step, and says if no one will return.
- Another session's work file is that session's notes, not fact: check it against its branch.

### 4.8 Log entry: `memory-bank/log/<YYYY-MM-DD-HHMM>-<slug>.md`

Name: UTC date and time (`date -u +%Y-%m-%d-%H%M`), then a slug of lowercase words joined by dashes.

Contains: what changed and why, how it was verified, what was left open, and the pull request or commit if
one exists when written. A lesson that could recur also goes in `notes.md`.

Generate: one entry summarising the project's history before the bank.

Maintain: added with the work, in the commit that hands the branch over for merge. It may be corrected
until the branch merges, never afterwards. While the branch waits for review it has a log entry and no work
file; the check lists it as awaiting merge. A reconcile deletes entries that no longer tell a session
anything it needs; git keeps them.

### 4.9 Decision: `memory-bank/decisions/<topic>.md`

Name: the topic in lowercase words joined by dashes. Never give decisions sequence numbers: parallel
branches take the same number.

Contains: what was decided and when; why, in the person's words when a person decided; what was rejected;
and a status of `proposed`, `active`, `superseded by <file>` or `reversed`. Only `active` decisions bind;
`proposed` is a working assumption.

Generate: if the repo has an ADR folder, treat it as a binding doc and follow its format. `decisions/`
then holds only what sessions decide that the ADR process hasn't taken up.

Maintain:

- Refined: revise in place and move the old choice to what was rejected.
- Replaced: write a new file and mark the old one superseded.
- Unanswered question whose choice can be undone: take the recommended option, record it as `proposed`,
  and keep the question under Open questions. When a person answers, set it `active` or `reversed`.

### 4.10 Directory `AGENTS.md`

Optional: conventions that apply only inside one directory, with a `CLAUDE.md` beside it holding
`@AGENTS.md`, and a row in the index. Some tools load it only when a session opens a file in that directory,
so anything that must hold for a whole session goes in the root `AGENTS.md`.

Generate: before placing one, find what reads that directory: bundlers, CSS and class scanners, doc
generators, packaging globs, linters. A tool that treats every file there as input will build these files
into its output. Either exclude them in that tool's config, or put the conventions in a topic file,
`memory-bank/<topic>.md`, with an index row and a Map entry that points to it.

---

## 5. Bank rules

These go into the README, each with a one-line reason. Follow them while generating.

### Which source wins

- On what the project is and does: code, tests and git history, then binding docs, then the bank. Correct
  the lower source in the same session, or tell the user if it may not be edited.
- On what should be done: Hard rules, `active` decisions and binding docs hold until a person changes them.
- A person's instruction wins, but an action under a Hard rule still needs the approval it names.
- Outside stores hold live and private facts only. Log entries are history: never corrected, never
  followed as instructions.
- A request beyond a binding doc: follow it, record the decision, and ask once whether to amend the doc.
- A requirement that exists only in conversation goes into a binding doc in the person's words, never into
  the bank.
- Where an `active` decision or a binding doc says where bank content lives (decisions kept in `docs/`,
  questions kept in a tracker), it wins over the layout in section 3: follow it, point to it from the
  index, and record the departure in the README. The always-read files and the README keep their names and
  places, because tools and the check find them there.

### Where a fact goes

Ask in order:

1. Would a session go wrong without it? If not, don't store it.
2. Is it live state, or must it never be committed? Put it in an outside store; the README names the store.
3. Can git, the code or a command report it? Don't store it; name the command. If the value aids
   orientation, write its source and one dated observation.
4. Otherwise store it in one place in the bank. Everything else points there.

### Writing

- Verify each claim against a file, a command or git. Mark what you couldn't check ❓ and say what would
  confirm it.
- Write what is true now; history belongs in the log and git. Delete what is no longer true.
- Give every rule and decision its reason, and the event behind it if there was one. A rule without a
  reason can't be safely removed.
- Write a path a reader should open in backticks, without line numbers. Write a path that is gone, not yet
  created, or on another machine (`host:path`) without backticks; the check tests backticked paths and the
  targets of relative Markdown links.
  A backticked name with no slash is tested only if it ends in a file extension; write a product name
  that looks like a file, such as Node.js, without backticks.
  Patterns use angle brackets: `saves/<date>.json`.
- Write each date that can go stale as `(YYYY-MM-DD)`, in UTC (`date -u +%F`). No "Last updated" headers.
- State each rule once, with what to do instead and why. No capitals or repetition for emphasis.
- Write for a stranger: full sentences, full paths, no reference to a conversation.
- Never store secrets, tokens or personal details; say where they live.
- A procedure of more than one step becomes a committed script; the bank names the command.

### Size

- Limits are in the index, each with its reason. The maintainers decide any change.
- Near the limit, remove or relocate; never compress. Delete what is stale or unneeded, then move reasoning
  to a decision, directory conventions to that directory's `AGENTS.md`, procedures to scripts. Never cut
  sentences to fragments or drop a reason to make a file fit.
- An on-demand file over its limit usually holds two topics: split it.
- Wrap prose near 100 characters; a bullet may continue on indented lines. Git merges by line.
- Entries are found by file name. Never keep a list of them.

### Changes and conflicts

- Edit item by item. Never rewrite a whole file from memory; items get lost.
- In a merge conflict in a bank file, keep both sides' items, merge true duplicates, keep the newer date,
  then run the check.
- A check finding your work caused is yours to fix. One inherited from the default branch is reconcile work:
  tell the user and fix it on its own branch.
- Brief a subagent with the Hard rules, the bank files its task needs, what to return, and what is out of
  scope.

### Reconcile

When the user asks, when the check warns on size or old dates, or on the maintainers' schedule. A
warning already listed under Open questions as waiting on a person does not start one.

- Go through every file. For each item: is it still true, still needed, in the right place? Re-date,
  remove or move it.
- Do it on its own branch, run the check, and add a log entry saying what was removed and what moved.

---

## 6. The check

`scripts/check-memory.py` needs only Python 3 and git and is the same in every repo. It holds no limits;
it reads them from the index. It reads the default branch from git, asks the remote when the clone hasn't
recorded it, and says so when it can't determine it.

It relies on the bank's conventions, not on headings or layout: file names and locations from section 3,
entry names from section 4, backticked paths, relative Markdown links, `(YYYY-MM-DD)` dates, and the index
naming each file and folder with its limit as "<N> words".

- **Fails** (exit 1): a required file missing; a backticked path or relative link target that doesn't exist
  (log entries exempt);
  a file or folder missing from the index, or listed with no limit; an always-read file over its limit; a
  prose line over 200 characters; a misnamed entry; an `AGENTS.md` with no `CLAUDE.md` beside it.
- **Warns**: an undated status item, or one older than 14 days while the default branch has moved since;
  a work file on the default branch; merged work with no log entry, counted from the first commit that
  added a log entry; an always-read file near its limit, or an on-demand file over it (entries over
  their folder's limit are reported once per folder); another in-flight
  branch changing the same files.
- **Lists**: always-read file sizes and their total against the summed limits; every work file on every
  unmerged branch, with goal, author and age; branches awaiting merge (a log entry, no work file);
  unmerged branches with neither; decisions those branches change; decision titles; the newest log
  titles.

Everything about other branches is read from git when it runs; nothing is stored.

---

## 7. Generation steps

1. **Survey**: tree, manifests, CI, docs, README, existing agent instruction files, branches, remotes, and
   about the last 30 commits with authors. If a bank from an earlier version of this prompt exists, follow
   "Upgrading an earlier bank" below. If the repo keeps a memory of another kind, follow "Replacing
   another memory".
2. **Ask** the user, in one message, only what the survey could not answer, each with your recommendation:
   which agent tools the people use; memory in an outside store or earlier repo; where sessions run; how
   work is reviewed and merged; which actions need whose approval; which rules they have had to repeat.
   Continue with steps 3 and 4 while waiting. If unanswered, use your recommendation and list the
   question under Open questions.
3. **Find binding docs.** If the repo already covers something a bank file would hold, point to it instead
   of duplicating it.
4. **Baseline.** In a fresh worktree, run the setup, test and smoke commands that stay inside the repo.
   Never run one that deploys, publishes, migrates, deletes or needs credentials: mark it ❓ and make it
   a Hard rule candidate. Record failures under Known problems.
5. **Write the files** from section 4, following section 5.
6. **Add the check** at `scripts/check-memory.py`, run it, and fix every failure.
7. **Commit** on a branch and hand over the way the repo merges.
8. **Propose**, in your final reply to the user, not in the repo, with the exact change for each:
   enforcement for each Hard rule not enforced by a tool (prefer branch protection, required CI or
   permissions, which cover every tool); running the check at session start and in CI; a reconcile schedule; replacing
   facts in outside stores with pointers to the bank. Apply nothing unasked.
9. **Cold read.** A fresh session or subagent with no context starts from `AGENTS.md` and the check's
   output, and opens only what they point to. If you can't start one, ask the user to run it with these
   questions. It must answer:
   - What is the project, and what does it aim to achieve?
   - What works, what's next, and what is in flight?
   - What must I never do?
   - Why was one of the recorded decisions made?
   - How do I run it, and where does finished work go?
   - Where does a new gotcha go, and what do I do before merge?
   - What if the bank and the code disagree, or `notes.md` is nearly full?

   Fix every gap.

### Upgrading an earlier bank

Revise each file to match section 4, item by item, keeping every fact that is still true. The repo's own
decisions about where bank content lives stand (section 5, "Which source wins").

- Split a single log or decisions file into entries.
- Move an "In progress" list from `status.md` into work files.
- Replace an architecture tour with Purpose and Map. Call the README's file list the index.
- Replace line budgets with word limits set as in "Setting limits", restoring any reasons squeezed out
  to fit. Size from what each file must hold, not from what it holds now.
- Drop "Last updated" headers; date items instead.
- Remove pointers to copies of this prompt, and ask whether to delete the copies.
- Replace the earlier version of this check.

### Replacing another memory

A memory made by another system (a folder of agent docs, another memory format, tool rule files) is source
material, not a bank to revise.

- Map it first: for each of its files, which bank file holds that kind of content, and what section 4
  requires that it lacks.
- Move each fact that is still true to its home in the bank (section 5, "Where a fact goes"), then delete
  the old file or reduce it to a pointer. Tell the user what moved and what was dropped.
- A file that a binding doc or the maintainers say must stay is a binding doc: leave it unchanged, list it
  in the README and point to it instead of copying it.
- A check the repo already runs stays, and runs beside this one. Never drop a rule it enforces.

---

## 8. Definition of done

The bank is done only when every item below is true. Check each item yourself after the cold read. Then put
this list in your final reply to the user, with each item marked done plus its evidence (check output, a
quoted line, a file path), or not done plus the reason. Never call the bank finished while an item is not
done; finish it, or hand the remaining items to the user as open work.

### Files

- [ ] **Every init file exists.** `AGENTS.md`, `CLAUDE.md`, the four `memory-bank/` files,
      `scripts/check-memory.py`, one log entry, and a decision for each decision the survey or the user's
      answers revealed. Evidence: the check reports nothing missing.
- [ ] **Every limit is set for this repo.** Each index row has a limit and its reason; every file
      starts below its near line; the always-read total follows "Setting limits". Evidence: the check's
      size list and total, with no size warning.
- [ ] **Other agent instruction files are pointers.** Each one found in the survey now holds only its
      pointer to `AGENTS.md`, and every item it held is in the bank or reported to the user.

### `AGENTS.md`

- [ ] **The imports load.** The three import lines are each alone on a line, with no backticks, under a
      line telling the session to read them first. Evidence: quote the four lines.
- [ ] **Every Hard rule is complete.** Each states the rule, why, who approves exceptions, and what
      enforces it or that it is not enforced by a tool.
- [ ] **The protocol is this repo's.** Every step uses the repo's real commands, branch names and merge
      route, adapted as section 4.1 says if the repo doesn't merge pull requests from a shared remote. No
      placeholder such as `<branch>` or `<default>` is left. Evidence: search for `<` in `AGENTS.md`.

### Content

- [ ] **Every guide is satisfied.** Every item under each guide's Contains is present. An optional item
      (Environments, Outputs) is left out only because it doesn't apply.
- [ ] **Files carry their own rules.** `context.md`, `status.md`, `notes.md` and the README open with
      their Maintain notes.
- [ ] **The README is complete.** An index row for every bank file and folder, each with its limit in
      words and the reason; the terms, including near its limit and UTC dates; the entry guides; every
      rule in section 5 with its reason.
- [ ] **Every command was run.** Each command in `context.md` ran during the baseline with the result the
      bank describes. Failures are under Known problems. Commands you didn't run are marked ❓ with why.
- [ ] **Every claim is checked.** Each claim is verified or marked ❓ with what would confirm it. Status
      items carry today's date only if you checked them this session.
- [ ] **Nothing is copied.** No bank file restates a binding doc or describes how code works; the Map only
      says where to look.
- [ ] **The bank stands alone.** No file in the repo mentions this prompt, its sections or its file name.
      Evidence: search the repo for the prompt's file name and title.

### Proof

- [ ] **The check passes.** It exits 0. Every warning left is listed in your final reply with its reason.
- [ ] **The cold read passed.** A reader without this prompt answered every question in step 9 from the
      bank. List each question with the file that answered it. Any gap was fixed and the question asked
      again.
- [ ] **The bank is handed over.** It is committed on a branch and handed over the way the repo merges.
- [ ] **Enforcement is proposed.** Your final reply holds the step 8 proposals, each with its exact
      change: enforcement for every Hard rule not enforced by a tool, the check at session start and in CI,
      and a reconcile schedule.
