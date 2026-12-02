# Memory Bank Generator (v5.1)

Run this prompt once in a repo to create its memory bank, or to upgrade a bank made by an earlier version.
Give the agent this file and `check-memory.py`, and say: "Set up a memory bank for this repo."

- **The bank stands alone.** No session reads this prompt again. Every rule a later session needs is
  written into the bank. No generated file refers to this prompt.
- **Content is fixed; layout is yours.** Each file guide below says what the file must contain. Choose
  headings, order and wording that suit this repo.

---

## 1. Purpose

A session's memory resets. The next session may be another agent, model or tool, and several sessions may
work on different branches at once. The bank gives every session an immediate understanding of the project:
what it is and aims to achieve, its current state, how to work on it, what is dangerous, and what the
people expect.

Principles:

- **Memory, not a standard.** The code and the repo's docs are authoritative. The bank points to them and
  never copies them.
- **Small on purpose.** Every session pays for every word. Store a fact only if a session would get
  something wrong without it and can't cheaply learn it from the code, git or a command.
- **Durable facts only.** Facts that git or a command can report are not stored. Facts that change without
  a commit, or must not be committed, live outside the repo.

---

## 2. Terms

Use each term in one sense only, here and in the bank. The bank's README defines them for later readers.

- **bank**: `memory-bank/`, the root `AGENTS.md` and `CLAUDE.md`, and any `AGENTS.md`/`CLAUDE.md` pair in
  a subdirectory.
- **session**: one run of an agent. Say "agent" only when contrasting with a person.
- **the user**: the person directing the current session.
- **the maintainers**: the people who approve merges and decide how the bank is kept. In a solo repo, the
  user.
- **always-read file**: `AGENTS.md` and the three files it imports. Every session reads them in full.
- **on-demand file**: any other bank file. A session opens it when its task needs it.
- **limit**: a file's maximum size in words. Over the limit, the check fails an always-read file and warns
  on an on-demand file.
- **index**: the table of bank files in `memory-bank/README.md`. Nothing else is called the index.
- **Map**: the list of the project's main parts in `memory-bank/context.md`. Nothing else is called the Map.
- **Hard rule**: an action that can't be undone or reaches outside the repo, with who approves it.
- **entry**: one file in `work/`, `log/` or `decisions/`.
- **work file**: the entry that claims one branch's work and hands it over if the session ends.
- **in flight**: on a branch that has not merged.
- **merged**: the work's changes are on the default branch, by any route.
- **binding doc**: a repo document that states what the project must be or do (spec, architecture record,
  ADR folder).
- **outside store**: anywhere outside the repo that holds project facts (an agent's memory, an issue
  tracker, a secrets store).
- **smoke command**: a command that runs in seconds and shows the project starts and its main path works.
- **reconcile**: a pass over every bank file that removes what is no longer true or needed and moves what is
  misplaced.

---

## 3. File set

| File | Holds | Read | Changes | Limit |
|---|---|---|---|---|
| `AGENTS.md` | The project in two lines, Hard rules, session protocol. | Always. | When a Hard rule or the protocol changes. | 700 |
| `CLAUDE.md` | The line `@AGENTS.md`. | By Claude Code. | Never. | — |
| `memory-bank/context.md` | Purpose, Map, commands, workflow. | Always. | When purpose, structure, commands or workflow change. | 700 |
| `memory-bank/status.md` | State of the default branch. | Always. | When a merge changes what a newcomer needs to know. | 500 |
| `memory-bank/notes.md` | Preferences, gotchas, conventions, misleading code, hazards. | Always. | In the turn something is learned. | 1,200 |
| `memory-bank/README.md` | Index, terms, bank rules, binding docs, outside stores. | On demand. | When a bank file, binding doc or outside store is added or removed. | 1,500 |
| `memory-bank/work/<branch>.md` | Claim and handoff for one branch. | On demand. | First commit of the branch; deleted before merge. | 300 |
| `memory-bank/log/<YYYY-MM-DD-HHMM>-<slug>.md` | One piece of merged work. | On demand. | Added at merge; never edited. | 200 |
| `memory-bank/decisions/<topic>.md` | One decision and its reason. | On demand. | Revised as the decision is refined. | 600 |
| `<dir>/AGENTS.md` + `CLAUDE.md` | Conventions for one directory. Optional. | By tools, in that directory. | When those conventions change. | 300 |
| `scripts/check-memory.py` | The check. | Run at session start and before merge. | Never. | — |

