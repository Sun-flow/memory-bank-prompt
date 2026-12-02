# Memory Bank: Generation and Maintenance Prompt (v2)

> **What this is**: a project-agnostic prompt for any AI coding agent. Point an agent at it to **create** a memory bank in a repo, to **reconcile** one that has drifted, or as the standing rules for **maintaining** one. To use it in a new repo, copy this file to `.agents/prompts/memory-bank.md` and `scripts/check-memory.py` beside it, then tell the agent: "Read `.agents/prompts/memory-bank.md` and set up a memory bank for this repo." Everything project-specific goes in the bank itself.

> **What changed in v2** (for repos already on v1): an interview before the survey (init step 0); checking the person's words against the repo before saving them; a **team mode** for repos with more than one contributor (`team.md`, `people/<handle>.md`); `environments.md` in the core set; a table of binding docs with their voice, owner and edit policy; a transcribed rubric and a baseline health check at init; a "Never skip" block in `AGENTS.md`; a sync marker for the integration branch; and rules for living alongside a tool's own memory. To upgrade, run step 0, add the new files, and reconcile every file.

---

## Why a memory bank exists

Your memory resets between sessions, and the next session may be a different agent, model or tool, in a different environment, with no chat history. In a team repo it may also be a different person's agent. The memory bank is a small folder of Markdown files that carries what you'd otherwise lose: what the project is, where things stand, who owns what, what was just done, and what the people you work with expect. It is written so the next session can orient itself in a couple of minutes and pick up the work without asking questions that were already answered.

It is **memory, not a standard**. The repo's own docs (a spec, a rubric, a decision log, a README, the code) are the sources of truth. The bank points to them and never copies their content.

## Order of truth

When two sources disagree, the higher one wins. Fix the lower one in the same session.

1. The code, tests and manifests, as they are now.
2. The repo's binding docs: spec, rubric or definition of done, decision log, README (whatever the repo actually has).
3. The memory bank.
4. What a person said, until the repo confirms it. Record it as "(person, date)".
5. Anything in an archive. That is history, not instructions.

A person's instruction about **what to do** always wins. A person's statement about **what exists** (a branch name, a file, a folder) is checked against the repo before it is saved, because people use short names: "the profile branch" may be `feature/profile`. If it doesn't match, ask once, then save the corrected form.

---

## The file set

Create `memory-bank/` at the repo root with these six files. Don't add more until a file passes its size budget and needs to be split, or team mode applies (below), and then record the new file in the map.

| File | Holds | Changes | Budget |
|---|---|---|---|
| `README.md` | How this memory works: the map of files (what each is for, when to read it, when to update it), the binding docs table (below), and the maintenance rules. | Rarely. When a file is added, removed or repurposed. | ~120 lines |
| `context.md` | Orientation. What the project is and isn't, who it's for, the stack and the exact commands to run, build, preview and check it, the architecture in a few lines, the **branch map** (your branch, the integration branch, stale branches, fork and upstream), and **where each kind of fact lives**. | When scope, stack, commands, branches or doc layout change. | ~100 lines |
| `status.md` | Current state, under the headings Works / In progress / Next / Open questions / Known problems. Each "In progress" item names its branch, PR and the environment working on it. Each Known problem names its owner and whether they've been told. A **sync marker** line: `Synced with <integration branch> at <commit>, <date>`. | Every session that changes the state of the work. | ~80 lines |
| `log.md` | Session handoffs, newest first. One short entry per session: date, who and where it ran, what changed (link the PR or commit), and what was left open. | At the end of every session that changed something. | Last ~15 entries; older ones move to an archive file |
| `notes.md` | Things learned the hard way. The people's working preferences, conventions the code relies on that aren't written anywhere else, and approvals given in chat (what, who, when). | Whenever you learn something the next session would otherwise rediscover. | ~100 lines |
| `environments.md` | Where sessions run (local machines, cloud sessions, CI) and the limits of each: remotes and who can push or open PRs where, blocked hosts or missing tools, and for every limit the **handoff**: what the person does instead, with a link or command. | When a machine, permission, remote or tool quirk changes. | ~60 lines |

**Decisions**: if the repo already has a decision log or ADR folder, use it and point to it from `context.md`. Only if it has none, add `memory-bank/decisions.md` with entries of the form: date and title, decision, who made it, rationale, alternatives considered, status.

**Adopt, don't duplicate.** If the repo already has a file doing one of these jobs (a status doc, a changelog, an architecture doc, a team context file), either move it into the bank or point to it from the map. Never keep two.

### Binding docs table

`README.md` lists every doc the bank treats as a source of truth, in a table:

| Doc | Purpose | Voice | Owner | Edit policy |
|---|---|---|---|---|
| `docs/spec.md` | What each page must contain | Short outline, written as the assignment brief | ❓ | Add your own section only; never edit others' |

