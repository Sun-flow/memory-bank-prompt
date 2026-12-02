# Memory Bank: Generation and Maintenance Prompt (v4)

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

It is **small on purpose**. Every word costs every future session context, and some have little to spare.
A fact earns its place only if the next session would get something wrong without it and could not
cheaply learn it from the code, from git, or by running a command.

This matters more than it looks. Agents act on what they are given: a file that mentions a tool gets that
tool run, and a file that describes the code gets the code explored again to confirm it. Studies of
agent context files found that the ones restating what the code already shows made agents slower and
more expensive and no more successful, and that files written by an agent did worse than files written
by a person. You are an agent writing this bank, so be stricter with yourself than feels necessary. What
helps is what the repo cannot say for itself: purpose and goals, state, decisions and their reasons,
hazards, exact commands, and what the people expect.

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
| **Derivable** | Git, the code or a command can report it: PR state, the next free ID, versions, a file listing. | Not stored. Name the command. |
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

- **`README.md`** (ceiling 600 words; read when you need to find or file something). The map: each file
  and folder, when to read it, when to update it, its budget or ceiling in words. The repo's sources of
  truth, each marked living or frozen, and whether agents may edit it. The stores outside the repo and
  what each holds.
- **`context.md`** (budget 700 words; read every session). What a newcomer needs before opening any code,
  so that any agent understands the project at once:
  - **Purpose**: what the project is and isn't, who it's for, and what it is trying to achieve.
  - **Map**, ten entries at most: the main parts, what each is built with, where it lives, and how they
    connect. One sentence per part, such as "`api/`: FastAPI service; reads Postgres through `db/`; called by
    `web/`". The Map tells a session where to look. It is a pointer list, not a tour: no file-by-file
    description, and nothing the code says better. If a part needs more than a sentence, the extra belongs in
    that directory's own `AGENTS.md` (see "Local rules live beside the code").
  - **Commands**, exact and tested: set up a fresh clone (a new worktree has no installed dependencies and
    none of the git-ignored files), run the project, run one test, run the whole suite, and a **smoke
    command** that takes seconds and shows the project starts and its main path works.
  - **Flow**: the default branch, where pull requests go, and how finished work is judged.
  - **Environments**, only if sessions run in more than one place, the person's own machine included: what
    each has and lacks, what an agent can't do there, and what the person does instead.
  - **Outputs**, only if the project publishes anything outside the repo: where it lives, what builds it,
    and whether it updates itself.
- **`status.md`** (budget 500 words; read every session). The state of the default branch under Works / Next (in
  order) / Known problems / Open questions. Works lists what the project can do, each with the command
  that shows it. Each item ends with the date it was last verified; an open question also says when it was
  asked. It holds no in-flight work and no live state.
- **`notes.md`** (budget 1,200 words; read every session). Things learned the hard way, which no session could
  guess:
  - **Preferences**: how the people want work done. In a repo several people share, this holds only what
    applies to everyone; one person's own preference stays in that person's tool memory, because a line
    here becomes a rule for every developer's agent.
  - **Gotchas**: tool and environment traps, each with the date it was seen, since tools change without
    any commit to this repo.
  - **Conventions** the code relies on that aren't written elsewhere.
  - **Where the code misleads**: an old pattern that is everywhere but that new code must not copy, a
    folder that looks unused but isn't, a name that no longer means what it says.
  - **Hazards**: each risky action, what goes wrong, the safe way to do it, and who approves it.

**Entry folders** hold one small file per entry. Each file belongs to one piece of work or one topic, so
two sessions don't edit the same lines. Create a folder when its first entry is needed.

