# Memory Bank: Generation Prompt (v5)

> **What this is.** A project-agnostic prompt that an AI coding agent runs once, to create a memory bank
> in a repo or to upgrade one made by an earlier version. Give the agent this file and `check-memory.py`
> and say: "Set up a memory bank for this repo."
>
> **The finished bank stands alone.** No later session reads this prompt. Everything a later session
> needs in order to use and maintain the bank must be written into the bank's own files, and nothing you
> generate may refer back to this prompt.
>
> **You decide the layout.** This prompt says what each file must carry. Headings, order and wording are
> yours to choose for this repo, so that the files read naturally here. The one exception is the short
> list of forms the check reads, under "Forms the check reads". Keep those exactly.

---

## What you are building

An agent's memory resets between sessions. The next session may be a different agent, model or tool, with
no chat history, and several sessions may be working at once on different branches. The memory bank is a
small set of Markdown files that gives any of them an immediate, clear understanding of the project: what
it is and what it is trying to achieve, what state it is in, how to work on it, what is dangerous, and
what the people expect.

It is memory, not a standard. The repo's code and docs say what is true. The bank points to them and
never copies them.

It is small on purpose. Every session pays for every word it reads. A line earns its place when the next
session would get something wrong without it and couldn't cheaply learn it from the code, from git or by
running a command. Purpose, goals, state, decisions, hazards and exact commands pass that test. An account
of how the code works does not.

---

## Words this prompt and the bank use

Use these words with exactly these meanings, in this prompt and in every file you write. The bank defines
them for later sessions in its README (see the bank rules below).

| Word | Meaning |
|---|---|
| bank | The `memory-bank/` folder, the root `AGENTS.md` and `CLAUDE.md`, and any `AGENTS.md` and `CLAUDE.md` pair in a directory. |
| session | One run of an agent, from its first message to its last. "Agent" is used only to contrast with a person. |
| the user | The person directing the current session. A session tells the user things and asks the user questions. |
| the maintainers | The people who approve merges and decide how the bank is kept. In a one-person repo, the user. |
| always-read file | A file every session reads without choosing to: `AGENTS.md` and the three files it imports. |
| on-demand file | Every other bank file. A session opens it when its task needs it. |
| limit | A file's size in words. Over the limit, the check fails for an always-read file and warns for an on-demand file. |
| index | The table in `memory-bank/README.md` that lists every bank file and folder. Nothing else is called the index. |
| Map | The list of the project's main parts in `memory-bank/context.md`. Nothing else is called the Map. |
| Hard rule | An action that can't be undone or that reaches outside the repo, with who approves it and what enforces the rule. Kept in `AGENTS.md`. |
| bank rules | The rules for writing and maintaining the bank. Kept in `memory-bank/README.md`. |
| session protocol | What every session does at the start, while working and before a merge. Kept in `AGENTS.md`. |
| entry | One file in `memory-bank/work/`, `memory-bank/log/` or `memory-bank/decisions/`. |
| work file | The entry in `work/` that claims one branch's work and hands it off if the session ends. |
| in flight | Work on a branch that has not merged. |
| merged | The work's changes are on the default branch, however they got there. |
| binding doc | A document in the repo that states what the project must be or do: a spec, an architecture record, an ADR folder. |
| outside store | Anywhere outside the repo that holds facts about the project: an agent platform's memory, an issue tracker, a secrets store. |
| smoke command | A command that takes seconds and shows the project starts and its main path works. |
| reconcile | A pass over every bank file to remove what is no longer true or needed and move what is in the wrong place. |
| the check | `scripts/check-memory.py`: one command that tests the bank and lists the work in flight. |

---

## The file set