**Voice** is how the doc is written (assignment-style outline, detailed spec, checklist, reference), so additions match it. Detail that doesn't fit a doc's voice goes in a separate file the doc links to. If a doc describes structure the repo doesn't have (a recommended folder that was never created), add a one-line drift note under the table instead of following it.

---

## Team repos

If git history shows more than one author, or the person says others work here, the repo is a team repo. Add:

**`memory-bank/team.md`** (~80 lines):

- **Owners**: a table of area, paths, owner's name, GitHub handle, and how to reach them. Mark unknown handles with ❓ and ask for them; don't infer a handle from a commit email.
- **Flow**: branch naming, the integration branch, who reviews, where PRs go (including the upstream repo if this is a fork, and whether you can open PRs there).
- **Outside your area**: a change to a file you don't own goes in its own PR, touches nothing else, and names the owner by handle in the description. Pre-existing breakage in someone else's area is recorded under Known problems with its owner before you fix anything; fix it only if the person asks.

**`memory-bank/people/<handle>.md`** (~40 lines each, optional): one contributor's own Works / In progress / Next, so parallel sessions by different people don't conflict on `status.md`. In team mode `status.md` keeps only cross-team state, Known problems and the sync marker.

Shared files hold team facts and are written for every teammate's agent, not just yours. Private preferences of one person go in their `people/` file or in their tool's own memory, never in a shared file.

---

## Entry point

Every agent tool reads a different file first. Make them all lead to the same place:

- `AGENTS.md` at the root is the entry point. It opens with a **"Never skip" block** of at most five lines: the rules the people have had to repeat, each with its date. A rule a person states a second time moves into this block. Then it says: read `memory-bank/README.md` and the files it lists, before doing anything else; and at the end of the session, update the bank as the README describes.
- `CLAUDE.md` holds one line, `@AGENTS.md`, so Claude Code loads the same instructions.
- Add a one-line pointer for any other tool the people use: `.github/copilot-instructions.md` for GitHub Copilot, `.cursor/rules/` for Cursor, `.clinerules` for Cline. Use the answers from step 0 rather than guessing; in a team repo, cover every teammate's tool. Keep the instructions themselves in `AGENTS.md` only.

### Living alongside a tool's own memory

Some tools keep their own memory (project memory, saved memories, rules files). When one runs alongside the bank:

- Project facts (branches, owners, status, decisions, conventions) go in the bank, where every session and every teammate can read them.
- The tool's memory holds only what is private to one person, plus a pointer: "Project memory lives in `memory-bank/`; read `AGENTS.md` first."
- If you find project facts in a tool's memory, move them into the bank and replace them with the pointer.

---

## Session protocol

**Start**: read `AGENTS.md` (the "Never skip" block first), then `memory-bank/README.md`. Run the check if there is one: it lists commits that changed the repo after the bank was last updated, and warns when the integration branch has moved past the sync marker. Then read `context.md`, `status.md` (and your `people/` file in team mode), and the top few entries of `log.md`. Read `notes.md` before anything that touches the people's preferences, `environments.md` before anything that pushes, opens a PR, previews or runs on a machine, and `team.md` before touching a file you might not own. Then read the repo docs and code your task needs. If anything contradicts the code, the code wins: note it and fix the bank.

**During**: when you learn something the next session will need, such as a preference, a gotcha, an owner, an approval or a decision, write it down in the same turn. Don't save it for the end; sessions end without warning.

**End** (or before you hand work back):

1. Check the work against the rubric (`docs/definition-of-done.md` or wherever the binding docs table points). Note any item not met in `status.md`.
2. `status.md` (or your `people/` file): move what you finished to "Works", update "Next", "Open questions" and Known problems. Update the sync marker if you merged from the integration branch.
3. `log.md`: add one entry at the top.
4. `notes.md`: add anything learned the hard way. `environments.md`: add any new limit and its handoff.
5. If you changed the stack, commands, branches or doc layout, update `context.md`. If ownership changed, update `team.md`.
6. Run the check (below) if the repo has one.
7. Commit the bank changes in the same commit as the work they describe. That keeps memory and code in step, and it is how the check spots commits the memory hasn't caught up with.

When someone says "update the memory bank", reconcile **every** file against the repo, not just the latest diff.

---

## Writing rules