- **`work/<branch>.md`** (ceiling 300 words). One piece of in-flight work. It is both the claim that tells other
  sessions the work is taken and the handoff if this session ends without warning. The first line is the
  goal, in words a stranger understands, because the check prints that line to every other session. Then:
  the parts of the project it changes (so others can see overlap before it becomes a conflict), the
  current state, the next step, what was tried and ruled out (so the next session doesn't retry it), what
  it waits on, and where it runs. Slashes in the branch name become dashes. It is created in the
  branch's first commit and deleted in the commit that makes the work ready to merge, so it never reaches
  the default branch.
- **`log/YYYY-MM-DD-HHMM-slug.md`** (ceiling 200 words; named in UTC). One finished piece of work: what
  changed (link the pull request or commit), how it was verified, what was left open. Keep the newest 12
  and delete older ones; git keeps them.
- **`decisions/<topic>.md`** (ceiling 600 words). One decision per topic: what was decided and when, why (in the
  person's words when they made the call), what was rejected, and a status of `proposed`, `active`,
  `superseded by <file>` or `reversed`. When the same decision evolves, revise its file and move the old
  behaviour to what was rejected, so two files never contradict each other. Never deleted.

Rules for the set:

- **Budgets are counted in words, and only files that load without being asked have one.** `AGENTS.md`,
  `context.md`, `status.md` and `notes.md` are read in full by every session, so their size is a cost
  every session pays, and an agent with a small context window pays it hardest. Their budgets are 500,
  700, 500 and 1,200 words: about 3,000 words together, roughly 4,000 tokens. That keeps the cost of
  starting a session known in advance. A directory's own `AGENTS.md` loads for every session that works
  there and has a budget of 300 words. The check fails a file that is over its budget. Words are counted,
  not lines, because a line limit can be met by making lines longer, which leaves the file just as costly
  and harder to read. Budgets are recorded in the map. Raising one is the person's decision, never
  something to do because a file is full.
- **Files read on demand have a ceiling, not a budget.** The map, and each work, log and decision file,
  is opened only when a task reaches it, so its size costs no other session anything. The ceilings (600
  words for the map and for a decision, 300 for a work file, 200 for a log entry) are sanity limits: a
  file past its ceiling usually holds two topics and should be two files. The check only warns. Never
  trim the reasoning out of a decision to fit a number.
- **When a file nears its budget, remove or relocate. Never compress.** Work through these in order:
  1. Delete what is no longer true, and what an agent with the repo open would now get right without.
  2. Move what has a better home: the reasoning behind a rule to `decisions/`, anything that applies to
     one directory to that directory's `AGENTS.md`, a procedure to a script, reference material to a doc
     in the repo that the bank points to.
  3. If every remaining item is needed by every session, ask the person whether to raise the budget.

  Do not make a file fit by cutting sentences down to fragments, dropping the reason from a rule, packing
  several items into one line, or abbreviating. A compressed file costs almost as much to read and is
  followed worse, and the reason is usually the first thing to go.
- **Keep lines short, for git's sake.** Git merges line by line: two branches that touch the same long
  line conflict, and nobody can review a change inside a 400-character line. Wrap prose near 100
  characters and keep one item to one bullet. The check fails a line over 200 characters, which leaves
  room for table rows.
- **File names are the index.** `ls memory-bank/decisions/` lists the decisions. Never keep a hand-edited
  list of entries, and never number entries in sequence: two branches will take the same number.
- **The log is temporary and its entries are never edited.** A lesson that could recur goes in `notes.md`,
  not only in a log entry.
- **A list that only grows becomes an entry folder**, not a longer file. Recurring problems or open
  questions that outgrow `status.md` get one file each, or go to the repo's issue tracker if it has one.
- **Adopt, don't duplicate.** If the repo already has something doing one of these jobs (an ADR folder, a
  changelog, an issue tracker), point to it from the map instead. Never keep two.
- **Local rules live beside the code.** A convention or gotcha that matters only inside one directory goes
  in an `AGENTS.md` in that directory (budget 300 words), not in `notes.md`. Agent tools load a nested
  `AGENTS.md` only when they work in that directory, so it costs nothing to sessions working elsewhere,
  and two sessions in different directories edit different files. Give each one a sibling `CLAUDE.md`
  holding the single line `@AGENTS.md`: Claude Code reads `CLAUDE.md` files and, once the repo root has
  one, ignores a subdirectory's `AGENTS.md` unless a `CLAUDE.md` beside it imports it. List each in the
  map. Create one only when there is something directory-specific to say; a small repo may never need any.

---

## Entry point

Every agent tool reads a different file first. Make them all lead to the same place.

`AGENTS.md` at the repo root is the entry point, 500 words at most. In order, it holds:

1. What the project is, in two lines.
2. **Hard rules**, seven at most, a sentence or two each: the actions that can't be undone or that reach
   outside the repo (deleting, publishing, deploying, rewriting history, touching a shared machine), each
   with who approves it, and any rule a person has had to state twice. An agent that reads only this file
   must still not do the irreversible thing. Each rule ends with what enforces it, or with `advisory` if
   nothing does (see "Enforce what must hold" below). Details go in `notes.md` under Hazards.
3. **Start**: run the check, read @memory-bank/context.md, @memory-bank/status.md and
   @memory-bank/notes.md, then open what the task touches from the check's listing and the map (see
   "Make the start load itself" below for why those three paths are written with `@`).