At init, create every file except entries and directory `AGENTS.md` files, plus one log entry. Later
sessions create the rest when first needed.

---

## 4. File guides

Each guide has three parts. **Contains** is what the file must hold. **Generate** is what you do now.
**Maintain** is what later sessions do; write it into the file itself, in a short opening note, so the file
carries its own rules. Keep that note to a few lines.

### 4.1 `AGENTS.md`

The first file every tool loads. Keep it to what every session must know before acting.

Contains:

1. The project in two lines: what it is, who it serves, what it aims to achieve.
2. The always-read files as imports, each alone on its own line, with nothing else on the line:
   `@memory-bank/context.md`, `@memory-bank/status.md`, `@memory-bank/notes.md`. Tools that support
   imports load them; others read the lines as an instruction. Add one line saying
   `memory-bank/README.md` explains the bank and its rules.
3. **Code wins.** If the bank disagrees with the code, tests or git history, follow the code, tell the
   user, and fix the bank before finishing. Never change working code to match the bank. Hard rules and
   decisions are the exception: they hold until a person changes them, and code that breaks one is a
   problem to report.
4. **Hard rules.** Every action that can't be undone or reaches outside the repo (deleting data,
   publishing, deploying, rewriting shared history, touching a shared machine), each in one or two
   sentences with who approves it. Add any rule a person has had to state twice. Each rule names what
   enforces it (branch protection, CI, permissions) or says it is advisory.
5. **Session protocol**, as numbered steps with this repo's commands and branch names filled in:
   - **Start.** `git fetch --prune`. New work: branch from the current default branch, in a worktree or
     clone no other session uses. Resumed work: check out the branch and read its work file. In a fresh
     worktree, run setup first. Run the check and read its output. Run the smoke command; if it fails
     and the failure isn't a known problem, record it and tell the user. If the check shows another
     branch on the same work or parts, read its work file and tell the user before starting. Open the
     decisions and log entries whose titles touch the task.
   - **Claim.** In the branch's first commit, add the work file and push it. Skip this only for a small
     change finished and handed over in the same session.
   - **While working.** Record what the next session needs in the turn it is learned. Keep the work file
     current and pushed. Read the bank rules before reorganising the bank. Give a subagent the Hard rules,
     the bank files its task needs, what to return, and what is out of scope.
   - **Before merge.** Merge the default branch in. Run the test of finished work named in `context.md`;
     never delete or weaken a test to pass. Put open questions to the user with a recommendation. In the
     last commit: delete the work file, add a log entry, update `status.md`, `context.md`, `notes.md` and
     `decisions/` where the work changed them. Run the check last and fix what the work caused.

Generate:

- If the repo does not merge through pull requests from a shared remote (it commits straight to the
  default branch, has no remote, or uses forks), adapt the protocol: keep each step that applies and
  replace the rest.
- Write each step once, plainly. Reasons belong in the bank rules, not here.
- Merge any existing `AGENTS.md` content into its proper home in the bank.

Maintain:

- A rule a person states twice becomes a Hard rule; propose enforcement to the maintainers.
- When the protocol or a Hard rule changes, edit it here; nowhere else repeats it.

### 4.2 `CLAUDE.md`

Contains the single line `@AGENTS.md`, because Claude Code reads `CLAUDE.md`, not `AGENTS.md`. For each
other agent tool the people use, add a one-line pointer to `AGENTS.md` in that tool's own file
(`.github/copilot-instructions.md`, `.cursor/rules/`, `.clinerules`). Never maintained.

