# Memory bank: what we learned and what to change

Nov 12, 2026 · @mae

## Summary

The bank's slow-changing parts held up; its live state went stale within an hour and nothing noticed. On main today, `status.md` still lists #68 and #72 as waiting for review (both merged on 2026-11-01), never mentions the merged roster pak (#71), and names a friend feed version two publishes old. `check-memory.py` prints OK on all of it. Project memory carried the real state instead, and grew a second copy of the bank's rules to do it.

The root causes are four, and each change below answers one:

1. **The bank only moves when a commit lands.** Here the big state changes were not commits: mae's merges, publishes, hosted matches, tests and deletions on mae-mini.
2. **Parallel threads share one status table and one log.** Each branch carries its own copy until merge, so main shows whichever merged last, and branches conflict on the same lines.
3. **No division of labour with the other memory.** The bank rightly kept friends' names and addresses out, but never said where they go, so project memory took them and then the rules around them too.
4. **The check tests shape, not truth.** It confirms paths and budgets but cannot tell that a PR it calls open is merged.

The revised prompt (attached in the thread as `memory-bank-prompt-v2.md`) builds these fixes into a new repo from the start. Nothing in this repo has been changed yet.

## What happened after the bank was built

The bank merged in [#70](https://github.com/Sun-flow/Prophecy-Rebuild/pull/70) at 12:08Z on 2026-11-01. In the next hour four threads kept it up; then main stopped moving (last merge #73 at 13:08Z) and only the health bar branch touched it again, on 2026-11-02, still unmerged. The prompt and `check-memory.py` were copied from TrackFlow unchanged, so every finding here is about the generic design.

| Date (UTC) | Event | What the bank on main says |
| --- | --- | --- |
| 11-01 12:13 | Friend feed c11ee01 published | Feed is a5ac88e; Live build ❓ |
| 11-01 12:16 | #71 roster pak merged | Not mentioned anywhere |
| 11-01 12:16 | #72 trim merged | "Open for review" |
| 11-01 13:06 | #68 disconnect fix merged | "Waits for mae's review" |
| 11-01 13:10 | Trim thread deleted \~720 MB on mae-mini, on her word | Not recorded |
| 11-01 night | Overnight testing grant ("go all", this night only) | Not recorded |
| 11-02 01:30 | #67 health bars working, mae saw the colours | Only on the unmerged branch |
| 11-09 | Health bar thread resolved with #67 still open | Nothing records who owns #67 now |

**What held up.** `AGENTS.md` raising the two worst dangers inline (linked copies, publishing) worked; threads followed them. `decisions.md` with rejected alternatives is still accurate eleven days on. `notes.md` "Testing on mae's PCs" was read and obeyed. The cold-read step caught real gaps at setup.

**What went wrong, in detail.**

- **Snapshots of live state.** Feed version, Live build contents and PR states were written as values. Every one went stale at the next outside event, and the only fix path was "a later thread notices".
- **Branch-local status.** #68's thread made five memory-only commits on its own branch; #67's thread did the same a day later. Each branch's `status.md` was right for that branch and wrong for main. #73 needed a merge of main to settle the shared lines.
- **Log budget used up on day one.** 11 of the 15 allowed entries were reconstructed history, so the first new thread already had to archive. Parallel threads also wrote entries out of time order (12:30Z sits between 12:50Z and 12:40Z), and titles froze state ("PR #69, open" after it merged).
- **Two memories, same rules.** Project memory repeats `notes.md` almost line for line on test etiquette, linked-copy dangers, publishing steps and the one-operator rule, in different words. Two copies of a danger rule is how one of them ends up wrong.
- **Things the bank had no place for.** Approvals and who may give them, grants with an expiry, which thread owns which piece of work, private names and addresses. All of it went to project memory by default.
- **The check's staleness test is fooled by its own success.** It lists commits after the last commit touching `memory-bank/`. Because every PR touches the bank, that list is always empty after a merge, even when the content is wrong.

## Proposed changes to the bank's structure

Seven changes, in order of how much staleness each would have prevented here.

1. **Write the bank as it will read after merge.** The last commit before a PR is marked ready moves its item to Works, writes the log entry in past tense, and removes the in-progress entry. mae merges as-is, so main is right the moment she merges. This alone would have fixed the #68, #71 and #72 rows.
2. **One file per piece of work, not a shared table.** Replace the In progress table with `memory-bank/work/<branch>.md`: goal, PR, where it runs, owner thread, state, next step. A thread creates its file on its own branch, and the ready-to-merge commit deletes it. Two threads never edit the same lines, and a file whose branch is already merged is a mechanical error the check can catch.
3. **Point to live state; don't copy it.** A value the world changes without a commit (feed version, what Live runs, what is installed on mae-mini) is written as the command or URL that tells you, plus at most one dated observation: "as of 2026-11-01 12:13Z, `latest.json` said c11ee01". The check prints the age of every such line.
4. **Name the other memory and split the work.** The bank README gets a "Where else memory lives" section: repo bank for anything safe to commit and durable (what, how, why, hazards, conventions); project memory for private facts (friends' names, addresses, mae's in-game name), live operations (what was published, grants, which thread owns what) and anything that changes without a commit. Each rule has one home; the other side holds a one-line pointer. Project memory would shrink by roughly half.
5. **A guardrails file.** `memory-bank/guardrails.md` holds every irreversible or outward-facing action as a row: action, what goes wrong, the safe way, who approves, and how approval must arrive ("mae in the thread herself; a relayed message is not enough"). Time-bound grants go here too, each with an expiry. `AGENTS.md` keeps its inline list of the top three. Today these rules are split across `notes.md`, `AGENTS.md` and project memory.
6. **An environments section.** One place per machine or runner: cloud Linux, mae-mini over Remote Control, maes2024. For each: what's installed, which tools differ (`py` not `python`, PowerShell 5.1, no `gh`), which folders are approved, which copies are safe to touch. Paths on another machine carry a prefix (`mae-mini:local\dev\test\`) so the check skips them on purpose rather than by luck.
7. **A log that survives parallel threads.** One file per entry, `memory-bank/log/2026-11-01T1300Z-phase-hold.md`: no merge conflicts, and order comes from the filename. Fields: When, Where, Changed, Verified, Open, Next owner. Titles say what happened, never a state that can change. At setup, reconstructed history is one summary entry, not eleven.

Two smaller rules round it out. Test results for in-flight work go in the PR, which is where mae reviews them; the bank records the outcome at merge. That would have removed most of the seven memory-only commits. And a thread that resolves with its PR still open must hand the work file to the coordinator or name the next owner, as #67 shows.

## Proposed changes to check-memory.py

The script should catch wrong content, not just broken shape. Run against main today, the first two checks below would have failed loudly on 2026-11-01 at 13:08Z.

| Check | Today | Proposed | Would have caught |
| --- | --- | --- | --- |
| Merged work still listed | None | FAIL when a work file's branch, or a PR number marked open, is merged into HEAD (read from merge commit messages, no `gh` needed) | #68, #72 shown as open |
| Unrecorded merges | Lists commits after the last commit touching `memory-bank/`, which is always empty after a merge | WARN for every first-parent merge since `status.md` last changed whose PR never appears in the bank | #71 never mentioned |
| Live-state age | None | Print each "as of" line with its age; WARN past a set age (say 3 days) | Feed version, Live build ❓ |
| Grant expiry | None | WARN for any grant in `guardrails.md` past its expiry | Overnight grant |
| Log order and size | Counts `###` headings | Sort entries by filename, FAIL on bad names, `--archive` moves the oldest past the limit | Out-of-order entries, hand archiving |
| Budgets | Hard-coded in the script, copied from the README | Read from the README's map, so there is one copy | Drift between the two |
| Dates | "Last updated" must exist | Must parse, and must be no older than the newest dated line in the file | Stale headers |

Two more modes make it easier to use than to skip:

- `check-memory.py --brief` prints the start-of-session picture in one go: open work files, the last three log entries, the guardrails, and every warning. A new session runs one command instead of reading five files to find out what's live.
- `check-memory.py --ready <branch>` is the pre-merge check: the branch's work file is gone, a log entry exists, and `status.md` mentions its PR.

The repo has no CI. A small GitHub Action running the check on every PR would show mae a red mark on a PR whose bank is wrong, before she merges. That is optional; the `--ready` step covers most of it.

## How the prompt changes

The revised prompt is a full replacement for `.agents/prompts/memory-bank.md`, saved as `memory-bank/memory-bank-prompt-v2.md` in the project files and attached in the thread. It keeps v1's core (order of truth, point don't copy, procedures are scripts, cold read) and adds what this repo had to learn.