| File | Holds | Read | Changes | Limit (words) |
|---|---|---|---|---|
| `AGENTS.md` | The file every tool loads first: the project in two lines, the Hard rules, and the session protocol. | Every session, in full. | When a Hard rule or the protocol changes. | 700 |
| `CLAUDE.md` | The single line `@AGENTS.md`, because Claude Code reads only `CLAUDE.md`. | Loaded by Claude Code. | Never. | none |
| `memory-bank/context.md` | Orientation: purpose and goals, the Map, the exact commands, how work flows. | Every session, in full. | When purpose, structure, commands or flow change. | 700 |
| `memory-bank/status.md` | The state of the default branch: what works, what is next, known problems, open questions. | Every session, in full. | When a merge changes what a newcomer needs to know. | 500 |
| `memory-bank/notes.md` | What no session could guess: the people's preferences, gotchas, unwritten conventions, where the code misleads, hazards. | Every session, in full. | In the turn a session learns something. | 1,200 |
| `memory-bank/README.md` | The bank's manual: the index, the bank rules, the binding docs, the outside stores. | When a session needs to find or file something, or to reconcile. | When a bank file, binding doc or outside store is added or removed. | 1,500 |
| `memory-bank/work/<branch>.md` | The claim on one branch's work and its handoff. | When the check shows it overlaps a session's work, or when resuming that branch. | Added in the branch's first commit. Deleted in the commit that makes the work ready to merge. | 300 |
| `memory-bank/log/<YYYY-MM-DD-HHMM>-<slug>.md` | One piece of merged work, as a handoff to later sessions. | When its title touches the task. | Added when work merges. Never edited. | 200 |
| `memory-bank/decisions/<topic>.md` | One decision and its reason. | When its title touches the task. | Revised in place as the decision is refined. | 600 |
| `<dir>/AGENTS.md`, with a `CLAUDE.md` beside it | Conventions and gotchas that apply only inside one directory. Optional. | By tools, when a session works in that directory. | When a convention for that directory changes. | 300 |
| `scripts/check-memory.py` | The check. | At the start of every session and before every merge. | Never. It is the same file in every repo. | none |

At init you create `AGENTS.md`, `CLAUDE.md`, the four files directly in `memory-bank/`, one log entry and
the check. Later sessions create a work file, a decision or a directory's `AGENTS.md` when one is first
needed.

---

## What each file must carry

Each table lists what the file must carry. Lay it out in whatever headings and order read best for this
repo. Every always-read file opens with one or two sentences saying what belongs in it and what doesn't,
so that a session adding to it later knows without opening anything else.

### `AGENTS.md`

| Must carry | What it says |
|---|---|
| The project | Two lines: what it is, who it is for, and what it is trying to achieve. |
| The bank's files | The three always-read files as imports, one per line: a line holding only `@memory-bank/context.md`, then `@memory-bank/status.md`, then `@memory-bank/notes.md`, with nothing else on those lines. Tools that support imports load these files at session start and again after compacting a long conversation. Other tools read the lines as an instruction to read the files. Say once that `memory-bank/README.md` explains the bank and its rules. |
| The code wins | The bank describes the project; it does not override it. If the bank disagrees with the code, tests or git history as they are now, follow the code, tell the user, and correct the bank before finishing. Never change working code to match the bank. A Hard rule or a decision is different: it stands until a person changes it, and code that breaks one is a problem to report, not a reason to rewrite the rule. |
| Hard rules | Every action that can't be undone or that reaches outside the repo (deleting data, publishing, deploying, rewriting shared history, touching a shared machine), each in one or two sentences with who approves it. Also any rule a person has had to state twice. Each rule ends with what enforces it ("Enforced by branch protection.") or says `advisory` if nothing does. A session that reads only this file must still not do the irreversible thing. The detail behind each rule goes under Hazards in `notes.md`. |
| Start of a session | Run `git fetch --prune`. For new work, branch from the current default branch in a worktree or clone no other session is using; to resume work, check out its branch and read its work file. In a fresh worktree, run the setup command first. Run the check and read everything it prints. Run the smoke command before changing anything; if it fails and the failure isn't under Known problems, add it there and tell the user. If the check shows another branch doing the same work or changing the same parts, read its work file and tell the user before starting. Open the decisions and log entries whose titles touch the task. |
| The work file | In the branch's first commit, add `memory-bank/work/<branch>.md`, with any `/` in the branch name written as `-`, and push it at once: a claim that exists on one machine protects nothing. Keep it current and pushed, since it is the handoff if the session ends without warning; a session that stops without merging leaves the state and the next step in it. A small change that will be finished and handed over for merge in the same session needs no work file. Another session's work file is that session's notes, not fact: check it against its branch before building on it. |
| While working | Write down what the next session would need in the turn it is learned, because sessions end without warning: a preference, gotcha or hazard in `notes.md`, a decision in `decisions/`. Read the bank rules in `memory-bank/README.md` before adding to, trimming or reorganising the bank. Give a subagent the Hard rules, the paths of the bank files its task needs, what to hand back, and what is out of its scope. |
| Before a merge | Merge the current default branch in. Run what `context.md` names as the test of finished work, and don't ask for a merge while it fails; never delete or weaken a test to make it pass. Put open questions to the user, each with a recommendation. Then, in the last commit before the merge, write the bank as it will read after the merge: delete the work file, add one log entry, and update `status.md`, `context.md`, `notes.md` and `decisions/` only where the work changed what they say. Run the check last and fix every failure the work caused. |

