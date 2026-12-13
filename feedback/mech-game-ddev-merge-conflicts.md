# Memory bank feedback: merge conflicts between parallel branches

Dec 13, 2026 · mech-game-ddev, a deterministic multiplayer auto-battler in Rust, memory fitted from v5.4

## Summary

Several agent sessions build work packages on their own branches at the same time, and a maintainer merges their pull requests one after another. After almost every merge, the next open pull request had conflicts. A replay of every merge on the default branch over about 30 hours found 17 with conflicts. 8 of them were only in memory and spec text, never in code. v5.4 already prevents conflicts in what it stores one file per entry: work files, log entries and decisions never conflicted. The conflicts came from what v5.4 says nothing about: shared tables that every branch adds to, a cell every branch rewrites, numbered items, an index kept by hand, long lines, and repo-wide sweeps. This report gives the evidence and proposes rules for the prompt's maintainers to judge. It changes nothing in the prompt.

## Method

For each merge commit, `git merge-tree --write-tree --name-only <parent1> <parent2>` lists the files that conflicted. Every merge on `main` from Dec 12 to Dec 13, 03:00 UTC was replayed: pull-request merges, and the branches' own merges of `main`.

## Evidence

| File | Merges with a conflict | Cause | Category |
| --- | --- | --- | --- |
| `SPECS.md` (decisions table) | 4 | two branches each appended a numbered decision row at the end of the same table | shared append-only table |
| `SPECS.md` (index by source) | with the above | a hand-kept index on one long line that every new decision edits | hand-kept derived index |
| `SPECS.md` (protocol bullets) | 2 | two packages each added a reading to the same one-line bullet | long lines |
| `context/status.md` | 5 | every branch rewrote the test-gate row's "N passed" count | hot cell |
| `PATCH_NOTES.md` | 3 | rows appended to the same Unreleased table | shared append-only table |
| `context/brief.md`, deliverable checklist | 2 each | entries appended at the same place | shared append-only table |
| Rust code, several crates | 9 | 5 from a cleanup sweep (renames, visibility) that touched every crate while packages were open; the rest from packages sharing files and one-line re-export lists | sweeps, shared files, long lines |
| `log/`, `work/`, `decisions/`, `playtests/` | 0 | one file per entry, as v5.4 says | already handled |

The repository numbers decisions (A1, A2 ...) and questions (Q1 ...) in shared tables; v5.4 says "Never number decisions", but this memory came from another prompt that numbers them, and the numbers are cited everywhere. Sessions picked number ranges by habit, with nothing to record or check them. The hand-kept index had already missed 27 entries when it was replaced by a script.

## What the project did

The maintainer chose these for the game repository (pull request 120 there):

1. No cell that every branch rewrites: the test-gate row holds no count; each branch's log entry records its own.
2. `merge=union` in `.gitattributes` for files that only gain lines (patch notes, the decisions table, answered questions, the brief), with a check that fails on what a bad union leaves: a row number, row or heading twice.
3. The decisions table moved to a file of its own so it can merge with union; the index is printed by a script, never committed.
4. A `Numbers:` line in the work file reserves the numbers a branch will use. The check fails on a number that two open branches claim or write, or that the default branch already uses, and prints the next free numbers. It reads only what `git fetch` brought, adding about 0.3 s.
5. A spec change that two open packages both touch merges first in its own small pull request.
6. Repo-wide sweeps run only when no package branch is open; each milestone's build plan says which package owns which files.
7. The check warns when another open branch changes the same files, and says which to merge first.
8. One sentence per line in Markdown, one re-export per `use` line in code.

## Proposals for the prompt

| # | Proposal | Why | Cost |
| --- | --- | --- | --- |
| 1 | Status holds no value that every branch rewrites (counts, sizes, versions); those go in the branch's log entry | the most frequent single conflict | none |
| 2 | Every shared file that branches add to is append-only, one item per line, and marked `merge=union`; the check fails on a duplicate row, ID or heading | union removes the conflict, the check catches a row edited on both sides | one `.gitattributes` line per file and a small check |
| 3 | An index that can be worked out from other files is generated on demand, never committed | a committed generated file still conflicts, and a hand-kept one goes stale | a script |
| 4 | Where a project numbers items, the work file reserves numbers and the check fails on overlaps across open branches, counting rows already written on them | numbers clash across branches whose work file is gone but whose pull request is still open | reads the fetched refs only |
| 5 | Session protocol: interface or spec changes shared by parallel work merge first, alone; repo-wide sweeps run when no other branch is open | sweeps caused most code conflicts | sequencing only |
| 6 | One sentence per line in bank files, so two branches only conflict when they change the same sentence | git merges by line | a style rule |
| 7 | The v5.4 check's "another in-flight branch changing the same files" warning also says which to merge first, and leaves out union files | makes the warning actionable | small |

A gotcha for proposal 2: GitHub's merge button does not use `.gitattributes` merge drivers, so the rule only helps where sessions merge the default branch into their branch locally before asking for a merge. v5.4 already says to do that ("Before merge. Merge the default branch in.").