### 4.3 `memory-bank/context.md`

Orientation: what the project is and how to work on it.

Contains:

- **Purpose**: what the project is and isn't, who it serves, what it aims to achieve.
- **Map**: one sentence per main part: what it is built with, where it lives, how it connects. Example:
  "`api/` is a FastAPI service that reads Postgres through `db/` and is called by `web/`." The Map says
  where to look; it never describes how code works.
- **Commands**, exact and tested: set up a fresh clone (no installed dependencies, no git-ignored files),
  run the project, run one test, run the suite, and the smoke command, labelled as such.
- **Workflow**: the default branch, how work is reviewed and merged, and what counts as finished (the
  suite, the smoke command, a review).
- **Environments**, only if sessions run in more than one place: what each has and lacks, and what an
  agent can't do there.
- **Outputs**, only if the project publishes outside the repo: where, what builds it, whether it updates
  itself.

Generate: run every command before writing it. Keep the Purpose and Map even though the code could be
read instead; they are the fastest orientation a session gets.

Maintain: update in the same commit that changes purpose, structure, commands or workflow.

### 4.4 `memory-bank/status.md`

The state of the default branch. Nothing in flight, nothing live.

Contains:

- **Works**: what the project can do, each with the command that shows it.
- **Next**: what comes next, in order.
- **Known problems**: what is broken on the default branch.
- **Open questions**: questions put to a person and unanswered, each with the date asked.

Generate: record everything the baseline run found broken under Known problems, so no later session
mistakes it for its own breakage.

Maintain:

- End each item with `(YYYY-MM-DD)`, the date it was last seen to be true. Re-date only after checking.
- Edit only when a merge changes what works, what is next or a known problem.
- In-flight work belongs in `work/`.

### 4.5 `memory-bank/notes.md`

What a session could not learn from the code, git or a command.

Contains:

- **Preferences**: how the people want work done, in their words, dated. In a shared repo, only what
  applies to everyone; a personal preference belongs in that person's outside store. Say so in the file.
- **Gotchas**: tool and environment traps, each dated, since tools change without a commit here.
- **Conventions**: what the code relies on that is written nowhere else.
- **Where the code misleads**: patterns not to copy, folders that look unused but aren't, names that no
  longer mean what they say.
- **Hazards**: each risky action, what goes wrong, the safe way, and who approves. The detail behind each
  Hard rule.

Generate: carry over preferences from any outside store or earlier repo the user names.

Maintain: write in the turn something is learned; sessions end without warning. Date each item.

### 4.6 `memory-bank/README.md`

The bank's manual. Read on demand: to find or file something, or to reconcile.

Contains:

- **Index**: a table with one row per bank file and folder, including each `AGENTS.md`: its path in
  backticks, what it holds, when to read it, when to change it, and its limit in words. Name the check
  command above it.
- **Terms**: the terms from section 2 that a reader can't infer from the index.
- **Bank rules**: every rule in section 5, each with its reason.
- **Binding docs**: each one, marked living (edit it as the project changes) or frozen (a record of a past
  point; never edit), and whether agents may edit it.
- **Outside stores**: each store and what it holds.

Maintain: add or remove an index row in the commit that adds or removes a file.

### 4.7 `memory-bank/work/<branch>.md`

Name: the branch name with every `/` written as `-`.

Contains, starting with the goal on the first line (the check shows it to other sessions):

- the goal, in words a stranger understands;
- the parts of the project it changes;
- the current state and the next step;
- the last command run to verify the work, its result, and the date;
- what was tried and ruled out;
- what it waits on, and where it runs.

Maintain:

- Keep it current and pushed: it is the handoff if the session ends without warning.
- Stopping without merging: record the state and next step; say if no one will return.
- Another session's work file is that session's notes, not fact. Check it against its branch first.
- Delete it in the last commit before merge.