This is the session protocol for a repo that merges through pull requests from a shared remote. If this
repo works another way (work goes straight onto the default branch, there is no remote, or people push to
forks), write the protocol as it applies here: keep every step that can apply and say what a session does
instead of the others.

`AGENTS.md` has a small limit because every session reads it. State each step once, plainly, with the
repo's own commands and branch name filled in, and leave the reasons for the bank rules, where they are
written once.

### `memory-bank/context.md`

| Must carry | What it says |
|---|---|
| Purpose | What the project is and isn't, who it is for, and what it is trying to achieve. |
| Map | One sentence for each main part of the project: what it is built with, where it lives, and how it connects to the other parts. For example: "`api/` is a FastAPI service that reads Postgres through `db/` and is called by `web/`." The Map tells a session where to look. It is not a tour of the code. |
| Commands | Exact and tested: set up a fresh clone (a new worktree has no installed dependencies and none of the git-ignored files), run the project, run one test, run the whole suite, and the smoke command, named as such. |
| Flow | The default branch, written as ``Default branch: `<name>` ``; where pull requests go and how they are reviewed and merged; what judges work finished (the suite, the smoke command, a review). |
| Environments | Only if sessions run in more than one place, the user's own machine included: what each place has and lacks, what an agent can't do there, and what a person does instead. |
| Outputs | Only if the project publishes anything outside the repo: where it lives, what builds it, and whether it updates itself. |

### `memory-bank/status.md`

The file opens by saying that it holds the state of the default branch only, that every item ends with
the date it was last seen to be true, and that work in flight lives in `work/`, not here.

| Must carry | What it says |
|---|---|
| Works | What the project can do, each with the command that shows it. |
| Next | What comes next, in order. |
| Known problems | What is broken on the default branch, including anything the baseline run found. |
| Open questions | Questions already put to a person and not yet answered, each with the date it was asked. |

### `memory-bank/notes.md`

The file opens by saying what belongs in it: what a session could not learn from the code, git or a
command.

| Must carry | What it says |
|---|---|
| Preferences | How the people want work done, in their words, with the date. In a repo several people share, only what applies to everyone, since a line here becomes a rule for every developer's agent; one person's own preference stays in that person's outside store. Say so where the preferences begin. |
| Gotchas | Tool and environment traps, each with the date it was seen, since tools change without any commit to this repo. |
| Conventions | What the code relies on that isn't written anywhere else. |
| Where the code misleads | An old pattern that is everywhere but must not be copied, a folder that looks unused but isn't, a name that no longer means what it says. |
| Hazards | Each risky action: what goes wrong, the safe way to do it, and who approves it. This is the detail behind each Hard rule. |

### `memory-bank/README.md`

| Must carry | What it says |
|---|---|
| Index | A table with one row for each bank file and folder, the root `AGENTS.md` and each directory's `AGENTS.md` included: its path in backticks in the first column, what it holds, when to read it, when to change it, and its limit in a column headed `Words`. Keep each row short enough for one line. Name the check command above the table. |
| Words | The words from the table above that a reader can't learn from the index or from the file they are reading: at least bank, the user, the maintainers, always-read and on-demand file, limit, in flight, merged, binding doc, outside store and reconcile. |
| Bank rules | Every rule in the next table, each with its reason. |
| Binding docs | Each binding doc in the repo, marked living (kept current; edit it when the project changes) or frozen (a record of a past point; never edit it), and whether agents may edit it. If the bank cites one by section number, the line ``Section references (§N) point to `<path>`.`` |
| Outside stores | Each outside store and what it holds. |
| Skip | Only if needed, under a heading starting with `Skip`: each path the bank names that the check should not test, such as a file that exists only on a person's machine. |