1. **Point, don't copy.** Name the file and section that holds a fact (`docs/spec.md` §3) instead of restating it. Copies drift, and the same standard written in several places ends up contradicting itself. This applies inside the bank too: an index lists files, it doesn't repeat their content.
2. **Paths and sections, never line numbers.** Line numbers go stale with every edit. If the bank cites one document by section number (`§3`), name it in the README with a line of the form ``Section references (§N) point to `path/to/doc.md`.`` so the check can confirm the sections exist.
3. **Verify before you write.** Every claim about the repo comes from a file, a command's output or git history, including names a person gives you. If you can't check something, mark it ❓ and say what would confirm it.
4. **Write state, not story.** Status says what is true now (Works / In progress / Next), not a sequence of dated updates to replay. History belongs in `log.md` and git.
5. **Write the why.** A decision without its reason gets undone by the next session. Say what was tried and rejected, and who decided.
6. **Date what changes.** Each file has a `Last updated` line; log entries, status items and approvals carry ISO dates.
7. **Stay inside the budgets.** When a file grows past its budget, cut what's stale or split it and add the new file to the map.
8. **Don't store what git already has.** The log links to commits and PRs; it doesn't repeat diffs.
9. **Procedures are scripts.** If doing something takes more than one step (a preview, screenshots, a release, regenerating data), commit a script and let the memory name the command. A script can be run and checked; a remembered procedure gets rebuilt slightly differently each time.
10. **Never store secrets**, tokens, personal contact details or anything private you wouldn't put in the repo. Handles and names already public in the repo are fine; email addresses are not.
11. **Archive, don't delete.** Superseded files go to the repo's archive with a one-line note pointing to their replacement.
12. **Write for a stranger.** Plain sentences, full paths, no "as discussed". The next reader may be a different model, or a teammate's agent, with none of your context.

---

## Init workflow ("set up a memory bank")

0. **Ask before you survey.** Send the person one message with these questions, then start the survey while you wait. Record each answer as "(person, date)" until the repo confirms it.
   - Which branch is yours, and which branch does finished work merge into?
   - Is this repo a fork? Where should pull requests go, and can you open them there?
   - Who else works in this repo? For each: their area, the files they own, their GitHub handle.
   - How will the work be judged? Paste or attach the rubric, grading criteria or definition of done.
   - Which docs are binding, and which may we edit? Is any of them written in a set style?
   - Which AI tools does each person use, and where do sessions run (local, cloud, CI)?
   - Are there rules you've had to repeat to agents before?

   Check every name in the answers against the repo before saving it.
1. **Survey** the repo: tree, manifests, lockfiles, CI, existing docs, the README, all branches and remotes (`git branch -a`, `git remote -v`), the last ~30 commits and their authors.
2. **Find the sources of truth** that already exist, fill the binding docs table, and decide what the bank will adopt and what it will point to. If the rubric exists only as an image or on an outside site, transcribe it to `docs/definition-of-done.md` and add it to the table.
3. **Baseline health check.** Run, build or open every entry point once (each page, command or service). Record what is already broken under Known problems, with its owner and the date, so no later session mistakes it for its own breakage.
4. **Create** `memory-bank/` with the six files, plus `team.md` (and `people/` files if wanted) in a team repo, filled only from what you verified. Use ❓ for the rest. Set the sync marker.
5. **Wire** `AGENTS.md` (with its "Never skip" block), `CLAUDE.md` and any other tool pointers. If a tool's own memory already holds project facts, move them into the bank.
6. **Add the check.** If `scripts/check-memory.py` came with this prompt, keep it and run it (it needs only Python 3). If not, and the repo can run one, write a small script that fails on any path the bank or `AGENTS.md` mentions that doesn't exist, on any `memory-bank/` file missing from the map, on files over budget and on `§` references to sections that don't exist; that lists the commits made after the last change to `memory-bank/`; and that warns when the integration branch is ahead of the sync marker, when `team.md` has a path with no owner or a ❓ handle, and when a team repo has no rubric file. Mechanical checks catch drift better than review rituals.
7. **Read it cold.** Start a fresh session (or a subagent with no context), have it read only the entry point and the bank, and ask it: what is this project, what works, what's next, how do I run it, which branch do I work on and where does my PR go, whose file is `<some path>` and how do I change it, and how will this work be judged? Fix whatever it gets wrong or can't answer.

## Definition of done

- [ ] The six core files exist (plus `team.md` in a team repo), each with a `Last updated` date, inside its budget.
- [ ] Every claim is verified or marked ❓; nothing restates the binding docs; every name a person gave was checked against the repo.
- [ ] The binding docs table lists each doc's purpose, voice, owner and edit policy, and the rubric is one of them if one exists.
- [ ] Known problems lists what the baseline health check found, each with an owner.
- [ ] In a team repo, the owners table has no ❓ handles, or each ❓ is listed under Open questions.
- [ ] `environments.md` names every limit found so far and its handoff.
- [ ] `AGENTS.md` opens with the "Never skip" block, sends agents to the bank first and says how to maintain it; `CLAUDE.md` points to `AGENTS.md`.
- [ ] The check passes, if there is one.
- [ ] A cold read answers: what this is, what works, what's next, how to run it, which branch and PR target to use, whose file a path is, and how the work will be judged.
