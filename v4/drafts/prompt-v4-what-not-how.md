# Memory Bank: Generation Prompt (v4)

> **What this is**: a project-agnostic prompt that an AI coding agent runs **once**, to create a memory
> bank in a repo or to upgrade one made by an earlier version. Give the agent this file and
> `check-memory.py` and say: "Set up a memory bank for this repo."
>
> **The finished bank stands alone.** No later session reads this prompt. Every rule for using and
> maintaining the bank is written into the bank's own files, so nothing you generate may refer back to
> this prompt, and anything a later session needs to know must be in the files you write.

---

## What you are building

An agent's memory resets between sessions. The next session may be a different agent, model or tool, with
no chat history, and several sessions may be working at once on different branches. The memory bank is a
small set of Markdown files that gives any of them an immediate, clear understanding of the project: what
it is and what it is trying to achieve, what state it is in, how to work on it, what is dangerous, and
what the people expect.

It is **memory, not a standard**. The repo's code and docs are the sources of truth. The bank points to
them and never copies their content.

It is **small on purpose**. Every session pays for every word. A line earns its place when the next
session would get something wrong without it and couldn't cheaply learn it from the code, from git or by
running a command. Purpose, goals, state, decisions, hazards and exact commands pass that test. An account
of how the code works does not.

It **maintains itself**. `AGENTS.md` carries the session protocol and `memory-bank/README.md` carries the
rules, so a session that has never seen this prompt keeps the bank true.

---

## The file set

| File | Holds | Read | Changes | Words |
|---|---|---|---|---|
| `AGENTS.md` | The entry point every tool loads: the project in two lines, the Hard rules, and how a session starts and finishes. | Loaded into every session. | When a Hard rule or the protocol changes. | 700 |
| `CLAUDE.md` | The single line `@AGENTS.md`. Claude Code reads only `CLAUDE.md`. | Loaded by Claude Code. | Never. | |
| `memory-bank/README.md` | The bank's manual: the index of every file, the rules for writing and maintaining the bank, the repo's sources of truth, and the stores outside the repo. | When a session needs to find or file something, or to reconcile. | When a file, a source of truth or an outside store is added or removed. | 1,500* |
| `memory-bank/context.md` | Orientation: the project's purpose and goals, a map of its parts, the exact commands, how work flows. | Every session, in full. | When purpose, structure, commands or flow change. | 700 |
| `memory-bank/status.md` | The state of the default branch: what works, what is next, known problems, open questions. Every item dated. | Every session, in full. | Only when a merge changes what a newcomer needs to know. | 500 |
| `memory-bank/notes.md` | What no session could guess: the people's preferences, gotchas, unwritten conventions, where the code misleads, hazards. | Every session, in full. | In the turn a session learns something. | 1,200 |
| `memory-bank/work/<branch>.md` | One piece of work in flight: the claim that it is taken, and the handoff if the session ends without warning. | When the check shows it overlaps a session's work. | Created in the branch's first commit and pushed at once. Deleted in the commit that makes the work ready to merge. | 300* |
| `memory-bank/log/YYYY-MM-DD-HHMM-slug.md` | One finished piece of work. | When its title touches the task. | Added at merge, never edited. | 200* |
| `memory-bank/decisions/<topic>.md` | One decision and its reason. | When its title touches the task. | Revised in place when the decision evolves. Never deleted. | 600* |
| `<dir>/AGENTS.md` | Conventions and gotchas that matter only inside one directory, with a `CLAUDE.md` beside it. | Loaded by sessions working there. | When a local rule changes. | 300 |
| `scripts/check-memory.py` | The check: one command that tests the bank and lists the work in flight. | Run at the start of every session and before every merge. | Never. It is the same file in every repo. | |

**Words** is the file's limit. A plain number is a **budget**: the file is always read, every session pays
for it, and the check fails when it is over. A starred number is a **ceiling**: the file is opened on
demand, and the check only warns.

At init you create `AGENTS.md`, `CLAUDE.md`, the four files directly in `memory-bank/`, one `log/` entry
and the check. Later sessions create a work file, a decision or a directory's `AGENTS.md` when the first
one is needed.