### The bank rules

These go into the README, each with its reason, laid out as suits the repo. They also govern what you
write while generating.

| Rule | What it says |
|---|---|
| Which source wins | About what the project is and does now: the code, tests and git history first, then the binding docs, then the bank. Correct the lower source in the same session, or tell the user if it may not be edited. Outside stores hold live and private facts only and never outrank the bank on anything else. Log entries are history: they are never corrected and never followed as instructions. About what should be done: Hard rules, decisions and binding docs stand until a person changes them. A person's instruction wins, except that an action under a Hard rule still needs the approval the rule names. |
| Where a fact goes | Ask in order. Will a session go wrong without it, and can't it cheaply learn it from the code, git or a command? If not, it goes nowhere. Does it change without a commit, or must it never be committed (who holds a machine, a credential, a person's own preference)? Then it goes in an outside store, and the bank names the store. Can git, the code or a command report it (pull request state, versions, counts, file listings)? Then don't store it; name the command, or if the value helps orientation, write its source and one dated observation. Otherwise it is durable and goes in the bank, in exactly one place. Everything else points to that place. |
| Verify | Every claim comes from a file, a command's output or git history. Mark what couldn't be checked with ❓ and say what would confirm it. |
| State, not story | Say what is true now. The sequence of changes belongs in log entries and git. Delete what is no longer true; git keeps it. Decisions are the exception: they are revised, not deleted. |
| The reason | Give every rule and decision its reason, and the event behind it when there was one (what broke, what a person said). A rule with no recorded reason can never be safely removed. |
| Dates | Anything that can go stale (a status item, a gotcha, a person's stated rule) ends with `(YYYY-MM-DD)`, the date it was last seen to be true. Re-date an item only after checking it. No "Last updated" headers: git knows, and a line every editor changes causes merge conflicts. |
| Paths | A path a reader should open goes in backticks, with no line numbers; the check tests that it exists. A path on another machine is written `host:path`. An example or pattern uses angle brackets, as in `saves/<date>.json`. |
| Plain rules | State each rule once, with what to do instead and why: "Don't push to `main`; open a pull request, because `main` deploys on push." No capitals, "IMPORTANT" or repetition for emphasis. |
| Write for a stranger | Full sentences, full paths, nothing that needs the conversation it came from. The next reader may be a smaller model with none of your context. |
| Secrets | Never store secrets, tokens or personal details. Say where they live. |
| Procedures are scripts | If something takes more than one step, commit a script and name its command in the bank. |
| Limits | Each file's limit is in the index. Raising one is the maintainers' decision. |
| Remove or relocate, never compress | When a file nears its limit, first delete what is no longer true or no longer needed. Then move what has a better home: the reasoning behind a rule to a decision, one directory's conventions to an `AGENTS.md` there, a procedure to a script, reference material to a doc the bank points to. Never cut sentences to fragments, drop a rule's reason, pack items into one line or abbreviate to make a file fit. An on-demand file past its limit usually holds two topics: split it. |
| Short lines | Git merges line by line. Wrap prose near 100 characters and keep one item to one bullet. The check fails a line over 200 characters. |
| Edit items, not files | Change the bank item by item. Never rewrite a whole file from memory of it: items get lost. |
| Entries are found by name | Entries are found by their file names. Never keep a list of entries anywhere, the index included. |
| Work file | Named for its branch, with `/` written as `-`. Its first line is the goal, in words a stranger understands; the check prints it to every other session. Then the parts of the project it changes, the current state, the next step, the last command run to check the work and what it showed (with the date), what was tried and ruled out, what it waits on, and where it runs. |
| Log entry | Named `<YYYY-MM-DD-HHMM>-<slug>.md` in UTC, with a slug of lowercase words joined by dashes. What changed and why; how it was verified; what was left open; the pull request or commit if one exists when it is written. A lesson that could recur also goes in `notes.md`. |
| Decision | Named for its topic in lowercase words joined by dashes, never numbered, since two branches will take the same number. What was decided and when; why, in the person's words when a person made the call; what was rejected. A line `Status:` followed by `proposed`, `active`, `superseded by <file>` or `reversed`. Revise it in place when the same decision is refined, moving the old choice to what was rejected. When a different decision replaces it, write the new one in its own file and mark the old one superseded. |
| Directory rules | A convention for one directory goes in an `AGENTS.md` there, with a `CLAUDE.md` beside it holding the line `@AGENTS.md`, and a row in the index. Some tools reload a directory's file only when a session next opens a file in that directory, so anything that must hold for the whole session goes in the root `AGENTS.md`. |
| A rule a person states | Goes under Preferences in `notes.md` in their words, with the date. The second time a person states it, it becomes a Hard rule, and a session proposes enforcement to the maintainers. A session never changes repo or tool settings unasked. |
| Fixing what the check reports | A finding a session's own work caused is that session's to fix. A finding it inherited from the default branch is reconcile work: tell the user, and fix it on its own branch rather than inside unrelated work, so that parallel sessions don't all make the same edit. |
| Unanswered questions | A question the user hasn't answered goes under Open questions in `status.md` with the date it was asked. If the choice can be undone and the work needs it, take the recommended option and record it as a `proposed` decision. |
| Requests beyond a binding doc | Follow the user's request, record the decision, and ask the user once whether to amend the doc. |
| Conflicts in the bank | When a bank file conflicts in a merge, keep every item from both sides, merge only true duplicates, keep the newer date, then run the check. |
| Reconcile | When the user asks, when the check warns about a file's size, or on the schedule the maintainers set. Go through every file, not only the latest change. For each item ask: is it still true, still needed, in the right home? Re-date it, remove it or move it. Delete log entries that no longer tell a session anything it needs; git keeps them. Do it on its own branch, then run the check and add a log entry saying what was removed and what moved where. |

### Entries in the bank's folders

The work file, log entry and decision rules above say how each is named and what it holds. The folders
may be empty at first. If the repo already keeps decision records (an ADR folder), point to it from the
index and don't create `decisions/`. A changelog does not replace `log/`: a log entry is a handoff to
the next session, not a release note.

---

## Forms the check reads

The shipped check reads these forms. Write them exactly, and carry this list into the README, saying that
a form may be changed only together with the check.

| Form | Where |
|---|---|
| The index is a Markdown table whose first column holds each path in backticks, with limits in a column headed `Words`. | `memory-bank/README.md` |
| A heading starting with `Skip` for paths the check must not test. | `memory-bank/README.md` |
| ``Section references (§N) point to `<path>`.`` | `memory-bank/README.md`, only if the bank uses `§N` |
| ``Default branch: `<name>` `` | `memory-bank/context.md` |
| A heading `## Hard rules`, and each rule containing "enforced" or `advisory`. | `AGENTS.md` |
| The three imports, each alone on its line. | `AGENTS.md` |
| The headings Works, Next, Known problems and Open questions. | `memory-bank/status.md` |
| `(YYYY-MM-DD)` at the end of a dated item. | Any bank file |
| A line starting `Status:`. | Each decision |
| The entry names given in the bank rules. | `work/`, `log/`, `decisions/` |

---

## How to generate the bank

1. **Ask** the user, in one message, only what the repo can't tell you, each with your recommendation, and
   carry on while you wait: which agent tools the people use; whether memory exists in an outside store or
   an earlier repo; where sessions run; how work is reviewed and merged; which actions need whose
   approval; and which rules they have had to repeat to agents. If no answer comes, use your
   recommendations and list them under Open questions.
2. **Survey** the repo: tree, manifests, CI, existing docs, the README, any existing `AGENTS.md`,
   `CLAUDE.md` or other agent instruction files, branches and remotes, and the last 30 or so commits and
   their authors.
3. **Find the binding docs** that already exist. If the repo already has something doing one of the
   bank's jobs, point to it from the index instead of creating the bank's version; never keep two. If
   requirements exist only in conversation, write them into a doc in the repo in the user's words. The
   bank is never their home. Keep what existing agent instruction files say that is still true, moved to
   its home in the bank.
4. **Run the baseline.** Run every setup, run, test and smoke command the survey found. Keep only the
   commands that work, or record the failure under Known problems, so that no later session mistakes it
   for its own breakage.
5. **Write the files** from the tables above, following the bank rules as you go. Use verified facts only,
   and ❓ for the rest. Leave out what the survey taught you about how the code works: the next session
   can learn it the same way. Keep the Purpose and the Map. Add one log entry summarising the history
   before the bank.
6. **Wire the tools.** Write `CLAUDE.md`. For each other tool the people use, add a one-line pointer to
   `AGENTS.md` in that tool's own file (`.github/copilot-instructions.md`, `.cursor/rules/`,
   `.clinerules`).
