# Memory Bank: Generation and Maintenance Prompt (v3)

> **What this is**: a project-agnostic prompt for any AI coding agent. Point an agent at it to **create** a
> memory bank in a repo, to **reconcile** one that has drifted, or as the standing rules for **maintaining**
> one. To use it in a new repo, copy this file to `.agents/prompts/memory-bank.md` and the check to
> `scripts/check-memory.py`, then tell the agent: "Read `.agents/prompts/memory-bank.md` and set up a memory
> bank for this repo." Both work unchanged; everything project-specific goes in the bank itself.

---

## Why a memory bank exists

Your memory resets between sessions. The next session may be a different agent, model or tool, with no
chat history, and several sessions may be working at once on different branches. The memory bank is a
small folder of Markdown files that carries what would otherwise be lost: what the project is, what works,
what is dangerous, why things are the way they are, and what the people you work with expect.

It is **memory, not a standard**. The repo's own docs and code are the sources of truth. The bank points
to them and never copies their content.

It is **small on purpose**. Every line costs every future session context, and some have little to spare.
A fact earns its place only if the next session would get something wrong without it and could not
cheaply learn it from the code, from git, or by running a command.

## Order of truth

When two sources disagree, the higher one wins. Fix the lower one in the same session.

1. The code, tests, manifests and git history as they are now, and live systems as a command reports them.
2. The repo's binding docs: spec, decision log, README (whatever the repo actually has).
3. The memory bank.
4. Memory kept outside the repo (an agent platform's notes, a wiki). It outranks the bank only for live state.
5. Old log entries and anything in an archive. That is history, not instructions.

A person's instruction about what to do always wins.

---

## Sort every fact before you write it

Most staleness and most merge conflicts come from writing a fact where it doesn't belong. Decide its kind first.

| Kind | How to tell | Where it goes |
|---|---|---|
| **Durable** | Stays true until a commit changes it: purpose, commands, decisions, conventions, hazards. | The bank. |
| **Derivable** | Git, the code or a command can report it: PR state, who is on what, the next free ID. | Not stored. Name the command. |
| **Live or private** | Changes with no commit, or must not be committed: who holds a machine, a name, a grant. | Outside the repo. |

- **Derivable facts are never stored bare**, because a stored copy is wrong after the next event. This
  covers file lists, "last updated" dates, counters, test counts, versions, and whether something is in
  review, merged or deployed. If a value helps orientation, write its source and one dated observation:
  "`latest.json` said c11ee01 (2026-11-01)".
- **Live and private facts live outside the repo**: the agent platform's own memory, an issue tracker, a
  secrets store. The bank's README names each store and what it holds. If there is none, ask the people.
- **One home per fact.** An outside store points into the bank by path; it never restates a rule. A durable
  fact that turns up in chat or in an outside store is moved into the bank in the same turn.

---

## The file set

Create `memory-bank/` at the repo root. It has two kinds of file, because a file that every session edits
conflicts in every parallel branch and grows until nobody reads it whole.

**Singletons** hold durable state. They change rarely and most sessions don't edit them. Three of them are
read every session, because they hold what a session can't know it needs: orientation, state, and the
preferences and gotchas it would otherwise trip over. Everything else is looked up when the task reaches it.

- **`README.md`** (60 lines; read when you need to find or file something). The map: each file and folder,
  when to read it, when to update it, its budget. The repo's sources of truth, each marked living or
  frozen, and whether agents may edit it. The stores outside the repo and what each holds.
- **`context.md`** (100 lines; read every session). What the project is and isn't, who it's for, the stack,
  the exact commands to run, build and test it, the architecture in a few lines, the default branch and
  where pull requests go, and how finished work is judged. Two sections only when they apply:
  **Environments**, if sessions run in more than one place, the person's own machine included (what each
  has and lacks, what an agent can't do there, and what the person does instead); **Outputs**, if the
  project publishes anything outside the repo (where it lives, what builds it, whether it updates itself).
- **`status.md`** (60 lines; read every session). The state of the default branch under Works / Next (in
  order) / Known problems / Open questions. Works lists what the project can do, each with the command
  that shows it. Each item ends with the date it was last verified; an open question also says when it was
  asked. It holds no in-flight work and no live state.
- **`notes.md`** (100 lines; read every session). Things learned the hard way: the
  people's working preferences, tool and environment gotchas, conventions the code relies on that aren't
  written elsewhere, and **Hazards**: each risky action, what goes wrong, the safe way, and who approves it.

**Entry folders** hold one small file per entry. Each file belongs to one piece of work or one topic, so
two sessions don't edit the same lines. Create a folder when its first entry is needed.

- **`work/<branch>.md`** (20 lines). One piece of in-flight work: goal, state, next step, what it waits on,
  where it runs. Slashes in the branch name become dashes. It is created in the branch's first commit and
  deleted in the commit that makes the work ready to merge, so it never reaches the default branch.
- **`log/YYYY-MM-DD-HHMM-slug.md`** (12 lines, UTC). One finished piece of work: what changed (link the pull
  request or commit), how it was verified, what was left open. Keep the newest 12 and delete older ones;
  git keeps them.
- **`decisions/<topic>.md`** (30 lines). One decision per topic: what was decided and when, why (in the
  person's words when they made the call), what was rejected, and a status of `proposed`, `active`,
  `superseded by <file>` or `reversed`. When the same decision evolves, revise its file and move the old
  behaviour to what was rejected, so two files never contradict each other. Never deleted.

Rules for the set:

- **Budgets are lines, and no line is longer than 200 characters.** A paragraph packed onto one line is
  still a paragraph. When a singleton passes its budget, cut what is stale first; only then split a section
  into its own file and add it to the map.
- **File names are the index.** `ls memory-bank/decisions/` lists the decisions. Never keep a hand-edited
  list of entries, and never number entries in sequence: two branches will take the same number.
- **The log is temporary and its entries are never edited.** A lesson that could recur goes in `notes.md`,
  not only in a log entry.
- **A list that only grows becomes an entry folder**, not a longer file. Recurring problems or open
  questions that outgrow `status.md` get one file each, or go to the repo's issue tracker if it has one.
- **Adopt, don't duplicate.** If the repo already has something doing one of these jobs (an ADR folder, a
  changelog, an issue tracker), point to it from the map instead. Never keep two.

---

## Entry point

Every agent tool reads a different file first. Make them all lead to the same place.

`AGENTS.md` at the repo root is the entry point, 60 lines at most. In order, it holds:

1. What the project is, in two lines.
2. **Hard rules**, seven lines at most: the actions that can't be undone or that reach outside the repo
   (deleting, publishing, deploying, rewriting history, touching a shared machine), each with who approves
   it, and any rule a person has had to state twice. An agent that reads only this file must still not do
   the irreversible thing. Details go in `notes.md` under Hazards.
3. **Start**: run the check, read `context.md`, `status.md` and `notes.md` in `memory-bank/`, then use the
   check's listing and the map in `memory-bank/README.md` to open what the task touches.
4. **Ready to merge**: the steps from the session protocol below, one line each, so a routine session
   never needs to open this prompt.

`CLAUDE.md` holds one line, `@AGENTS.md`. Add a one-line pointer for any other tool the people use
(`.github/copilot-instructions.md`, `.cursor/rules/`, `.clinerules`). The instructions stay in `AGENTS.md`.

---

## Session protocol

**Start.** Fetch from the remote if there is one, then run `python3 scripts/check-memory.py`. It prints what
is broken, what to re-verify, the work in flight on every branch, the decision topics and the newest log
titles. Read `context.md`, `status.md` and `notes.md` in full. Then open every decision and log entry
whose title touches your task: the listing tells you what exists, so nothing is skipped unknowingly.
Before you take a piece of work, look at the in-flight list for someone already on it.

**Starting work.** Start from the current default branch, never from a branch whose pull request has
already merged. Your branch's first commit adds `work/<branch>.md`. Push it, so parallel sessions can see
the work is taken.

**During.** Write things down in the turn you learn them; sessions end without warning. A preference, a
gotcha or a hazard goes in `notes.md`. A rule a person states goes there in their words, with the date; the
second time they state it, move it to Hard rules. A decision goes in `decisions/`. Keep your work file's
state and next step current: it is the handoff if the session ends here. If a request goes beyond a
binding doc, the request wins: record the decision, ask once whether to amend the doc, and update the
project description in `AGENTS.md` and `context.md`.

**Ready to merge.** In the last commit before you ask for a merge, write the bank **as it will read after
the merge**. Reviewers merge as-is, and nobody comes back afterwards to tidy up.

1. Delete your work file.
2. Add one `log/` entry.
3. Edit `status.md` only if the merge changes what a newcomer needs to know: something now works, a problem
   appeared or closed, Next changed. Most merges don't.
4. Update `context.md`, `notes.md` and `decisions/` for anything that changed or was learned.
5. Reconcile, don't just append. Re-date or remove the status items the check listed as old that you can
   verify. If you removed or renamed something, search the bank for its name and fix every mention.
6. Run the check and fix what it reports.
7. Put every open question not yet asked to the person, with your recommendation; `status.md` is not their
   inbox. If one stays unanswered and the choice can be undone, take it and record a `proposed` decision.

Work is finished when its commits are on the default branch, not when a pull request says merged.

**Stopping without a merge.** Update your work file. If you won't be back, say so in it and name the next
step. If work goes straight onto the default branch, a work file is only needed when it outlasts the session.

When someone says "update the memory bank", reconcile **every** file against the repo, not just the latest
diff.

---

## Writing rules

1. **Point, don't copy.** Name the file and section that holds a fact instead of restating it. Copies drift.
2. **Paths and sections, never line numbers.** A path on another machine is written `host:path`, and a
   pattern uses angle brackets (`saves/<date>.json`). If the bank cites a document by section number, the
   README says so: ``Section references (§N) point to `path/to/doc.md`.``
3. **Verify before you write.** Every claim comes from a file, a command's output or git history.
   Mark what you couldn't check with ❓ and say what would confirm it.
4. **Write state, not story.** Say what is true now. A sequence of dated updates that must be replayed
   belongs in `log/` and git.
5. **Write the why.** A decision without its reason gets undone. Say what was tried and rejected.
6. **Date what can go stale.** Status items and stated rules end with `(YYYY-MM-DD)`. Files carry no
   "Last updated" header: git knows, and a line every editor changes is a merge conflict.
7. **Don't store what git already has.** Link commits and pull requests; don't repeat diffs. Superseded
   bank content is deleted, not archived.
8. **Procedures are scripts.** If doing something takes more than one step, commit a script and let the
   bank name the command.
9. **Never store secrets**, tokens, personal contact details or anything private. Say where they live.
10. **Write for a stranger.** Plain sentences, full paths, no "as discussed". The next reader may be a
    smaller model with none of your context.

---

## The check

`scripts/check-memory.py` is one command with no required arguments. It needs only Python 3 and git. It
is identical in every repo: budgets, names and paths to skip are read from the README's map. If it didn't
come with this prompt, write one that does this:

- **Fails** on: a path named in `AGENTS.md`, `CLAUDE.md` or the bank that doesn't exist (skipping `host:`
  paths, URLs, patterns and git-ignored paths); a file or folder missing from the map; a file over budget;
  a line over 200 characters; a badly named entry file; a `§N` reference to a section that doesn't exist.
