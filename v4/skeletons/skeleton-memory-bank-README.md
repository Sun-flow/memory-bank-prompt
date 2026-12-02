<!-- SKELETON for `memory-bank/README.md`. Ceiling: 600 words. Read when you need to find or file something.
     The check reads the Words column and the Skip section, so keep those names. Words is a budget for files
     that load without being asked, and a ceiling for files read on demand. Raising one is the person's call.
     List an entry folder even before its first file exists. Delete the rows and sections that don't apply.
     Replace every <placeholder>. Delete every comment, including this one, when you fill it in. -->
# Memory bank map

Rules: `.agents/prompts/memory-bank.md`. Check: `python3 scripts/check-memory.py`.

## Files

| Path | Holds | Read | Update | Words |
|---|---|---|---|---|
| `AGENTS.md` | Entry point: hard rules, start, ready to merge | Loaded by every tool | When a hard rule or the protocol changes | 500 |
| `memory-bank/README.md` | This map | To find or file something | When a file or folder is added | 600 |
| `memory-bank/context.md` | Purpose, map of the project, commands, flow | Every session | When any of those change | 700 |
| `memory-bank/status.md` | What works, what is next, problems, questions | Every session | When a merge changes them | 500 |
| `memory-bank/notes.md` | Preferences, gotchas, conventions, hazards | Every session | The turn you learn one | 1200 |
| `memory-bank/work/` | One file per branch in flight | When the check shows overlap | Branch start to merge | 300 |
| `memory-bank/log/` | One file per finished piece of work, newest 12 | When a title touches your task | At merge | 200 |
| `memory-bank/decisions/` | One file per decision topic | When a title touches your task | When one changes | 600 |
| `<dir>/AGENTS.md` | Rules for `<dir>/` only | Loaded when working there | When a local rule changes | 300 |

## Sources of truth

<!-- The repo's own binding docs. The bank points to them and never copies them. -->
| Path | What it is | Living or frozen | Agents may edit |
|---|---|---|---|
| `<path/to/doc.md>` | <requirements, spec, architecture record> | <living | frozen> | <yes | with approval | no> |

<!-- Only if the bank cites sections by number: -->
Section references (§N) point to `<path/to/doc.md>`.

## Outside the repo

<!-- Where live and private facts are kept. Each store points into the bank by path; none restates a rule. -->
| Store | Holds |
|---|---|
| <agent platform memory> | <live state; one person's own preferences> |
| <issue tracker, with link> | <backlog and bug reports> |

## Skip

<!-- Paths named in the bank that the check should not test for existence, one per line, or "None". -->
None
