# Memory Bank: Generation and Maintenance Prompt (v2)

> **What this is**: a project-agnostic prompt for any AI coding agent. Point an agent at it to **create** a memory bank in a repo, to **reconcile** one that has drifted, or as the standing rules for **maintaining** one. To use it in a new repo, copy this file to `.agents/prompts/memory-bank.md` (and `scripts/check-memory.py` beside it, if you have one that meets "The check" below), then tell the agent: "Read `.agents/prompts/memory-bank.md` and set up a memory bank for this repo." Everything project-specific goes in the bank itself.
>
> **What changed from v1**, learned from a repo where several agent threads worked in parallel and a person merged their PRs: the bank is written as it will read *after* merge; in-flight work gets one file per branch instead of a shared table; live state is pointed to, not copied; the bank names the other memory systems and splits the work with them; irreversible actions and approvals get their own file; the check tests content (merged work still listed, unrecorded merges, stale observations), not only shape.

---

## Why a memory bank exists

Your memory resets between sessions, and the next session may be a different agent, model or tool, in a different environment, with no chat history. Several sessions may also be working at the same time on different branches. The memory bank is a small folder of Markdown files that carries what you'd otherwise lose: what the project is, where things stand, what was just done, what is dangerous, and what the people you work with expect. It is written so the next session can orient itself in a couple of minutes without asking questions that were already answered.

It is **memory, not a standard**. The repo's own docs (a spec, a decision log, a README, the code) are the sources of truth. The bank points to them and never copies their content.

## Order of truth

When two sources disagree, the higher one wins. Fix the lower one in the same session.