- **Warns** on: a work file on the default branch, or one named for a different branch than the current
  one; a status item undated or older than 14 days; commits on the default branch, after the last one
  that added a log entry, that changed files outside the bank; more log entries than the budget, naming
  those to delete.
- **Prints**: every work file on every unmerged local and remote branch, with its branch and age; the
  title of every decision; the newest three log titles; a note when the clone is shallow, since the git
  signals are then incomplete.

If the repo has CI, run the check on every pull request.

---

## Init workflow ("set up a memory bank")

1. **Ask** what the repo can't tell you, in one message, and carry on while you wait: which agent tools
   the people use; whether memory exists outside the repo, or an earlier repo holds preferences to carry
   over; where sessions run; where pull requests go and how they are reviewed and merged; which actions
   need whose approval; how finished work is judged; and which rules they have had to repeat to agents.
   Give a recommendation wherever you have one.
2. **Survey** the repo: tree, manifests, CI, existing docs, the README, branches and remotes, the last ~30
   commits and their authors.
3. **Find the sources of truth** that already exist. Decide what the bank adopts and what it points to, and
   note for each whether agents may edit it. If the requirements exist only in chat or outside the repo,
   write them into a doc in the repo in the person's wording. The bank is never their home.
4. **Run the baseline.** Run every command you are about to write into `context.md`. Record what is already
   broken under Known problems with the date, so no later session mistakes it for its own breakage.
