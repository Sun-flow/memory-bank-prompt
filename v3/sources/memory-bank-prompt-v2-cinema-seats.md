# Memory Bank: Generation and Maintenance Prompt (v2)

> **What this is**: a project-agnostic prompt for any AI coding agent. Point an agent at it to **create** a memory bank in a repo, to **reconcile** one that has drifted, or as the standing rules for **maintaining** one. To use it in a new repo, copy this file to `.agents/prompts/memory-bank.md` and `scripts/check-memory.py` beside it, then tell the agent: "Read `.agents/prompts/memory-bank.md` and set up a memory bank for this repo." Both files work unchanged. Everything project-specific goes in the bank, including the check's settings (`memory-bank/check.json`).
>
> **v2 changes** (from the Cinema-Seat-Manager retrospective, 2026-11-12): a setup interview, a home for requirements given in chat, scope-change handling, merge-aware status, decision lifecycles, open questions that reach the person, a split between the person's machine and the agent's, an outputs register, living vs snapshot docs, platform memory, and a check that warns on stale state.

---

## Why a memory bank exists

Your memory resets between sessions, and the next session may be a different agent, model or tool, in a different environment, with no chat history. The memory bank is a small folder of Markdown files that carries what you'd otherwise lose: what the project is, where things stand, what was just done, and what the people you work with expect. It is written so the next session can orient itself in a couple of minutes and pick up the work without asking questions that were already answered.

It is **memory, not a standard**. The repo's own docs (a spec, a decision log, a README, the code) are the sources of truth. The bank points to them and never copies their content.

## Order of truth

When two sources disagree, the higher one wins. Fix the lower one in the same session.

1. The code, tests and manifests, as they are now, and git history (what merged, and when).
2. The repo's binding docs: spec, decision log, README (whatever the repo actually has).
3. The memory bank.
4. Snapshot docs (a build plan that was approved and built, a design note) and anything in an archive. That is history, not instructions.