7. **Add the check** as `scripts/check-memory.py`, run it, and fix every failure. If the script didn't come
   with this prompt, stop and ask the user for it. Don't write your own: every bank relies on the same
   check.
8. **Propose** to the maintainers, with the exact change for each: enforcement for each Hard rule marked
   `advisory`, preferring branch protection, a required CI check or repository permissions, which cover
   every person and every tool; running the check when a session starts (a Claude Code `SessionStart`
   hook is one way) and on every pull request if the repo has CI; a schedule for reconciling; and
   replacing facts held in an outside store with pointers to the bank. Apply none of it unasked.
9. **Read it cold.** Have a fresh session, or a subagent with no context, read only `AGENTS.md`, the
   check's output, and the three always-read files. It must not see this prompt. If you can't start one,
   do it yourself from those files alone and note every answer that needed this prompt. Ask about the
   project: what is it and what is it trying to achieve, what works, what's next, what is in flight, what
   must I never do, why is one of the decisions what it is, how do I run it, and where does my work go
   when it's done? Then ask about the bank: where does a new gotcha go, what do I do before a merge, what
   do I do if the bank and the code disagree, and what do I do when `notes.md` is nearly full? Fix
   whatever it gets wrong or can't answer from the bank alone.

## The check

`check-memory.py` ships with this prompt and needs only Python 3 and git. Its messages say what to do.

