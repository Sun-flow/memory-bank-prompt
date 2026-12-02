# Memory Bank Retrospective: Cinema-Seat-Manager

> **Date**: 2026-11-12
> **Scope**: how the shared memory-bank prompt (`.agents/prompts/memory-bank.md`) and its check (`scripts/check-memory.py`) held up over this repo's first two days. That covered setup, the CLI build, the web interface, drag and multi-seat selection, and the GitHub Pages deploy: 9 work commits and PRs #1 to #4.
> **Evidence**: the repo at `7c79d7c` (main after PR #4), its git history, the memory bank files, and the four project threads.
> **Companion files**: `memory-bank.md` (draft v2 prompt) and `check-memory.py` (draft v2 check), both in this folder.

---

## 1. Summary

The prompt did its main job. Every session read the bank first, every work commit updated it, and decisions mae made on day one (1-based numbering, numeric seats, all-or-nothing reserves through `reserveSeat()`) were still respected two days and three threads later. The writing rules (point don't copy, write the why, verify before writing) produced a bank that a stranger can read.

The weak point is **time**. The prompt describes how to write memory at the moment work is committed, but most of what went stale here changed *after* that moment: a PR merged, a deploy passed, a feature was revised in the next request, the project grew past its spec. The check can't see any of this. At HEAD it reports `OK` with no warnings, while the bank says the Pages PR is still waiting for review (it merged), says two decisions are "pending mae's review" (both merged), and describes the project as a command-line prototype (it has a deployed web page).

**The five changes that matter most:**

1. Make status merge-aware: add an "after a merge" step to the protocol, and have the check warn when `status.md` or `decisions.md` names a PR or branch that git shows as merged.
2. Run a short setup interview at init, covering tools, the person's own machine, review and merge habits, and known ambiguities, so these aren't guessed and then reverted.
3. Handle scope changes explicitly: record the change, ask once about amending the spec, and keep `AGENTS.md` and `context.md` in step.
4. Give decisions a lifecycle (`proposed`, `active`, `revised`, `superseded`), and revise one decision per evolving feature instead of stacking entries.
5. Make open questions reach the person: each has an "asked" marker, and the end-of-session reply carries the unasked ones.

---

## 2. What worked

| What | Evidence |
|---|---|
| Memory committed with the work | All 9 non-merge commits from `42d55cc` to `3cc92fc` touch `memory-bank/`. |
| Decisions carried across sessions and threads | The web thread routed every seat action through `runCommand` and `reserveSeat()`, as decided on 2026-11-10. Numbering stayed 1-based in the page and the API. |
| The person's own words kept | `decisions.md` quotes mae ("numbers, definitely"; "all invalid input should be referred as such…"). |
| Requirements given a binding home | The setup agent wrote `docs/spec.md` with numbered sections, and the bank cites §N throughout. The check verifies the § references. |
| Real gotchas captured | `notes.md` → Environment and tools: the jsDelivr 403 in the cloud container and how to route around it for screenshots, `--disable-warning=ExperimentalWarning`, `.ts` import extensions. Each of these would have cost the next session time. |
| Bank read first | The web thread's first message: "I'll first read the existing seat code and memory bank…". |
| Budgets respected | Every file is inside its budget. |
| Cross-repo reuse | The prompt and check were copied unchanged from Prophecy-Rebuild and TrackFlow, and the setup took about three minutes (23:15 to 23:18 UTC). |

---

## 3. Recurring stress points

Each item gives what happened, the evidence, the cause in the prompt, and the fix in v2.

### 3.1 Status goes stale at merge time *(highest impact)*

- **What happened**: the bank was last updated in `3cc92fc` (21:11:15Z), on the PR #4 branch. PR #4 merged a minute later (`7c79d7c`) and the first deploy passed at 21:16Z. The bank still says:
  - `status.md` → In progress: "GitHub Pages build and deploy workflow… in a PR for mae's review. The first deploy happens when it merges."
  - `status.md` → Next: "mae reviews the GitHub Pages PR, then checks the first deploy."
  - `decisions.md`: "active, pending mae's review on PR #3" (merged in `f4ed5a4`), and "pending mae's review" on two PR #2 decisions (merged in `cd307ba`).
- **Why**: the protocol says to commit memory with the work, which is right, but a merge changes the state without a commit from the agent. Nothing in the prompt says to update after a merge. The check runs `git log --no-merges`, and since every work commit touched the bank, its "commits since memory" warning never fires.
- **Fix (v2)**: an "After a merge" protocol step; start-of-session reconciles check warnings first; review state is banned from decisions; the check warns on merges after the last bank change, on PRs and branches under In progress that have merged, and on "pending" decisions whose PR merged. Run against this repo, the v2 check reports all three stale facts above; the current check reports `OK`.

### 3.2 Pushing to a branch whose PR has already merged

- **What happened**: PR #2 merged at 20:04:55Z. The single-click confirmation commit `9bd259e` was pushed to the same branch at 20:05:20Z and missed the merge. mae caught it ("pr #2 already merged, are you sure these changes made it?"), and it went out as PR #3. The same branch name was then reused for PRs #3 and #4.
- **Why**: the lesson went into `log.md` only, not `notes.md`, so it isn't a standing rule. The prompt has no step that checks PR state before pushing.
- **Fix (v2)**: a "before pushing to a branch that already has a PR, check whether it merged" rule under During, and a rule that a lesson in the log that could recur also goes in `notes.md`.

### 3.3 Scope drift past the binding spec

- **What happened**: `docs/spec.md` §1 and the `AGENTS.md` project line still say "command-line prototype". The project now has a local web server, a Tailwind page, JSON saves and a deployed Pages site. `context.md` was patched in pieces, so it says both "state held in memory for the life of the run" and that the page saves to JSON. `status.md` lists "ask mae whether to add the web interface to the spec" as an open question, but no thread message asked it.
- **Why**: the prompt has no idea of a scope change. The order of truth makes the spec binding, so agents correctly left it alone, but nothing told them to raise it or to keep the entry point's description current.
- **Fix (v2)**: a "Scope changes" section. The person's request is the authority; record a decision, ask once about amending the spec, and update `context.md` and `AGENTS.md` in the same session.

### 3.4 Decisions stacked instead of revised

- **What happened**: the web UI's click behaviour changed four times in about 14 hours (06:17Z to 20:09Z). Three of those changes added a new decision. Only one (single-click confirmation, `9bd259e`) revised an existing entry in place, which is the pattern v2 recommends. The oldest web decision still says "Clicking a free seat reserves it" with status `active`, which the two later entries contradict. `decisions.md` reached 95 lines in two days, and the check doesn't budget it at all.
- **Why**: the prompt's decision format has a status field but no lifecycle values, and no guidance for a feature that evolves request by request.
- **Fix (v2)**: statuses `proposed / active / revised / superseded / reversed`; one decision per evolving feature, revised in place, with earlier behaviour kept under Alternatives; superseding marked in the same commit; a 150-line budget in the check.

### 3.5 Open questions that never reach the person

- **What happened**: two questions have sat in `status.md` since 2026-11-11: whether `reservations/*.json` should be git-ignored, and whether the spec should cover the web interface. The first was mentioned once in the PR #2 reply and never answered. The second was never asked. The project chat's "are we wrapped up?" answer said yes, with no mention of either.
- **Why**: the prompt treats `status.md` as the place questions go, but `status.md` isn't the person's inbox.
- **Fix (v2)**: each open question carries date, owner and an `asked` marker; the end-of-session reply includes unasked ones; a question asked and ignored becomes a `proposed` decision on the recommended option, instead of being asked again every session.

### 3.6 A snapshot doc treated as living

- **What happened**: `docs/plan.md` says "approved… and built… The code is now the source of truth", so it is a snapshot. But `context.md` → Where facts live still sends readers there for "files, functions, messages, commands, tests". Its command table (§6) lacks `reserve <row> <a>-<b>` and the multi-seat form; its tooling table (§1) lacks `npm run web` and `npm run build:pages`. Two sessions added rows to its file table, so it was half maintained. The check only scans the bank and entry files.
- **Fix (v2)**: every doc in the sources of truth is marked living or snapshot. Snapshots carry a frozen header and aren't routed to for current facts. Living docs are listed in `check.json` so the check covers them.

### 3.7 The check pushed agents to stop backticking paths

- **What happened**: `notes.md` says "don't backtick paths for files that haven't been created yet". So `reservations/<date>.json` and `dist/index.html` appear unbackticked, and nothing checks them. Separately, the sxs-agent copy of the script has project-specific exclusions edited into it (per `decisions.md`), which breaks the prompt's claim that the script "works unchanged".
- **Fix (v2)**: the check skips placeholders (`<…>`) and git-ignored outputs, and reads repo settings (`planned_paths`, `living_docs`, budgets) from `memory-bank/check.json`, so the script itself stays identical across repos.

### 3.8 Setup choices guessed, then reverted

- **What happened**: the prompt says "Ask which tools they use rather than guessing". The setup agent still added a Copilot pointer, inferred from TrackFlow notes about Codespaces. It was removed in the next commit after mae answered "for now, claude is in charge". In the same exchange, mae had to ask for the tooling choice to be explained in context before choosing.
- **Why**: the instruction is one clause in a bullet list, and init has no step that asks the person anything.
- **Fix (v2)**: an explicit setup interview (step 5 of init): tools, the person's machine, review and merge habits, plan-first or not, and the ambiguities already visible, all in one message, each with a recommendation.

---

## 4. Gaps in how the memory bank was used

| Gap | Evidence | v2 answer |
|---|---|---|
| **The person's machine isn't recorded.** | The threads knew mae's PC has Node 24, uses PowerShell and keeps clones in `~\Github` (the `npm start` thread). `notes.md` → Environment covers only the cloud container. | `notes.md` → Environments keeps the agent's and the person's machines apart; the interview asks for it. |
| **No register of outputs outside the repo.** | A claude.ai demo artifact was hand-updated through PR #3 and never updated for Pages' Save/Load. The log calls it "not in the repo" and gives no link. The Pages URL is in the root README but not in `context.md`. The first deploy's result (passed; the page couldn't be opened from the cloud) isn't in the bank. | Outputs register in `context.md`: each output's location, its source, and whether it stays current. |
| **Two memories, no rule between them.** | The platform's project memory restates the spec bullet by bullet and repeats setup guidance. The repo bank is the real one. | "Platform memory" section: pointers and cross-repo preferences only. |
| **Preferences learned here weren't written down.** | `notes.md` → Working with mae has one learned preference, imported from earlier repos (confirm a plan first). The habits mae showed here (asking for options explained in context with a recommendation, asking for a runnable demo to try, answering questions in terse batches) aren't recorded. ❓ These are my reading of the threads; mae should confirm them. | During: write preferences as you learn them; init step 2 imports preferences from earlier repos with their source named. |
| **"Works" became a changelog.** | `status.md` → Works has dated "added" bullets and four different test counts (42, 62, 68, and 72 in the log). | Works lists capabilities with the command that shows them; no volatile numbers. |
| **The cold read wasn't evidenced.** | Neither the setup log entry nor the thread mentions init step 6 being run. ❓ It may have run silently. | The log entry must say the cold read was done and what it changed. |
| **The meaning of "session" was unclear.** | In threads that last a day and take several requests, the web thread wrote one entry per request, which worked, but the prompt says "per session". | Define it as one entry per unit of work handed back (a PR or a request). |

---

## 5. Proposals, mapped to the drafts

| # | Proposal | v2 prompt section | v2 check |
|---|---|---|---|
| 1 | Merge-aware status and an after-merge step | Session protocol → After a merge; Start step 2 | Warns on merges since the last bank change, merged PRs and branches under In progress, and pending decisions on merged PRs |
| 2 | Check PR state before pushing to an existing branch | Session protocol → During | No |
| 3 | Setup interview | Init workflow step 5 | No |
| 4 | Requirements home for chat-given specs | Init workflow step 4 | § checks (unchanged) |
| 5 | Scope changes | Scope changes | No |
| 6 | Decision lifecycle and one decision per evolving feature | The file set → Decisions | `decisions.md` budget 150 |
| 7 | Open questions with an asked marker | Open questions; End step 9 | No |
| 8 | Living vs snapshot docs | Living and snapshot docs | `living_docs` in `check.json` |
| 9 | Outputs register | Outputs register | No |
| 10 | Person's machine kept apart from the agent's | The file set → `notes.md`; interview | No |
| 11 | Platform memory rule | Platform memory | No |
| 12 | Current-state formats, no volatile numbers | status.md formats; Writing rule 7 | No |
| 13 | Placeholders and ignored paths; config outside the script | Writing rule 3; `check.json` | Skips `<…>` and git-ignored paths; reads `memory-bank/check.json` |
| 14 | Lessons in the log promoted to notes | Session protocol → During | No |
| 15 | Cold read recorded | Init step 9; Definition of done | No |

**What I deliberately kept**: the order of truth, the file set and budgets, the writing rules, "commit memory with the work", and the one-entry-point design. These worked and are the reason the bank was useful at all. v2 adds about 120 lines to the prompt; the longest new sections (scope, open questions, outputs) apply to most repos.

**What I left out**: automation that needs GitHub API access (checking PR state from the API rather than merge commits), because the check should keep working offline with Python 3 alone. Squash or rebase merges don't leave a "Merge pull request" commit. In repos that use them, the merged-PR warning won't fire, but the "commits since memory" warning still will.

---

## 6. The check, before and after, on this repo at `7c79d7c`

Current check:

```
OK: checked 6 memory files and 2 entry files
```

v2 check (same repo, no bank changes):

```
WARN  merge(s) landed after memory-bank/ was last updated, so status.md was written before they merged. …
        7c79d7c 2026-11-11 Merge pull request #4 from Sun-flow/claude/project-thread-i5uee8
WARN  status.md lists branch claude/project-thread-i5uee8 under In progress, but it merged in 7c79d7c after the memory was last updated
WARN  decisions.md says a decision is pending on PR #3, which merged: set its status to active (or revised)
OK: checked 6 memory files, 2 entry files and 0 living docs
```

The two PR #2 decisions say "pending mae's review" without naming the PR, so the v2 check can't tie them to a merge. Under v2's rule, review state wouldn't be written into decisions at all.

---

## 7. Suggested rollout

1. **Pilot here.** Replace the prompt and check in this repo with the v2 drafts, add `memory-bank/check.json` with `docs/plan.md` marked as a snapshot (or `docs/spec.md` as living), and fix the stale items listed in §3.1, §3.3 and §3.6. Ask mae the two open questions in §3.5.
2. **Then copy to the other repos** (Prophecy-Rebuild, TrackFlow-Company-Overhaul, sxs-agent). For sxs-agent, move its in-script exclusions into `check.json`.
3. **Re-check after a week of use**, the same way as this review: does the v2 check stay quiet only when the bank is actually current?