4. **Ready to merge**: the steps from the session protocol below, one line each, so a routine session
   never needs to open this prompt.

`CLAUDE.md` holds one line, `@AGENTS.md`. Add a one-line pointer for any other tool the people use
(`.github/copilot-instructions.md`, `.cursor/rules/`, `.clinerules`). The instructions stay in `AGENTS.md`.

**Make the start load itself.** A file that only asks an agent to read another file is obeyed when the
agent chooses to obey it, and the files that matter most are the ones a session can't know it needs. So
in the Start line of `AGENTS.md`, write the three always-read files as bare import paths, with a leading
`@` and no backticks: @memory-bank/context.md, @memory-bank/status.md, @memory-bank/notes.md. A tool that
supports imports (Claude Code does, in both `CLAUDE.md` and `AGENTS.md`) then loads them itself at session
start and again after it compacts a long conversation. A tool that doesn't support imports reads the
same line as a plain instruction, so nothing is lost. Import only these three: everything imported is
loaded into every session, which is exactly what the budgets exist to limit. The map, decisions and log
stay on demand.

For the same reason, if a tool the people use can run a command when a session starts (a Claude Code
`SessionStart` hook is one), propose running the check from it, so its output reaches the agent without
the agent choosing to run it. Tool settings belong to the people: propose the exact change and let them
apply or approve it. Keep the written instruction too, for every tool that has no such hook.

**Enforce what must hold.** Everything in these files is advice. An agent reads it and nearly always
follows it, but nothing guarantees it, and wording a rule more strongly does not change that. A rule
that must never be broken needs something that holds whatever any agent decides:

- Prefer what covers every person and every tool: branch protection on the default branch, a required CI
  check, repository permissions.
- A single tool's own deny rule or hook is a useful second layer, but it protects only sessions in that
  tool. In a repo where people use different agents, it protects only some of them.
- Write what enforces each Hard rule at the end of its line ("enforced by branch protection"), or
  `advisory` if nothing does, so anyone can see which rules are guaranteed and which are only hoped for.
- At init, and whenever a rule reaches Hard rules, propose enforcement to the person with the exact
  change. Changing branch protection, CI or tool settings is theirs to approve; never do it unasked.

The reverse also holds: a preference that can bend stays as a plain line and needs no enforcement.

---

## Session protocol

**Start.** Fetch from the remote if there is one, then run `python3 scripts/check-memory.py`. It prints what
is broken, what to re-verify, the work in flight on every branch, the decision topics and the newest log
titles. Read `context.md`, `status.md` and `notes.md` in full. Then open every decision and log entry
whose title touches your task: the listing tells you what exists, so nothing is skipped unknowingly.

Before you change anything, run the smoke command from `context.md`. Earlier sessions and merges can
leave things broken without recording it, and a failure you find later will look like your own. If it
fails, check Known problems in `status.md`: if the failure isn't there, add it with today's date and tell
the person before you build on top of it.

Before you take a piece of work, read the in-flight list. Look for someone already doing the same thing,
and for someone changing the same parts of the project: two branches that merge cleanly can still build
the same thing twice or decide the same question two ways. If you find overlap, read that branch's work
file and any decisions it lists, and tell the person before you start.

**Starting work.** Start from the current default branch, never from a branch whose pull request has
already merged. Work in a worktree or clone that no other session is using: two sessions in one checkout
overwrite each other's files and switch each other's branches. A fresh worktree has no installed
dependencies and none of the git-ignored files, which is why `context.md` gives the setup commands for a
fresh clone. Your branch's first commit adds `work/<branch>.md`. Push it straight away, so parallel
sessions can see the work is taken; a claim that exists only on your machine protects nothing.

