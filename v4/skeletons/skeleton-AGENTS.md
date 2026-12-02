<!-- SKELETON for `AGENTS.md` at the repo root. Budget: 500 words. Loaded by every session.
     Beside it, `CLAUDE.md` holds the single line: @AGENTS.md
     Replace every <placeholder>. Delete every comment, including this one, when you fill it in. -->
# <Project name>

<What the project is, in one line.>
<Who it is for and what it is trying to achieve, in one line.>

## Hard rules

<!-- Seven rules at most, a sentence or two each. Only actions that can't be undone or that reach outside the repo, and rules a
     person has stated twice. End each with what enforces it, or `advisory` if nothing does. -->
- <Action>: <who approves it>. Instead: <the safe way>. (enforced by <branch protection | CI | hook>)
- <Action>: <who approves it>. Instead: <the safe way>. (advisory)

Details and reasons: `memory-bank/notes.md`, under Hazards.

## Start

1. Run `python3 scripts/check-memory.py` and read everything it prints.
2. Read these three files in full:
   - @memory-bank/context.md
   - @memory-bank/status.md
   - @memory-bank/notes.md
3. Run the smoke command from `memory-bank/context.md` before you change anything.
4. Open what your task touches. The check lists the decisions, log entries and work in flight;
   `memory-bank/README.md` maps everything else.
5. Before you take work, read the in-flight list for the same task or the same parts of the project.

## While working

- Start from the current `<default branch>`, in a worktree or clone no other session is using.
- Your branch's first commit adds `memory-bank/work/<branch>.md`. Push it straight away.
- Write preferences, gotchas, hazards and decisions into the bank in the turn you learn them.
- Keep your work file current. It is the handoff if the session ends here.

## Ready to merge

In the last commit before you ask for a merge, write the bank as it will read after the merge.

1. Delete your work file.
2. Add one entry to `memory-bank/log/`.
3. Edit `memory-bank/status.md` only if what works, what is next or a known problem changed.
4. Update `memory-bank/context.md`, `memory-bank/notes.md` and `memory-bank/decisions/` for what changed.
5. Re-date or remove old status items you can verify. Fix every mention of anything renamed or removed.
6. Run the check and fix what it reports.
7. Put open questions to the person, each with your recommendation.

Full rules for the memory bank: `.agents/prompts/memory-bank.md`.