5. **Sort and create.** Sort what you know into the three kinds. Create the four singletons from verified
   facts only; use ❓ for the rest. Add one `log/` entry summarising the history before the bank.
6. **Wire** `AGENTS.md` with its Hard rules, `CLAUDE.md`, and any other tool pointers.
7. **Add the check** and run it.
8. **Read it cold.** Have a fresh session, or a subagent with no context, read only `AGENTS.md`, the check's
   output, `context.md`, `status.md` and `notes.md`. Ask it: what is this project, what works, what's next, what is in
   flight, what must I never do, how do I run it, and where does my pull request go? Fix whatever it gets
   wrong or can't answer.
9. **If an outside store holds facts that now live in the bank**, suggest replacing them with pointers.

## Upgrading an older bank

1. Split `log.md` into `log/` files, keeping the newest 12. Delete the rest and any log archive file.
2. Split `decisions.md` into `decisions/` files, one per topic, merging entries that revise each other.
3. Delete the "In progress" list from `status.md`. Replace live values with their source, or move them out.
4. Remove "Last updated" headers; date the status items instead.
5. Add Hard rules to `AGENTS.md`, wrap long lines, replace the check, and run it.

## Definition of done

- [ ] The four singletons exist, inside their budgets, with no line over 200 characters.
- [ ] Every claim is verified or marked ❓. Nothing restates a binding doc, and no live value is stored bare.
- [ ] The README maps every file and folder, and names each store outside the repo and what it holds.
- [ ] `AGENTS.md` opens with the Hard rules and sends agents to the check first. `CLAUDE.md` points to it.
- [ ] The check passes.
- [ ] A cold read answers: what this is, what works, what's next, what is in flight, what must never be
      done, how to run it, where a pull request goes.