**During.** Write things down in the turn you learn them; sessions end without warning. A preference, a
gotcha or a hazard goes in `notes.md`. A rule a person states goes there in their words, with the date; the
second time they state it, move it to Hard rules and propose enforcing it. A decision goes in `decisions/`.
Keep your work file's state, next step and ruled-out approaches current: it is the handoff if the session
ends here.

If you hand part of the work to a subagent or another agent, don't assume it has read anything. Some
tools start subagents without the project's instruction files. Give it the Hard rules and the paths of
the bank files its task needs, and write anything durable it learns into the bank yourself.

If a request goes beyond a binding doc, the request wins: record the decision, ask once whether to amend the
doc, and update the project description in `AGENTS.md` and `context.md`.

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

**Reconcile.** Every session adds to the bank, and nothing removes from it unless something makes that
happen: left alone, a bank only grows. Reconciling is the pass that keeps it true and small. Do it when:

- the person asks ("update the memory bank", "clean up the memory bank");
- the check warns that an always-read file has passed 80% of its budget, or has grown by a quarter or
  more since it last got smaller;
- a schedule fires, if the people's tools can run one. Propose it at init; how often is theirs to choose.

A reconcile covers **every** file, not just the latest diff. For each item ask three things. Is it still
true? Verify it against the repo and re-date it, or remove it. Is it still needed, meaning an agent with
the repo open would get something wrong without it? Is it in the right home? Then remove, move or
re-date, following "remove or relocate, never compress". Finish by running the check and adding one
`log/` entry that says what was removed and what moved where.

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
6. **Date what can go stale.** Status items, stated rules and tool or environment gotchas end with
   `(YYYY-MM-DD)`, the day they were last seen to be true. A reader can then judge how far to trust a
   line, and a session that confirms it again updates the date. Files carry no "Last updated" header:
   git knows, and a line every editor changes is a merge conflict.
7. **Don't store what git already has.** Link commits and pull requests; don't repeat diffs. Superseded
   bank content is deleted, not archived.
8. **Procedures are scripts.** If doing something takes more than one step, commit a script and let the
   bank name the command.
9. **Never store secrets**, tokens, personal contact details or anything private. Say where they live.
10. **Write for a stranger.** Plain sentences, full paths, no "as discussed". The next reader may be a
    smaller model with none of your context.
11. **Plain rules, with the reason.** State each rule once, calmly, with a short reason and what to do
    instead: "Don't push to `main`; open a pull request, because `main` deploys on push." The reason lets
    an agent apply the rule to cases you didn't foresee. Don't use capitals, "IMPORTANT", "NEVER" or
    repetition to make a rule stand out: current models over-apply an emphasised rule and treat the rest
    as less binding. If a rule keeps being missed, the file it sits in is too long, or the rule needs
    enforcing (see "Enforce what must hold").

---

## The check

`scripts/check-memory.py` is one command with no required arguments. It needs only Python 3 and git. It
is identical in every repo: budgets, names and paths to skip are read from the README's map. If it didn't
come with this prompt, write one that does what this section describes.

A named path is text in backticks, with no space in it, that ends in `/` or in a file extension, or a bare
`@path` import. The check looks for it from the repo root, from `memory-bank/` and from the folder of the
file that names it. Text inside fenced code blocks is not tested. So write a path the reader should be
able to open in backticks, and write anything that only looks like a path, such as an example, as a
pattern or with a placeholder in angle brackets.

- **Fails** on: `AGENTS.md` or one of the four singletons missing; a named path in `AGENTS.md`,
  `CLAUDE.md` or the bank that doesn't exist (skipping `host:` paths, URLs, patterns, placeholders,
  absolute paths, git-ignored paths, an entry folder that has no entries yet, and work files, which live
  only on their own branch); a bank file or folder, or a directory's `AGENTS.md`, missing from the map; a
  file over its budget; a line over 200 characters; a badly named entry file, including a decision named
  by sequence number; a `§N` reference to a section that doesn't exist; an `AGENTS.md` without a sibling
  `CLAUDE.md` that imports it or is a symlink to it.