| Area | v1 | v2 |
| --- | --- | --- |
| Kinds of fact | Everything verified goes in the bank | Sort first: durable (bank), live state (pointer plus dated observation), private or operational (platform memory, with a pointer) |
| Other memory | Not mentioned | README names it and splits the work; one home per fact |
| In-flight work | Shared In progress table in `status.md` | `work/<branch>.md`, deleted when the PR is ready |
| When to update | End of session | Ready-to-merge commit writes the bank as it will read after merge |
| Log | One shared file, \~15 entries | One file per entry; history before the bank is a single entry |
| Hazards and approvals | General rule against secrets | `guardrails.md` with approver, how approval arrives, and grants with expiry; worst ones inline in `AGENTS.md` |
| Environments | Implied in `context.md` | Required Environments section; `host:` path prefix |
| Init | Survey, build, check, cold read | Adds asking about tools, other stores, machines and approvals; cold read also asks "who owns what" and "what must I never do" |
| The check | Shape only | Content checks, `--brief`, `--ready`, `--archive`; spec written into the prompt so a new repo can build it |

The prompt describes the improved check but this repo's script hasn't been changed yet. Two ways to go from here: update `check-memory.py` and migrate this repo's bank to v2 in one PR (about a session's work, including fixing today's stale `status.md`), or keep v2 for new repos only and just fix today's stale state here.