| It | When | A session then |
|---|---|---|
| Fails | The bank is broken: a required file is missing, a named path doesn't exist, a bank file is missing from the index, an always-read file is over its limit, a line is over 200 characters, an entry is badly named, a `§N` reference points nowhere, or an `AGENTS.md` has no `CLAUDE.md` beside it. | Fixes every failure its change caused before asking for a merge. |
| Warns | Something needs a look: an undated or old status item, a work file left on the default branch, merged work with no log entry, a file near or over its limit, another branch in flight changing the same files, or a form the check reads gone missing. | Does what the message says, or treats an inherited warning as reconcile work. |
| Lists | Each always-read file's size against its limit; every work file on every unmerged branch, with its goal, branch, last author and age; the decisions those branches change; every decision's title and the newest log titles. | Reads it before choosing or starting work. |

Everything it shows about other branches is read from git when it runs and is never stored.

## Upgrading an older bank

Only for a repo whose bank was made from an earlier version of this prompt. Read the old bank, then
regenerate each file from the tables above, keeping every fact that is still true and moving each to its
home. In particular: split a single log or decisions file into entries; replace an "In progress" list in
`status.md` with work files; replace a stack or architecture tour with the Purpose and the Map; call the
README's list of files the index, so "Map" means only the project's parts; turn line budgets into word
limits, restoring any reasons and full sentences that were squeezed out to fit; remove "Last updated"
headers and date items instead; and remove every pointer to a copy of this prompt, asking the user
whether to delete that copy. Replace the check, and run it.

## Definition of done

- [ ] `AGENTS.md`, `CLAUDE.md` and the four `memory-bank/` files exist, each inside its limit, in full
      sentences.
- [ ] Every row of every "Must carry" table and of the bank rules is in the bank, in the bank's own words.
- [ ] Every form the check reads is written as listed, and the check passes.
- [ ] No file in the repo refers to this prompt.
- [ ] Every claim is verified or marked ❓; nothing restates a binding doc, and no derivable value is
      stored without its source and date.
- [ ] A cold read, without this prompt, answers every question in step 9.