- **Warns** on: a work file on the default branch, or one named for a different branch than the current
  one; a status item undated or older than 14 days; a `status.md` without one of its four sections;
  changes that landed on the default branch, after the last one that added a log entry, and changed files
  outside the bank; more than 12 log entries, naming those to delete; an always-read file past 80% of its
  budget, or one that is past half its budget and has grown by a quarter or more since it last got
  smaller; a file read on demand that is over its ceiling; a file changed on the current branch that
  another in-flight branch also changes; an `AGENTS.md` whose Start doesn't name the three always-read
  files, that has more than seven Hard rules, or that has a Hard rule naming neither what enforces it nor
  `advisory`.
- **Prints**: the word count of each budgeted file against its budget; every work file on every unmerged
  local and remote branch, with its goal line, branch, last author and age; the decisions each of those
  branches adds, changes or removes; the title and status of every decision; the newest three log titles;
  a note when the clone is shallow or the folder isn't a git repo, since the git signals are then
  incomplete or absent.

An in-flight branch is an unmerged branch that carries a work file. A branch that was squash-merged drops
out of the list by itself, because its last commit deleted its work file. Everything the check prints
about other branches is read from git at the moment it runs, never stored, so it cannot go stale. The
overlap warning is not an error: it tells you to read the other branch's work file before you go further.

The check exits with 1 when anything fails and 0 otherwise, so it can gate a merge. To check a repo other
than the one the script sits in, pass that repo's root as the one argument.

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
   facts only; use ❓ for the rest. Then test every line you wrote: would an agent with the repo open get
   something wrong without it? Most of what the survey taught you fails that test, because the next agent
   can learn it the same way you just did. Leave it out, however much effort it took to find. Keep the
   Map, since it saves every later session the survey you just did. Add one `log/` entry summarising the
   history before the bank.
6. **Wire** `AGENTS.md` with its Hard rules, `CLAUDE.md`, and any other tool pointers. For each Hard rule,
   find what already enforces it and propose enforcement where nothing does.
7. **Add the check** and run it.
8. **Read it cold.** Have a fresh session, or a subagent with no context, read only `AGENTS.md`, the check's
   output, `context.md`, `status.md` and `notes.md`. Ask it: what is this project, what works, what's next, what is in
   flight, what must I never do, how do I run it, and where does my pull request go? Then ask which lines
   it didn't need. Fix whatever it gets wrong or can't answer, and cut what it didn't need.
9. **If an outside store holds facts that now live in the bank**, suggest replacing them with pointers.

## Upgrading an older bank

1. Split `log.md` into `log/` files, keeping the newest 12. Delete the rest and any log archive file.
2. Split `decisions.md` into `decisions/` files, one per topic, merging entries that revise each other.
3. Delete the "In progress" list from `status.md`. Replace live values with their source, or move them out.
4. Remove "Last updated" headers; date the status items instead.
5. Replace any stack or architecture tour in `context.md` with a Map of at most ten entries; move notes
   that apply to one directory into an `AGENTS.md` there.
6. Change the line budgets in the map to word budgets and ceilings. If a file was squeezed to fit its old
   line budget, restore the reasons and full sentences first, then reconcile it.
7. Add Hard rules to `AGENTS.md` with their enforcement, write the Start paths with `@`, wrap long lines,
   replace the check, and run it.

## Definition of done

- [ ] The four singletons exist, each inside its word budget and written in full sentences, with no line
      over 200 characters.
- [ ] Every claim is verified or marked ❓. Nothing restates a binding doc, and no live value is stored bare.
- [ ] The README maps every file and folder, and names each store outside the repo and what it holds.
- [ ] `AGENTS.md` opens with the Hard rules, each naming its enforcement or marked `advisory`, and sends
      agents to the check first. Every `AGENTS.md` has a sibling `CLAUDE.md` that imports it.
- [ ] Nothing in the bank describes code an agent could read directly; the Map only points.
- [ ] The check passes.
- [ ] A cold read answers: what this is, what works, what's next, what is in flight, what must never be
      done, how to run it, where a pull request goes.