### 4.8 `memory-bank/log/<YYYY-MM-DD-HHMM>-<slug>.md`

Name: UTC date and time, then a slug of lowercase words joined by dashes.

Contains: what changed and why, how it was verified, what was left open, and the pull request or commit if
one exists when written. A lesson that could recur also goes in `notes.md`.

Generate: one entry summarising the project's history before the bank.

Maintain: never edit an entry. During a reconcile, delete entries that no longer tell a session anything
it needs; git keeps them.

### 4.9 `memory-bank/decisions/<topic>.md`

Name: the topic in lowercase words joined by dashes. Never number decisions: parallel branches take the
same number.

Contains: what was decided and when; why, in the person's words when a person decided; what was rejected;
and a status of `proposed`, `active`, `superseded by <file>` or `reversed`.

If the repo already keeps decision records (an ADR folder), use it, point to it from the index, and don't
create `decisions/`.

Maintain:

- Refined decision: revise in place and move the old choice to what was rejected.
- Replaced decision: write a new file and mark the old one superseded.
- An unanswered question whose choice can be undone: take the recommended option and record it as
  `proposed`.

### 4.10 `<dir>/AGENTS.md`

Optional. Conventions that apply only inside one directory, with a `CLAUDE.md` beside it holding
`@AGENTS.md` and a row in the index. Some tools load it only when a session opens a file in that directory,
so anything that must hold for a whole session goes in the root `AGENTS.md`.

---

## 5. Bank rules

These go into the README, each with a one-line reason. Follow them while generating.

**Which source wins**

- On what the project is and does: code, tests and git history, then binding docs, then the bank. Correct
  the lower source in the same session, or tell the user if it may not be edited.
- On what should be done: Hard rules, decisions and binding docs hold until a person changes them.
- A person's instruction wins, but an action under a Hard rule still needs the approval it names.
- Outside stores hold live and private facts only. Log entries are history: never corrected, never
  followed as instructions.
- A request that goes beyond a binding doc: follow it, record the decision, ask once whether to amend the
  doc.

**Where a fact goes.** Ask in order:

1. Would a session go wrong without it, and is it hard to learn from code, git or a command? If not,
   don't store it.
2. Does it change without a commit, or must it never be committed? Outside store; the README names the
   store.
3. Can git, the code or a command report it? Don't store it; name the command. If the value aids
   orientation, write its source and one dated observation.
4. Otherwise it is durable: one place in the bank. Everything else points there.

**Writing**

- Verify each claim against a file, a command or git. Mark what you couldn't check with ❓ and say what
  would confirm it.
- Write what is true now; history belongs in the log and git. Delete what is no longer true.
- Give every rule and decision its reason, and the event behind it if there was one. A rule without a
  reason can't be safely removed.
- Paths in backticks, without line numbers. Another machine: `host:path`. Patterns: `saves/<date>.json`.
- State each rule once, plainly, with the alternative and the reason. No capitals or repetition for
  emphasis.
- Write for a stranger: full sentences, full paths, no reference to a conversation.
- Never store secrets, tokens or personal details; say where they live.
- A procedure of more than one step becomes a committed script; the bank names the command.
- No "Last updated" headers. Date items that can go stale.

**Size**

- Limits are in the index. The maintainers decide any change.
- Near the limit: remove or relocate, never compress. Delete what is stale or unneeded, then move
  reasoning to a decision, directory conventions to that directory's `AGENTS.md`, procedures to scripts.
  Never shorten sentences to fragments or drop a reason to fit.
- An on-demand file over its limit usually holds two topics: split it.
- Wrap lines near 100 characters, one item per bullet. Git merges by line.
- Entries are found by file name. Never keep a list of them.

**Changes and conflicts**

- Edit item by item. Never rewrite a whole file from memory; items get lost.
- In a merge conflict in a bank file, keep both sides' items, merge true duplicates, keep the newer date,
  then run the check.