Memory kept by the agent platform (a "project memory", a chat's saved facts) sits below the bank. See "Platform memory".

---

## The file set

Create `memory-bank/` at the repo root with these files. Don't add more until a file passes its budget and needs to be split, and then record the new file in the map.

| File | Holds | Changes | Budget |
|---|---|---|---|
| `README.md` | How this memory works: the map of files, the sources of truth for this repo (each marked **living** or **snapshot**), and the maintenance rules. | Rarely. When a file is added, removed or repurposed, or a doc changes class. | ~120 lines |
| `context.md` | Orientation. What the project is and isn't, who it's for, the stack and the exact commands, the architecture in a few lines, **where each kind of fact lives**, and the **outputs register** (below). | When scope, stack, commands, doc layout or outputs change. | ~100 lines |
| `status.md` | Current state only, under Works / In progress / Next / Open questions / Known problems (formats below). | Every session that changes the state of the work, and after every merge. | ~80 lines |
| `log.md` | Handoffs, newest first. One short entry per unit of work handed back (a PR or a request): date, where it ran, what changed (link the PR or commit), what was left open. | At the end of every unit of work that changed something. | Last ~15 entries; older ones move to an archive file |
| `notes.md` | Things learned the hard way, under three headings: **Working with <person>** (preferences, how they review and merge), **Environments** (the agent's environment and the person's own machine, kept apart), **Conventions** the code relies on that aren't written elsewhere. | Whenever you learn something the next session would otherwise rediscover. | ~100 lines |
| `decisions.md` | Only if the repo has no decision log or ADR folder; otherwise point to that. Entries as described under "Decisions". | When a decision is made, revised, superseded or reversed. | ~150 lines, then archive superseded entries |
| `check.json` | Optional settings for `scripts/check-memory.py`: extra budgets, planned paths, living docs to check. Keeps the script identical across repos. | When the check needs a repo-specific setting. | Small |

**Adopt, don't duplicate.** If the repo already has a file doing one of these jobs (a status doc, a changelog, an architecture doc), either move it into the bank or point to it from the map. Never keep two.

### status.md formats

- **Works**: what the project can do now, as capabilities, each with the command or page that shows it. Not a history: no "added on" bullets, no test counts or other numbers that change with every commit (the command gives the number). History goes in `log.md`.
- **In progress**: one line per piece of unfinished work: what it is, its branch, its PR, the environment working on it, and **what "done" means** (usually "PR #N merged"). Two sessions read this to avoid picking up the same work.
- **Next**: numbered, in order, each a thing a session could start.
- **Open questions**: each with the date raised, who answers it (usually the person), and whether it has been **asked** (and where). See "Open questions".
- **Known problems**: bugs and limits that are real now.

### Decisions

Entry format: date and title; decision; rationale (with the person's own words when they made the call); alternatives considered; **status**, one of `proposed`, `active`, `revised YYYY-MM-DD` (edited in place, with one line on what changed), `superseded by <title>`, or `reversed`.

- Review state ("pending review on PR #3") doesn't belong in a decision. It goes stale the moment the PR merges. Put it in `status.md` → In progress.
- When a feature evolves through several requests in a row, revise its one decision rather than stacking a new entry per request, and keep the earlier behaviour as a line in "Alternatives" so nobody brings it back.
- When a new decision overrides part of an older one, mark the older one `superseded` or `revised` in the same commit.

---

## Entry point

Every agent tool reads a different file first. Make them all lead to the same place:

- `AGENTS.md` at the root is the entry point. Near the top it says: read `memory-bank/README.md` and then the files it lists, before doing anything else; and at the end of the session, update the bank as the README describes. Its one-paragraph project description must match the current scope (see "Scope changes").
- `CLAUDE.md` holds one line, `@AGENTS.md`, so Claude Code loads the same instructions.
- Add a one-line pointer only for the tools the person says they use (see the setup interview): `.github/copilot-instructions.md` for GitHub Copilot, `.cursor/rules/` for Cursor, `.clinerules` for Cline. Don't add one because another repo of theirs has it. Keep the instructions themselves in `AGENTS.md` only.

## Platform memory

Some agent platforms keep their own memory for a project or a person. If yours does:

- The repo bank is the source of truth for this repo. Platform memory holds pointers to it ("Cinema-Seat-Manager: start at AGENTS.md") and facts that span repos (the person's preferences across projects, which repos share this prompt).
- Don't copy the spec, status or decisions into platform memory. A copy there goes stale with no check to catch it.
- When a preference applies beyond this repo, write it in `notes.md` **and** note in platform memory that it exists, so the next repo can import it.

---

## Session protocol

**Start**:

1. Read `AGENTS.md`, then `memory-bank/README.md`.
2. Run `python3 scripts/check-memory.py`. Its warnings matter as much as its failures: they list commits and merges made after the bank was last updated, and work that `status.md` calls in progress but git shows as merged. **Reconcile those first**: move merged work to Works, close or update its decision, and commit that on its own if your task is unrelated.
3. Read `context.md`, `status.md` and the top few entries of `log.md`. Read `notes.md` before anything that touches the person's preferences or an environment. Read `decisions.md` before changing anything a decision covers.
4. Read the repo docs and code your task needs. If anything you read contradicts the code, the code wins: note it and fix the bank.

**During** (write it down in the same turn; sessions end without warning):

- When the person answers a question: record the answer (a decision, with their words), close the question in `status.md`, and ask about anything the answer leaves open. An answer is not a go-ahead to build unless they say so.
- When you learn a preference, a gotcha or a convention: `notes.md`. If you put a lesson in a log entry ("pushed after the PR merged, so the commit missed it"), and it could happen again, it also goes in `notes.md` as a rule.
- When the work goes beyond the binding docs: see "Scope changes".
- **Before pushing to a branch that already has a PR**, check whether that PR has merged. If it has, start a fresh branch from the default branch (or follow the repo's rule) and open a new PR, and say so to the person.
- When you publish or deploy something outside the repo (a demo, a hosted page, a shared document): add it to the outputs register.

**After a merge** (yours or the person's, as soon as you know): move the item from In progress to Works, update Next, set any `proposed` decision it carries to `active`, and record the result of any deploy it triggered. A merge changes the state of the work without a commit from you, so this step is the one most often missed.

**End** (or before you hand work back):

1. `status.md`: current state, in the formats above.
2. `log.md`: one entry at the top.
3. `notes.md`: anything learned the hard way.
4. `decisions.md`: new or changed decisions, with statuses.
5. `context.md`: if the stack, commands, doc layout, scope or outputs changed.
6. Living docs: if your change makes a living doc wrong (a command list, a file table), fix it now.
7. Run the check and fix what it reports.
8. Commit the bank changes in the same commit as the work they describe.
9. In your reply to the person, include any open question that hasn't been asked yet.

When someone says "update the memory bank", reconcile **every** file against the repo and its git history, not just the latest diff.

---

## Scope changes

Requirements drift: a command-line prototype grows a web page, a local tool gets deployed. When the work you're asked to do goes beyond what the binding docs describe:

1. Do the work if the person asked for it; their request is the authority.
2. In the same session, record a decision that names the scope change and the request behind it.
3. Ask the person once whether the binding doc should be amended, and record that as an open question marked "asked". Never change a binding doc without their agreement.
4. Update the scope paragraph in `context.md` ("what this is and isn't") and the project line in `AGENTS.md`, so neither describes a smaller project than the one that exists.

## Open questions

An open question that sits in `status.md` and is never put to the person stays open for ever. For each one:

- Note the date raised and who answers it.
- Ask it in your next reply to the person, with your recommendation, and mark it `asked YYYY-MM-DD`.
- When it's answered, move it to a decision (or a note) and delete it from `status.md`.
- If it was asked and the person moved on without answering, don't re-ask every session. Take your recommended option if it can be undone, record it as a decision with status `proposed`, and say so.

## Outputs register

In `context.md`, keep a short table of everything the project has produced outside the source tree: deployed sites, demos, shared documents, published packages. For each: what it is, where it lives (a URL or a location, never a credential), what it's built from, and whether it updates itself or goes stale. For example, "GitHub Pages site, built by `.github/workflows/pages.yml` on every push to main: always current" next to "demo artifact, hand-published from an earlier version: frozen, not updated".

## Living and snapshot docs

List each repo doc in the README's sources of truth as one of:

- **Living**: kept true as the code changes (the spec, the README, an architecture doc). Add it to `living_docs` in `check.json` so the check covers its paths and § references.
- **Snapshot**: true when written, then frozen (an approved build plan, a design note). Put a header on it saying so, with its date. Don't route current facts to it from `context.md`'s "where facts live"; point to the code instead.

---

## Writing rules

1. **Point, don't copy.** Name the file and section that holds a fact (`docs/spec.md` §3) instead of restating it. Copies drift, and the same standard written in several places ends up contradicting itself.
2. **Paths and sections, never line numbers.** If the bank cites one document by section number (`§3`), name it in the README with a line of the form ``Section references (§N) point to `path/to/doc.md`.`` so the check can confirm the sections exist.
3. **Backtick real paths; write placeholders with angle brackets.** The check verifies every backticked path. A path pattern such as `reservations/<date>.json` is skipped, and so are git-ignored outputs such as `dist/`. For a path you plan to create, add it to `planned_paths` in `check.json` rather than leaving it unbackticked.
4. **Verify before you write.** Every claim about the repo comes from a file, a command's output or git history. If you can't check something, mark it ❓ and say what would confirm it.
5. **Write the why**, in the person's words when they made the call. Say what was tried and rejected.
6. **Date what changes.** Each file has a `Last updated` line; log entries, status items and decisions carry ISO dates.
7. **No volatile numbers in current-state files.** Test counts, line counts and coverage figures belong in a log entry (as of that date) or nowhere; the command gives the current figure.
8. **Stay inside the budgets.** When a file grows past its budget, cut what's stale or split it and add the new file to the map.
9. **Don't store what git already has.** The log links to commits and PRs; it doesn't repeat diffs.
10. **Procedures are scripts.** If doing something takes more than one step (screenshots, a release, regenerating data), commit a script and let the memory name the command.
11. **Never store secrets**, tokens, personal contact details or anything private you wouldn't put in the repo. A person's OS, shell and tool versions are fine; their email address is not.
12. **Archive, don't delete.** Superseded files go to the repo's archive with a one-line note pointing to their replacement.
13. **Write for a stranger.** Plain sentences, full paths, no "as discussed". The next reader may be a different model with none of your context.

---

## Init workflow ("set up a memory bank")

1. **Survey** the repo: tree, manifests, lockfiles, CI, existing docs, the README, the last ~30 commits.
2. **Import from earlier repos**, if the person points you to them or platform memory names them: take this prompt and the check script unchanged, and carry over their working preferences into `notes.md` with the source named ("from TrackFlow-Company-Overhaul `memory-bank/notes.md`"). Carry over preferences, never project facts.
3. **Find the sources of truth** that already exist, decide what the bank adopts and what it points to, and mark each living or snapshot.
4. **Give the requirements a home.** If the person gave requirements in chat and the repo has no spec, write them to `docs/spec.md` with numbered sections (`## 1. Purpose`, …), keep their wording, and record that as the first decision. The bank cites it as §N. Never make the bank itself the home of the requirements.
5. **Run the setup interview.** Ask these in one message, with a recommendation for each where you have one, and record the answers (decisions or `notes.md`). Anything unanswered becomes an open question marked "asked":
   - Which agent tools will work in this repo? (Decides the entry-point pointers.)
   - Where does the person run things themselves: OS, shell, runtime versions, where they keep clones? (Goes in `notes.md` → Environments, apart from the agent's environment.)
   - How do they review and merge: do they merge PRs themselves, and should a PR stay open for follow-ups or close per request?
   - Must a plan be confirmed before building?
   - Any ambiguities in the requirements you can already see (numbering, data types, error handling, interaction mode). List them now, rather than discovering them mid-build.
6. **Create** `memory-bank/` with the files, filled only from what you verified. Use ❓ for the rest.
7. **Wire** `AGENTS.md`, `CLAUDE.md` and the pointers for the tools the person named.
8. **Add the check.** Keep `scripts/check-memory.py` unchanged and put any repo-specific settings in `memory-bank/check.json`. If no script came with this prompt, write one that fails on missing backticked paths, unmapped bank files, missing dates, budgets and bad § references, and warns on commits and merges after the bank's last change and on in-progress items that git shows merged.
9. **Read it cold.** Start a fresh session (or a subagent with no context), have it read only the entry point and the bank, and ask: what is this project, what works, what's next, how do I run it, and what should I ask the person? Fix whatever it gets wrong. Record in the log entry that the cold read was done and what it changed.

## Definition of done

- [ ] The files exist, each with a `Last updated` date, inside its budget.
- [ ] Every claim is verified or marked ❓; nothing restates the binding docs.
- [ ] Requirements live in a binding doc, not in the bank.
- [ ] `AGENTS.md` sends agents to the bank first, says how to maintain it, and describes the current scope; `CLAUDE.md` points to `AGENTS.md`; pointers exist only for the tools the person named.
- [ ] The setup interview was sent, and every answer is recorded or listed as an asked open question.
- [ ] The check passes with no stale-state warnings.
- [ ] The cold read was done and is mentioned in the log: it answers what this is, what works, what's next, how to run it.