---

## What to write in each file

### `AGENTS.md`

| Part | Write |
|---|---|
| The project | Two lines: what it is, and who it is for and what it is trying to achieve. |
| Hard rules | One or two sentences each. The actions that can't be undone or that reach outside the repo (deleting, publishing, deploying, rewriting history, touching a shared machine), each with who approves it, and any rule a person has had to state twice. End each with what enforces it ("enforced by branch protection"), or `advisory` if nothing does. An agent that reads only this file must still not do the irreversible thing. Details go in `notes.md` under Hazards. |
| Session protocol | What a session does at the start and before it asks for a merge, as steps, from "The protocol the bank carries" below. The rest of the protocol goes here too if it fits the budget, and otherwise in the README with a pointer from here. |

Where the protocol names the three files to read at the start, write them as imports:
@memory-bank/context.md, @memory-bank/status.md and @memory-bank/notes.md, with a leading `@` and no
backticks. A tool that supports imports then loads those files itself, at session start and again after it
compacts a long conversation. Any other tool reads the line as a plain instruction.

### `memory-bank/README.md`

| Part | Write |
|---|---|
| Index | Each file and folder of the bank: what it holds, when to read it, when to update it, and its word limit. Each directory's `AGENTS.md`. The check command, and any path the bank names that the check should not test. |
| Rules | Every rule from "The rules the bank carries" below, each with its reason, laid out as suits the repo. |
| Sources of truth | The repo's own binding docs (spec, decision log, architecture record), each marked living or frozen, and whether agents may edit it. If the bank cites one by section number, say so: ``Section references (§N) point to `path/to/doc.md`.`` |
| Outside the repo | Each store that holds live or private facts (the agent platform's memory, an issue tracker, a secrets store) and what it holds. |

### `memory-bank/context.md`

| Section | Write |
|---|---|
| Purpose | What the project is and isn't, who it's for, and what it is trying to achieve. |
| Map | One sentence for each main part of the project: what it is built with, where it lives and how it connects. For example, "`api/`: FastAPI service; reads Postgres through `db/`; called by `web/`". It tells a session where to look. It is not a tour: no file-by-file description, and nothing the code says better. |
| Commands | Exact and tested: set up a fresh clone (a new worktree has no installed dependencies and none of the git-ignored files), run the project, run one test, run the whole suite, and a **smoke command** that takes seconds and shows the project starts and its main path works. |
| Flow | The default branch, where pull requests go, and how finished work is judged. |
| Environments | Only if sessions run in more than one place, the person's own machine included: what each has and lacks, what an agent can't do there, and what the person does instead. |
| Outputs | Only if the project publishes anything outside the repo: where it lives, what builds it, and whether it updates itself. |

### `memory-bank/status.md`

Every item ends with the date it was last verified. The file holds no in-flight work and no live values.

| Section | Write |
|---|---|
| Works | What the project can do, each with the command that shows it. |
| Next | What comes next, in order. |
| Known problems | What is broken on the default branch, including anything the baseline run found. |
| Open questions | Questions already put to the person and not yet answered, each with the date it was asked. |

### `memory-bank/notes.md`

| Section | Write |
|---|---|
| Preferences | How the people want work done. In a repo several people share, only what applies to everyone: a line here becomes a rule for every developer's agent, so one person's own preference stays in that person's tool memory. Say so under this heading. |
| Gotchas | Tool and environment traps, each with the date it was seen, since tools change without any commit to this repo. |
| Conventions | What the code relies on that isn't written elsewhere. |
| Where the code misleads | An old pattern that is everywhere but that new code must not copy, a folder that looks unused but isn't, a name that no longer means what it says. |
| Hazards | Each risky action: what goes wrong, the safe way to do it, and who approves it. The detail behind each Hard rule. |

### Entries

| Entry | Named | Write |
|---|---|---|
| `work/` | For its branch, with slashes turned into dashes. | First line: the goal, in words a stranger understands. The check prints that line to every other session. Then the parts of the project it changes, the current state, the next step, what was tried and ruled out, what it waits on, and where it runs. |
| `log/` | By date and time in UTC, then a short slug. | What changed, with a link to the pull request or commit. How it was verified. What was left open. A lesson that could recur also goes in `notes.md`. |
| `decisions/` | For its topic. Never numbered: two branches will take the same number. | What was decided and when. Why, in the person's words when they made the call. What was rejected. A status of `proposed`, `active`, `superseded by <file>` or `reversed`. When a decision evolves, move the old behaviour to what was rejected, so two files never contradict each other. |

---

## The protocol the bank carries

Later sessions follow this protocol from the bank, not from this prompt. Write all of it into the bank, in
your own layout.

| When | The bank tells a session to |
|---|---|
| Start | Fetch, run the check and read everything it prints. Read `context.md`, `status.md` and `notes.md` in full. Open every decision and log entry whose title touches the task. Run the smoke command before changing anything; if it fails and the failure isn't under Known problems, add it and tell the person. Read the in-flight list; if a branch is doing the same work or changing the same parts of the project, read its work file and tell the person before starting. |
| Starting work | Branch from the current default branch, never from one that has merged, in a worktree or clone no other session is using. Add the work file in the branch's first commit and push it at once: a claim that exists only on one machine protects nothing. |
| During | Write things down in the turn they are learned, because sessions end without warning: a preference, gotcha or hazard in `notes.md`, a decision in `decisions/`. Keep the work file current; it is the handoff. Give a subagent the Hard rules and the paths of the bank files its task needs. If a request goes beyond a binding doc, the request wins: record the decision and ask once whether to amend the doc. |
| Ready to merge | In the last commit before asking for a merge, write the bank as it will read after the merge. Delete the work file. Add one log entry. Edit `status.md` only if what works, what is next or a known problem changed. Update `context.md`, `notes.md` and `decisions/` for what changed. Re-date or remove old status items that can be verified, and fix every mention of anything renamed or removed. Run the check and fix what it reports. Put open questions to the person with a recommendation; if one stays unanswered and the choice can be undone, take it and record a `proposed` decision. Work is finished when its commits are on the default branch, not when a pull request says merged. |
| Stopping without a merge | Update the work file. If the session won't be back, say so in it and name the next step. Where work goes straight onto the default branch, write a work file only if the work outlasts the session. |
| Reconcile | When the person asks, when the check warns about a file's size, or on the schedule the people set: go through every file, not just the latest change. For each item ask whether it is still true, still needed and in the right home. Re-date it, remove it or move it. Delete log entries that no longer tell a session anything it needs; git keeps them. Then run the check and add a log entry saying what was removed and what moved where. |

## The rules the bank carries

Write every rule in this section into the README, each with its reason. They also govern what you write
while generating.

**Order of truth.** When two sources disagree, the higher one wins, and the lower one is fixed in the same
session.

1. The code, tests, manifests and git history as they are now, and live systems as a command reports them.
2. The repo's binding docs: spec, decision log, README (whatever the repo actually has).
3. The memory bank.
4. Memory kept outside the repo (an agent platform's notes, a wiki). It outranks the bank only for live
   state.
5. Log entries and any archive the repo keeps. That is history, not instructions.

A person's instruction about what to do always wins.

**Where a fact goes.** Decide a fact's kind before writing it. Most staleness and most merge conflicts
come from a fact written in the wrong place.

| Kind | How to tell | Where it goes |
|---|---|---|
| **Durable** | Stays true until a commit changes it: purpose, commands, decisions, conventions, hazards. | The bank. |
| **Derivable** | Git, the code or a command can report it: PR state, versions, counts, a file listing, whether something is merged or deployed. | Not stored. Name the command. If a value helps orientation, write its source and one dated observation: "`latest.json` said c11ee01 (2026-11-01)". |
| **Live or private** | Changes with no commit, or must not be committed: who holds a machine, a name, a grant. | Outside the repo, in the stores the README names. |

Each fact has one home. An outside store points into the bank by path and never restates a rule, and a
durable fact that turns up in chat is moved into the bank in the same turn.

**Writing.**

1. **Point, don't copy.** Name the file and section that holds a fact instead of restating it. Copies
   drift.
2. **Paths and sections, never line numbers.** A path the reader should be able to open goes in backticks,
   and the check tests that it exists. A path on another machine is written `host:path`, and an example or
   pattern uses angle brackets (`saves/<date>.json`).
3. **Verify before you write.** Every claim comes from a file, a command's output or git history. Mark
   what couldn't be checked with ❓ and say what would confirm it.
4. **Write state, not story.** Say what is true now. A sequence of dated updates belongs in `log/` and
   git.
5. **Write the why.** A decision without its reason gets undone. Say what was tried and rejected.
6. **Date what can go stale.** Status items, stated rules and gotchas end with `(YYYY-MM-DD)`, the day
   they were last seen to be true. Files carry no "Last updated" header: git knows, and a line every
   editor changes is a merge conflict.
7. **Don't store what git already has.** Link commits and pull requests; don't repeat diffs. Superseded
   bank content is deleted, not archived.
8. **Procedures are scripts.** If doing something takes more than one step, commit a script and let the
   bank name the command.
9. **Never store secrets**, tokens, personal contact details or anything private. Say where they live.
10. **Write for a stranger.** Plain sentences, full paths, no "as discussed". The next reader may be a
    smaller model with none of your context.
11. **Plain rules, with the reason.** State each rule once, with what to do instead and a short reason,
    which lets an agent apply it to cases nobody foresaw: "Don't push to `main`; open a pull request,
    because `main` deploys on push." No capitals, "IMPORTANT" or repetition to make a rule stand out.

**Keeping it small.**

- **Limits are counted in words** and recorded in the index. Raising one is the person's decision.
- **When a file nears its limit, remove or relocate. Never compress.** First delete what is no longer true
  and what an agent with the repo open would get right without. Then move what has a better home: the
  reasoning behind a rule to `decisions/`, a directory's rules to that directory's `AGENTS.md`, a
  procedure to a script, reference material to a doc the bank points to. Don't make a file fit by cutting
  sentences to fragments, dropping the reason from a rule, packing items into one line or abbreviating.
- **A file past its ceiling usually holds two topics.** Make it two files. Don't trim a decision's
  reasoning to fit a number.
- **Keep lines short.** Git merges line by line. Wrap prose near 100 characters and keep one item to one
  bullet.
- **File names are the index.** Never keep a hand-edited list of entries. A list that only grows becomes
  an entry folder or goes to the repo's issue tracker.
- **A rule for one directory** goes in an `AGENTS.md` in that directory, with a `CLAUDE.md` beside it
  holding the line `@AGENTS.md`, and is listed in the index.
- **A rule a person states** goes in `notes.md` in their words, with the date. The second time they state
  it, it moves to Hard rules, and enforcement is proposed to the person. Repo and tool settings are never
  changed unasked.

---

## How to generate the bank

1. **Ask** what the repo can't tell you, in one message, and carry on while you wait: which agent tools
   the people use; whether memory exists outside the repo, or an earlier repo holds preferences to carry
   over; where sessions run; where pull requests go and how they are reviewed and merged; which actions
   need whose approval; how finished work is judged; and which rules they have had to repeat to agents.
   Give a recommendation wherever you have one.
2. **Survey** the repo: tree, manifests, CI, existing docs, the README, branches and remotes, the last 30
   or so commits and their authors.
3. **Find the sources of truth** that already exist. If the repo already has something doing one of the
   bank's jobs (an ADR folder, a changelog, an issue tracker), point to it from the index instead of
   creating the bank's version. Never keep two. If the requirements exist only in chat, write them into a
   doc in the repo in the person's wording. The bank is never their home.
4. **Run the baseline.** Run every command you are about to write into `context.md`. Record what is
   already broken under Known problems, so no later session mistakes it for its own breakage.
5. **Write the files** from the tables above, following the rules above as you go. Use verified facts
   only, and ❓ for the rest. Leave out what the survey taught you about how the code works: the next agent
   can learn it the same way. Keep the Purpose and the Map. Add one `log/` entry summarising the history
   before the bank.
6. **Wire the tools.** Write `CLAUDE.md`. Add a one-line pointer to `AGENTS.md` for any other tool the
   people use (`.github/copilot-instructions.md`, `.cursor/rules/`, `.clinerules`).
7. **Add the check** as `scripts/check-memory.py`, run it, and fix every fail.
8. **Propose**, with the exact change for each, what is the people's to approve: enforcement for each Hard
   rule marked `advisory`, preferring branch protection, a required CI check or repository permissions,
   which cover every person and every tool; running the check when a session starts (a Claude Code
   `SessionStart` hook is one way) and, if the repo has CI, on every pull request; a schedule for the
   reconcile pass; and replacing facts held in an outside store with pointers to the bank. Apply none of
   it unasked.
9. **Read it cold.** Have a fresh session, or a subagent with no context, read only `AGENTS.md`, the
   check's output, `context.md`, `status.md` and `notes.md`. It must not see this prompt. Ask it about the
   project: what is it and what is it trying to achieve, what works, what's next, what is in flight, what
   must I never do, how do I run it, and where does my pull request go? Then ask it about the bank: where
   does a new gotcha go, what do I do before I ask for a merge, and what do I do when `notes.md` is nearly
   full? Fix whatever it gets wrong or can't answer from the bank alone.

## The check

`check-memory.py` ships with this prompt and needs only Python 3 and git. Its messages say what to do, so
the bank doesn't have to explain it.

| It | When | A session then |
|---|---|---|
| **Fails** (exit 1) | The bank is broken: a named path doesn't exist; a file or folder is missing from the index; a file is over its budget; a line is over 200 characters; an entry file is badly named; a `§N` reference points nowhere; an `AGENTS.md` has no `CLAUDE.md` beside it. | Fixes every one before asking for a merge. |
| **Warns** | Something needs a look: a status item undated or older than 14 days; a work file left on the default branch; work merged with no log entry; an always-read file near its budget or growing with nothing removed; a file over its ceiling; another in-flight branch changing a file this one changes; a `status.md` or `AGENTS.md` that has lost part of its form. | Does what the message says. |
| **Lists** | Each budgeted file's size against its budget. Every work file on every unmerged branch, with its goal, branch, last author and age. The decisions those branches add or change. Every decision's title, and the newest three log titles. | Reads it before choosing or starting work. |

Everything it shows about other branches is read from git at the moment it runs and is never stored, so it
cannot go stale. If the script didn't come with this prompt, write one that does what the table says.

## Upgrading an older bank

Only for a repo that already has a bank made from an earlier version of this prompt.

1. Split `log.md` into `log/` files, one per entry, and delete any log archive file.
2. Split `decisions.md` into `decisions/` files, one per topic, merging entries that revise each other.
3. Delete the "In progress" list from `status.md`. Replace live values with their source, or move them
   out.
4. Remove "Last updated" headers; date the status items instead.
5. Replace any stack or architecture tour in `context.md` with the Purpose and a Map of its main parts.
   Move notes that apply to one directory into an `AGENTS.md` there.
6. Change the line budgets in the index to word limits. If a file was squeezed to fit its old line budget,
   restore the reasons and full sentences first.
7. Write the protocol and the rules into the bank. Remove every pointer to a copy of this prompt in the
   repo, and ask the person whether to delete that copy.
8. Add Hard rules with their enforcement, wrap long lines, replace the check, and run it.

## Definition of done

- [ ] `AGENTS.md`, `CLAUDE.md` and the four `memory-bank/` files exist, each inside its word limit, in
      full sentences.
- [ ] `AGENTS.md` holds the Hard rules, each with its enforcement or `advisory`, The bank carries the
      whole protocol and every rule, each with its reason.
- [ ] No file in the repo refers to this prompt.
- [ ] Every claim is verified or marked ❓. Nothing restates a binding doc, and no live value is stored
      bare.
- [ ] Nothing in the bank describes code an agent could read directly; the Map only points.
- [ ] The check passes.
- [ ] A cold read, without this prompt, answers every question in step 9.