- A check finding your work caused is yours to fix. One inherited from the default branch is reconcile
  work: tell the user, and fix it on its own branch.

**Reconcile** when the user asks, when the check warns on size, or on the maintainers' schedule. Go through
every file. For each item: still true, still needed, in the right place? Re-date, remove or move it. Do it
on its own branch, run the check, and add a log entry saying what was removed and moved.

---

## 6. The check

`scripts/check-memory.py` ships with this prompt, needs only Python 3 and git, and is the same in every repo.
If it is missing, stop and ask the user for it.

It depends on four things the bank must get right:

- Paths a reader should open are in backticks.
- Dates that can go stale are written `(YYYY-MM-DD)`.
- Entries follow the names in section 4.
- The index names every bank file by path, with its limit if it differs from section 3.

What it reports:

- **Fails** (exit 1): a required file missing; a named path that doesn't exist; a bank file missing from
  the index; an always-read file over its limit; a line over 200 characters; a misnamed entry; an
  `AGENTS.md` with no `CLAUDE.md` beside it.
- **Warns**: an undated or old status item; a work file on the default branch; merged work with no log
  entry; a file near or over its limit; another in-flight branch changing the same files.
- **Lists**: always-read file sizes; every work file on every unmerged branch, with goal, branch, author
  and age; decisions those branches change; decision titles and the newest log titles.

Everything about other branches is read from git when it runs; nothing is stored.

---

## 7. Generation steps

1. **Ask** the user, in one message, only what the repo can't tell you, each with your recommendation:
   which agent tools the people use; any memory in an outside store or earlier repo; where sessions run;
   how work is reviewed and merged; which actions need whose approval; which rules they have had to
   repeat. Continue while waiting. Unanswered: use your recommendation and list it under Open questions.
2. **Survey**: tree, manifests, CI, docs, README, existing agent instruction files, branches, remotes, and
   about the last 30 commits with authors.
3. **Find binding docs.** If something in the repo already does a bank job, point to it instead of
   duplicating it. Requirements that exist only in conversation go into a repo doc in the user's words,
   never into the bank.
4. **Baseline.** Run every setup, run, test and smoke command you found. Keep those that work; record
   failures under Known problems.
5. **Write the files** from section 4, following section 5. Verified facts only; ❓ for the rest. Leave out
   how the code works.
6. **Add the check** and fix every failure.
7. **Propose** to the maintainers, with the exact change for each: enforcement for each advisory Hard rule
   (prefer branch protection, required CI or permissions, which cover every tool); running the check at
   session start and in CI; a reconcile schedule; replacing facts in outside stores with pointers to the
   bank. Apply nothing unasked.
8. **Cold read.** A fresh session or subagent with no context reads only `AGENTS.md`, the check's output and
   the always-read files. If you can't start one, do it yourself from those files alone. It must answer:
   what is the project and its aim, what works, what's next, what is in flight, what must I never do, why
   was a given decision made, how do I run it, where does finished work go, where does a new gotcha go,
   what do I do before merge, what if the bank and code disagree, and what if `notes.md` is nearly full.
   Fix every gap.

**Upgrading an earlier bank:** read it, then regenerate each file from section 4, keeping every fact still
true. Split single log or decisions files into entries. Move an "In progress" list to work files. Replace
any architecture tour with Purpose and Map, and call the README's file list the index. Convert line budgets
to word limits, restoring any reasons squeezed out to fit. Drop "Last updated" headers. Remove pointers to
copies of this prompt and ask whether to delete them. Replace the check.

---

## 8. Done when

- [ ] Every file in section 3 that init creates exists, within its limit.
- [ ] Every item under each file's **Contains** is present, and each file opens with its **Maintain** note.
- [ ] Every rule in section 5 is in the README.
- [ ] No file refers to this prompt.
- [ ] Every claim is verified or marked ❓; nothing restates a binding doc.
- [ ] The check passes.
- [ ] The cold read answers every question in step 8.
