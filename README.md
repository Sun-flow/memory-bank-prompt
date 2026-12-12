# Memory bank prompt

A one-shot prompt that has an AI coding agent build a memory bank in any repository: a small set of files that gives any agent a quick, clear picture of the project, its goals, its current state and how to work on it. A check script (`check-memory.py`) finds drift between the bank and the repo.

## Current version: v5.4 (approved 2026-11-19)

- Prompt: [`v5/memory-bank-prompt-v5.4.md`](v5/memory-bank-prompt-v5.4.md)
- Check and tests: [`v5/check-v5.4/`](v5/check-v5.4/) (33 tests; run `python3 -m pytest v5/check-v5.4/test_check.py` from outside that folder)

To use it, copy the prompt and `check-memory.py` into the target repo and tell the agent to read the prompt and set up the memory bank. After that the prompt is not read again: everything needed to maintain the bank lives in the bank itself.

## Draft: v5.5 (awaiting approval)

- Prompt: [`v5/memory-bank-prompt-v5.5.md`](v5/memory-bank-prompt-v5.5.md)
- Check and tests: [`v5/check-v5.5/`](v5/check-v5.5/) (38 tests)

Nine small changes from the mech-game-ddev report; see the version history below. Use v5.4 until this is approved.

## How the prompt improves

1. A repo runs the current version and works with its bank for a while.
2. An agent in that repo writes a feedback report: what held up, what broke, what it would change.
3. The report is vetted here. Claims are checked against the repo, repo-specific requests are dropped, and only changes that generalize to any repository are kept.
4. The result is a new version saved as new files. Earlier versions are never edited.

## Layout

| Folder | What it holds |
|---|---|
| `v2/` | Three independent per-repo rewrites of v1 (sxs-agent, Prophecy-Rebuild as "rea", a collab project) and `bank-sxs.py`, a tool draft |
| `v3/` | First composite of the v2 reviews; `sources/` holds the Cinema-Seat-Manager review, its v2 draft and check |
| `v4/` | v4 prompt, the cleaned v4, a "what not how" draft, file skeletons (a separate proposal, not adopted), check and tests |
| `v5/` | v5 to v5.5. `check/` is the check written for v5.2; `check-v5.4/` is the current check; `check-v5.5/` is the draft's |
| `feedback/` | Reports from repos that used a version: sxs-agent retro and analyses behind v2, the TrackFlow upgrade report on v5.3 that led to v5.4, and the mech-game-ddev report on v5.4 that led to v5.5 |

v1 is not here. It lives at `.agents/prompts/memory-bank.md` and `scripts/check-memory.py` in `Sun-flow/TrackFlow-Company-Overhaul`.

## Version history

- **v1**: the original prompt and check, used in TrackFlow, sxs-agent and Cinema-Seat-Manager.
- **v2**: three separate rewrites, one per repo, each with its own analysis.
- **v3**: one composite of four reviews (TrackFlow, sxs-agent, collab, Cinema-Seat-Manager). Singleton files plus entry folders for work, log and decisions.
- **v4**: research pass plus a cleaned version; skeletons proposed separately.
- **v5**: rebuilt from a cross-model review of the cleaned v4, with no fixed blocks written into the bank. v5.1 gave each file its own generate and maintain guide; v5.2 folded in four reviews; v5.3 added a checkable definition of done and was the first version run on a real repo (TrackFlow).
- **v5.4**: fixes from the TrackFlow upgrade report. The generating agent sets each file's word limit for its repo and records it with a reason; the check holds no fixed limits.
- **v5.5** (draft): from the mech-game-ddev report, where v5.4 met a repo that already had a memory made by another system. Adds a path for replacing such a memory; moves the rule on repo layout decisions into the bank rules and limits it to what the check can honour; Next may point to a plan file; open questions take one line; binding docs record how they may change and which wins. The check accepts dated decision names, tests relative Markdown links, and gives one size warning per entry folder. Most of the report's other proposals (role mapping, extra entry folders, a configurable check) were not adopted.