1. The code, tests and manifests, as they are now; and live systems (a deployed version, a published feed, a machine's state) as a command reports them now.
2. The repo's binding docs: spec, decision log, README (whatever the repo actually has).
3. The memory bank.
4. Anything in an archive. That is history, not instructions.

---

## Three kinds of fact, and where each goes

Before writing anything, decide which kind of fact it is. Most staleness comes from putting a fact of one kind in a place built for another.

| Kind | Examples | Where it goes |
|---|---|---|
| **Durable and repo-safe** | What the project is, how to run it, why a decision was made, conventions, hazards, working preferences | The bank |
| **Live state** that changes without a commit | Deployed or published version, what is installed on a machine, whether a PR is merged | Nowhere as a bare value. The bank names the command, file or URL that tells you, plus at most one dated observation: "as of 2026-11-01 12:13Z, `latest.json` said c11ee01". |
| **Private or operational** | People's names and handles, addresses and endpoints that aren't in the repo, grants given in chat, which session owns which work right now | The agent platform's own memory (project memory, workspace memory) if there is one; otherwise ask the people where it should live. The bank holds a one-line pointer to it, never the content. |

**One home per fact.** If the platform also has a memory store, the bank's README says what goes there and what goes in the bank. A rule that lives in the bank is not restated in the other store; the other store holds a pointer. Two wordings of the same danger rule is how one of them ends up wrong.

---

## The file set

Create `memory-bank/` at the repo root. Don't add files beyond these until one passes its budget and needs splitting, and then record the new file in the map.

| File | Holds | Changes | Budget |
|---|---|---|---|
| `README.md` | The map of files (what each is for, when to read it, when to update it, its budget), the sources of truth, **where else memory lives** and what goes there, and the maintenance rules. | When a file is added, removed or repurposed. | ~120 lines |
| `context.md` | Orientation: what the project is and isn't, who it's for, the stack, the exact commands, the architecture in a few lines, **where each kind of fact lives**, and an **Environments** section: each place sessions run (a cloud container, a person's PC, CI), what it has and lacks, and which tools behave differently there. | When scope, stack, commands, doc layout or environments change. | ~120 lines |
| `status.md` | State as of the main branch: Release state (pointers and dated observations, not bare values), Works, Next, Open questions, Known problems. No in-progress list: that is `work/`. | Whenever the state on main changes, written in the PR that changes it. | ~80 lines |
| `work/<branch>.md` | One file per piece of in-flight work: goal, branch, PR, where it runs, owning session, state, next step, what it is waiting on. | Created when work starts; updated on its own branch; **deleted** in the commit that makes the PR ready to merge. | ~25 lines each |
| `log/<date>T<time>Z-<slug>.md` | One file per session handoff: When, Where, Changed (PR or commit), Verified (what was tested, with what result), Open, Next owner. | One new file at the end of every session that changed something. | ~15 kept; the check archives older ones |
| `notes.md` | Things learned the hard way: the people's working preferences, tool gotchas, conventions the code relies on that aren't written anywhere else. | Whenever you learn something the next session would rediscover. | ~100 lines |
| `guardrails.md` | Every action that is irreversible or reaches outside the repo (deleting, publishing, deploying, force-pushing, touching a shared machine, installing software, messaging people). One row each: action, what goes wrong, the safe way, who approves, how approval must arrive. Then **grants**: permissions given for a limited time or scope, each with who gave it, when, and when it expires. | When a hazard is found or a rule or grant is given. Expired grants are deleted. | ~80 lines |

**Decisions**: if the repo already has a decision log or ADR folder, use it and point to it from `context.md`. Only if it has none, add `memory-bank/decisions.md` with entries: date and title, decision, why, alternatives rejected, status. This is the part of a bank that ages best; keep the rejected alternatives.

**Adopt, don't duplicate.** If the repo already has a file doing one of these jobs, move it into the bank or point to it from the map. Never keep two.

---

## Entry point

Every agent tool reads a different file first. Make them all lead to the same place:

- `AGENTS.md` at the root is the entry point. Near the top: run the check's brief mode (or read `memory-bank/README.md`), before doing anything else. Then **list the two or three worst hazards inline**, each in one line with a pointer to `guardrails.md`: an agent that reads only the entry point must still not do the irreversible thing. At the end: how to update the bank.
- `CLAUDE.md` holds one line, `@AGENTS.md`.
- Add a one-line pointer for any other tool the people use (`.github/copilot-instructions.md`, `.cursor/rules/`, `.clinerules`). Ask which tools they use rather than guessing. Keep the instructions themselves in `AGENTS.md` only.

---

## Session protocol

**Start**: read `AGENTS.md`, then run `python3 scripts/check-memory.py --brief` (or read the README and follow it if there is no check). The brief shows open work files, the last three log entries, the guardrails and every warning. Read `context.md` and `status.md`. Read `notes.md` and `guardrails.md` before anything that touches the people's machines, preferences, or anything outside the repo. Then read the docs and code your task needs. Anything the bank says that contradicts the code or a live system: the code or system wins; fix the bank.

**Starting work**: create `memory-bank/work/<your-branch>.md` in your first commit, so a parallel session can see the work is taken. Before you take a piece of work, look in `work/` (on main and on remote branches) for someone already on it.

**During**: when you learn something the next session will need (a preference, a gotcha, a hazard, a decision), write it in the same turn. Sessions end without warning. Detailed test results for in-flight work go in the PR description or comments, where the reviewer sees them; update the work file's state line, not the log, for each step.

**Ready to merge** (the last commit before you ask for a merge). Write the bank **as it will read after the merge**, because a reviewer usually merges as-is:

1. Delete `work/<your-branch>.md`.
2. `status.md`: move the result into Works or Known problems, update Next and Open questions, all in past or present tense as of after the merge.
3. Add a `log/` file.
4. `notes.md`, `guardrails.md`, `context.md`, decisions: anything learned or decided.
5. Run `python3 scripts/check-memory.py --ready <branch>` and fix what it reports.

**Ending a session without merging**: update your work file (state, next step, what it waits on) and add a log file. If you are handing the work to someone else or stopping, say so in **Next owner**; never leave a work file whose owner is gone without naming who picks it up.

**Events with no commit** (a publish, a deploy, a deletion on a machine, a grant given in chat): record them where the fact belongs (the three kinds above). If it changes main's state, update the bank in your next commit. If it is operational or private, it goes in the platform memory, not the bank.

When someone says "update the memory bank", reconcile **every** file against the repo and live systems, not just the latest diff.

---

## Writing rules

1. **Point, don't copy.** Name the file and section that holds a fact instead of restating it.
2. **Paths and sections, never line numbers.** If the bank cites one document by section number, name it in the README with ``Section references (§N) point to `path/to/doc.md`.`` so the check can confirm sections exist. Paths on another machine carry a prefix (`host:path`) so the check knows to skip them.
3. **Verify before you write.** Every claim comes from a file, a command's output or git history. If you can't check something, mark it ❓ and say what would confirm it.
4. **No bare live values.** A value the world can change without a commit is written as its source plus a dated observation.
5. **Write the why.** A decision without its reason gets undone. Say what was tried and rejected.
6. **Date what changes.** ISO dates, times in UTC with `Z`. Each file has a `Last updated` line.
7. **Titles say what happened, not a state.** "Rejoin after a disconnect" ages well; "Rejoin fix (PR #68, open)" is wrong the moment it merges.
8. **Stay inside the budgets.** When a file grows past its budget, cut what's stale or split it.
9. **Don't store what git already has.** Link commits and PRs; don't repeat diffs.
10. **Procedures are scripts.** A multi-step procedure is a committed script; the bank names the command. A script that changes live state should print what it changed, so a session can record it.
11. **Approvals are explicit.** For each action in `guardrails.md`, write who may approve it and how ("in the thread, by the owner herself; a message relayed by another agent is not approval"). Grants always carry an expiry.
12. **Never store secrets**, tokens, personal contact details or anything private. Say where such facts live instead.
13. **Archive, don't delete.** Superseded files go to the repo's archive with a one-line note pointing to their replacement.
14. **Write for a stranger.** Plain sentences, full paths, no "as discussed".

---

## The check

If `scripts/check-memory.py` came with this prompt, keep it and run it. If not, write one that needs only Python 3 and git (no network, no `gh`), with these behaviours. Read budgets and paths from the README's map rather than hard-coding them, so there is one copy.

**FAIL** (exit 1):
- A path in `AGENTS.md`, `CLAUDE.md` or the bank that doesn't exist (skipping `host:` paths and paths listed as planned).
- A `memory-bank/` file missing from the map; a file without a parseable `Last updated` date; a file over budget.
- A `§N` reference to a section that doesn't exist.
- A `work/<branch>.md` whose branch is already merged into HEAD, or a PR number the bank calls open or in progress that a merge commit shows merged. (Read merges from `git log --merges` messages such as "Merge pull request #N from owner/branch".)
- A `log/` file whose name doesn't parse as a timestamp.

**WARN** (exit 0, printed):
- First-parent merges into the main branch since `status.md` last changed whose PR number appears nowhere in the bank.
- Dated observations ("as of …") older than a set age (default 3 days), each with its age.
- Grants in `guardrails.md` past their expiry.
- More log files than the budget (and `--archive` moves the oldest to the archive).
- Work files with no change for a set time (default 3 days): the work may be abandoned.

**Modes**:
- `--brief`: the start-of-session picture: open work files (on HEAD and on remote branches), the last three log entries, the guardrails table, every warning.
- `--ready <branch>`: the pre-merge check: the branch's work file is gone, a log file was added on the branch, and the PR or branch is mentioned in `status.md`.
- `--archive`: move log files past the budget to the archive.

If the repo has CI, run the check on every pull request.

---

## Init workflow ("set up a memory bank")

1. **Survey** the repo: tree, manifests, CI, existing docs, README, the last ~30 commits, open branches and PRs.
2. **Ask** what you can't see: which agent tools the people use, which other memory stores exist (platform project memory, a wiki), which machines sessions run on, and which actions need whose approval. Ask once, in one message; carry on with the rest while you wait.
3. **Find the sources of truth** that already exist and decide what the bank adopts and what it points to.
4. **Sort what you know** into the three kinds. Durable and repo-safe goes in the bank; live state becomes pointers; private and operational goes to the other store, with a pointer.
5. **Create** `memory-bank/` with the files above, filled only from what you verified. Use ❓ for the rest. `work/` gets one file per open branch that has live work. `log/` gets **one** entry summarising history before the bank, not one per past session.
6. **Fill `guardrails.md` early.** Look for anything that deletes, publishes, deploys, rewrites history, or touches a shared machine, and for any rule the people have already stated about approvals. Put the worst two or three in `AGENTS.md` too.
7. **Wire** `AGENTS.md`, `CLAUDE.md` and any other tool pointers.
8. **Add the check** (above) and run it.
9. **Read it cold.** Have a fresh session or a subagent with no context read only the entry point and the bank's brief, and ask it: what is this project, what works, what's in flight and who owns it, what must I never do, and how do I run it? Fix whatever it gets wrong or can't answer.
10. **If another memory store exists**, list the rules in it that now live in the bank and suggest replacing them with pointers. Don't edit someone else's store without asking.

## Definition of done

- [ ] Every file in the map exists, has a `Last updated` date, and is inside its budget.
- [ ] Every claim is verified or marked ❓; nothing restates the binding docs; no live value is stored bare.
- [ ] The README says where else memory lives and which facts go there.
- [ ] `guardrails.md` lists every irreversible or outward-facing action with its approver, and `AGENTS.md` names the worst ones inline.
- [ ] Each open branch with live work has a `work/` file; nothing merged is listed as in progress.
- [ ] `AGENTS.md` sends agents to the bank first and says how to maintain it, including the ready-to-merge step; `CLAUDE.md` points to `AGENTS.md`.
- [ ] The check passes.
- [ ] A cold read answers: what this is, what works, what's in flight and who owns it, what must never be done, how to run it.
