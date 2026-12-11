# Memory bank report: v5.4 applied over an existing memory, in a game repository

Dec 11, 2026 · mech-game-ddev, a deterministic multiplayer auto-battler in Rust

## Summary

This is the first time v5.4 met a repository that already had a complete, working memory made by a
different prompt (a spec kickoff prompt). That memory lives in `context/`: a brief, a definition of
done, open questions, dated decision notes, a legacy audit, design notes, a todo, a setup file, work
files, log entries and its own check script, `context/check.py`, which CI runs. The repository is a
game about to go to playtesters. The design chosen was to keep `context/` as the one memory and fit
v5.4 onto it rather than add a `memory-bank/` folder: `context/README.md` and `context/setup.md` take
the role of `context.md` and the bank README; a new `context/status.md` holds Works, Current release,
Known problems and Open questions, with "Next" left in `context/todo.md`; a new `context/notes.md`
takes the gotchas out of `setup.md`; work, log and decisions stay as they are; `check.py` is extended
instead of adding a second script. Three entry folders are added for a game with outside players:
`context/playtests/`, `context/balance/` and `context/releases/`, plus a root `PATCH_NOTES.md` and two
new log fields, `Player-facing:` and `Compatibility:`. The maintainer reviews and merges.

Evidence below is from `origin/main` at commit `2f35ab8` and from v5.4 as committed here. The files
of the design were being written on a branch while this report was written, so this report covers
fit, not the result of a finished upgrade.

## Mapping table

| v5.4 file or rule | What `context/` had | Verdict | Evidence |
| --- | --- | --- | --- |
| `AGENTS.md` (4.1) | Root `AGENTS.md`: four "rules that cannot wait", two imports | equivalent | `AGENTS.md`, whole file (143 words) |
| `CLAUDE.md` holds `@AGENTS.md` (4.2) | `CLAUDE.md` is a copy of `AGENTS.md` | conflicts | v5.4 check `check_pointers` fails it |
| `context.md` Purpose | One paragraph | same | `context/README.md`, first paragraph |
| `context.md` Map | A crate-to-package ownership table; the crate list is in `SPECS.md` 5.1 | equivalent under another name | `setup.md`, "Code conventions for parallel work" |
| `context.md` Commands, smoke command | Check, test gate, `cargo check`; no run or smoke command in `context/` | missing (smoke) | `setup.md`, "Commands"; `cargo run` only in root `README.md` |
| `context.md` Workflow | Session routine, PR-only merges by the maintainer | same | `setup.md`, "Session routine" |
| `context.md` Environments | A cloud session cannot open a window; reference files on the maintainer's PC | equivalent, scattered | `setup.md`, "Repository facts" and "Gotchas" |
| `context.md` Outputs | Release zip commands and `release/README.txt` outside `context/` | missing in the memory | root `README.md`, packaging lines |
| `status.md` Works, Known problems | Nothing | missing | brief B10.4 forbids "a status block that every session rewrites" in the todo |
| `status.md` Next | The todo: phases, first unticked box is next | equivalent under another name | `context/todo.md`, header |
| `status.md` Open questions | Own file, 225 numbered rows, Open and Answered tables | equivalent under another name | `context/open-questions.md` (12,675 words) |
| `notes.md` | A dated "Gotchas and preferences" list | equivalent under another name | `setup.md`, last section |
| README index with limits | Index table, no limits | equivalent, limits missing | `context/README.md`, "Index" |
| Terms | None | missing | no glossary file |
| Entry guides | One README per folder | equivalent under another name | `work/README.md`, `log/README.md`, `decisions/README.md` |
| Binding docs, living or frozen | Brief (append-only), definition of done, `SPECS.md`, deliverables, with an order | equivalent, richer | `setup.md`, "Which source wins" |
| Outside stores | Not named as such | missing | `setup.md` gotcha on the maintainer's local clone |
| Work file (4.7) | Same name rule, same fields | same | `work/README.md` |
| Log entry (4.8) | Same name pattern; never edited after merge | same | `log/README.md`; the regexes in both checks are identical |
| Decision (4.9) | `YYYY-MM-DD-<slug>.md`, batches of answers, status `draft`, `stable`, `superseded by` | conflicts | `decisions/README.md`; `_templates/context-note.md` |
| Hard rules (who approves, what enforces) | 4 rules in `AGENTS.md`, 13 in `setup.md`; one approver for all | equivalent, enforcement not stated per rule | `setup.md`, "Rules that are easy to break" |
| Where a fact goes (5) | A table, one home per kind of fact | same, richer | `setup.md`, "Where things go" |
| Wrap prose near 100 characters | One line per paragraph | conflicts | 958 non-table lines over 200 characters in 162 files |
| Dated items `(YYYY-MM-DD)` | Gotchas prefixed `2026-12-09:` | equivalent under another format | `setup.md`, "Gotchas" |
| Reconcile (5) | None; brief says "keep the folder lean" | missing | brief B10.4 |
| The check (6) | `context/check.py`, nine numbered checks from the brief, in CI | equivalent, different rules | `context/check.py`; `.github/workflows/ci.yml` line 54 |

## What held up

- **Entries.** Work files, log entries and their name rules matched almost word for word. Two prompts
  written apart reached the same design, which is good evidence it is right. "Nothing keeps a list of
  entries" holds here too: 99 log entries in three days of parallel work and no list conflicts.
- **Which source wins and Where a fact goes.** Both had an equivalent in `setup.md`; nothing needed to
  change.
- **The status of a default.** v5.4's `proposed` decision and its "take the recommended option" rule
  match the repo's practice: open questions carry a proposed default and work continues on it.
- **The pointer rule for `CLAUDE.md`.** The repo keeps two copies of the same text. v5.4's pointer is
  the better rule, since copies drift; I would keep it and not adopt the copy.
- **Store little, point, never copy.** Applied without change. `SPECS.md` (62,112 words) is the one
  place for product behaviour, and the new files link to it.

## What broke or did not fit

**(a) There is no path for a memory made by something else.** Step 1 says "If a bank already exists,
follow 'Upgrading' below", and that section opens "Revise each file to match section 4". It assumes a
bank of this prompt's lineage. Here the memory had other names, a different check and a binding doc
that defines the memory itself: brief B10.4 lists every `context/` file and its format, and adds "Keep
the folder lean: change an existing file before adding a new one". The departure rule, "an `active`
decision about where bank content lives ... wins over this prompt's layout", is the right rule, but it
sits inside Upgrading and names only decisions, not a binding doc. Supported.

**(b) The check cannot run on a bank kept elsewhere.** `check-memory.py` sets `BANK = "memory-bank"`
as a constant, builds `REQUIRED` and `ALWAYS_READ` from it, and its `main` stops with "No memory-bank/
folder". The only argument is the repository root. There is no setting for the bank path or for file
names. A repo with its own check (here, one that enforces spec-before-code, ID coverage and question
numbers, which `check-memory.py` does not) would either run two checks or, following Upgrading's
"Replace the check", lose its own rules. Supported.

**(c) "Next" duplicates the plan.** The todo already orders the work, and the brief forbids a status
block that every session rewrites. A Next list in `status.md` would be a second copy. Supported.

**(d) One orientation file is too few, and "always-read" is not the only tier.** v5.4 imports three
fixed files. Here orientation is split across `README.md` (purpose, reading list, index) and
`setup.md` (routine, rules, commands). The repo also has a tier v5.4 lacks: the "Start here" list in
`context/README.md` asks a new session to read nine files in order, about 36,000 words, of which only
about 1,400 are imported. v5.4's size total cannot see that cost. Supported.

**(e) Open questions do not fit in `status.md`.** The Open section alone is 1,329 words for 15 rows;
eleven were raised on one day. The file holds 225 numbered rows, and the repo's check fails a
question number mentioned anywhere without a row. In an always-read file this would blow any sane
limit. Supported.

**(f) Decision names.** 4.9 says "Never number decisions: parallel branches take the same number." The
check enforces it with `NUMBERED = ^\d+-`, which also matches a date, so all 29 dated notes here fail.
A date prefix does not collide the way a sequence number does; the slug keeps names apart. Batches
are a second difference: one note records seven answers from one form, so a topic search by file name
misses them. The repo compensates with the Answered table, which links each question to its note.
Sequence collisions do happen here, for questions: one note records that a form's rows 58 to 60 were
renumbered Q71 to Q73 because the numbers were taken. Supported, with that nuance.

**(g) Binding docs are more than living or frozen.** The brief is append-only ("Never change the brief
except to add a dated context message"). The definition of done changes first, then `SPECS.md`, then
checklists. v5.4's rule puts Hard rules, `active` decisions and binding docs on one level ("hold until
a person changes them") with no order among them; the repo needs one. Supported.

**(h) "Write first, then size" assumes the agent writes the file.** Inherited files are already
written: `open-questions.md` is 12,675 words, the definition of done 6,655, the brief 5,445. The
brief cannot be shrunk, and splitting the questions file would break the repo check's rule 5 unless
that check changes too. v5.4 gives no rule for sizing a file the session must not or cannot rewrite.
Supported.

**Also found.** The 200-character line rule fails 958 lines across 162 files written to another
style. The repo's check tests relative Markdown links; v5.4's tests backticked paths; the files use
both.

## What a game repository needs that v5.4 has no place for

| Need | Evidence here | Generalizes? |
| --- | --- | --- |
| Feedback from outside users, many small reports, anonymized and coded | Brief B4.3: "Always anonymize any feedback"; playtesters next | Yes, to any project with outside users (beta testers, customers, support tickets). The fields differ by project; the shape (entry per batch, coded findings, status per finding) does not. |
| Release records: what shipped, from which commit, with which checksums and checks | `release/README.txt` names version 0.2.0; zip commands in root `README.md` | Yes, to any project that ships builds or packages. v5.4's Outputs says where things publish, not what was published when. |
| User-facing change notes apart from the developer log | The old `CHANGELOG.md` was retired at kickoff; the log speaks to sessions, not players | Yes, but the notes are a repo doc, not a bank file. The bank needs only a log field saying whether a change touched them. |
| Compatibility of a change | Four versioned things in code: `PROTOCOL_VERSION` (messages and match files), the `mgd/state/1` digest tag, `FILE_VERSION` in settings, `crates/sim/golden-digests.txt` | Yes, to any project with a data format, file format, protocol or public API. The code list is per repo. |
| Balance changes: a number, old, new, reason, evidence, what it invalidates | Balance numbers in `SPECS.md` section 12 and data tables; a change moves golden digests | Weakly. "Tuned parameters" fits ML hyperparameters or pricing rules, but I found no second repo here that needs it. Repo-specific as a named folder; the generic entry-folder mechanism below covers it. |

## Proposed changes for the next version

| # | v5.4 section | Proposed rule | Answers | Verdict |
| --- | --- | --- | --- | --- |
| 1 | 7, step 1; new subsection after "Upgrading" | "Adopting an existing memory: if the repo already keeps a memory under other names, map each file in section 3 onto it (same, equivalent, missing, conflicts), keep its names, add only what is missing, and record the map in the index." | (a) | generalizes |
| 2 | 5, "Which source wins"; remove from Upgrading | Move the departure rule to section 5 and widen it: an `active` decision or a binding doc about where memory lives wins over this prompt's layout. Record each departure in the index. | (a) | generalizes |
| 3 | 6 and the check | A bank root setting: the index names the bank root and the file playing each role (orientation, status, notes, manual, entry folders); the check reads them from there, defaulting to `memory-bank/`. | (b) | generalizes |
| 4 | 7, Upgrading, "Replace the check" | "If the repo already has a check, extend it or call one from the other so a session runs one command. Never drop a rule the old check enforced." | (b) | generalizes |
| 5 | 4.4 | "Next" may be one line pointing to the repo's plan file, when one exists and orders the work. | (c) | generalizes |
| 6 | 3 and 4.3 | A role may be filled by more than one file; the always-read set is what the index marks always-read, not three fixed names. If the repo has a "read before starting" list, the check counts it in the total. | (d) | generalizes |
| 7 | 4.4 | Open questions may live in their own on-demand file when they are numbered and cited elsewhere; `status.md` then holds the count and a pointer. | (e) | generalizes |
| 8 | 4.9 and the check | Forbid sequence numbers, not dates: allow `YYYY-MM-DD-<topic>.md`. The check's numbered-name test skips a leading date. | (f) | generalizes |
| 9 | 4.9 | A note may record a batch of answers from one person if a table elsewhere links each item to the note. | (f) | optional module |
| 10 | 4.6 and 5 | Binding docs gain an `append-only` kind, and the README records their order of precedence when there is more than one. | (g) | generalizes |
| 11 | 3, "Setting limits" | For an inherited file: measure it, set its limit at its size plus stated room, and list it under Open questions as a split candidate. Never rewrite a binding doc to fit. | (h) | generalizes |
| 12 | 6, line rule | A long prose line warns in files the bank did not write; it fails only in files the bank writes. | Also found | generalizes |
| 13 | 6, paths | The check tests relative Markdown links as well as backticked paths. | Also found | generalizes |
| 14 | 3 and 4, new "Optional entry folders" | The generating agent may add entry folders for records the project makes repeatedly. Each gets a name rule (a pattern), a format with discrete fields, a per-entry limit and an index row that states the pattern; the check reads patterns from the index instead of hard-coding three folders. | Game needs | generalizes (mechanism) |
| 15 | 14's catalogue | Feedback from outside users: one entry per batch, findings table with ID, kind code, area, severity, status code; people coded P1, P2. | Feedback need | optional module |
| 16 | 14's catalogue | Releases: one record per build given to users, with version, commit, date, artifact names and checksums, checks run and results. | Release need | optional module |
| 17 | 4.8 | Log entries may carry `User-facing:` (none, or the change-note rows added) and `Compatibility:` (none, or codes from a list the README defines from what the code versions). | Notes and compatibility needs | optional module |
| 18 | 14's catalogue | A "balance" or "tuned parameters" folder. | Balance need | repo-specific, do not adopt |
| 19 | 5, "Writing" | Recorded data that will be filtered or counted later goes in tables with discrete codes, not prose. | Game needs | generalizes |
| 20 | 5, "Writing" | Feedback from people outside the team is stored coded and anonymized. | Feedback need | generalizes |

## Open points for vetting

- **Proposal 3 adds configuration to a check that prides itself on being "the same in every repo".**
  Reading roles from the index keeps the script identical, but it makes the index load-bearing in a
  new way. Vetting should decide whether a default-plus-override is simpler than full roles.
- **Proposal 4 assumes the old check is worth keeping.** Here it is, because it enforces brief rules.
  A weaker inherited check might be better replaced. The rule may need "unless the maintainers agree".
- **Proposal 6's reading-list tier may be specific to kickoff-style rule books.** 36,000 words before
  acting is a cost worth flagging, but I saw it in one repo only.
- **Batch decisions (9).** They help a single approver answering forms, and they hurt lookup by name.
  I am unsure the gain outweighs that outside a repo with an Answered table.
- **Optional modules (15 to 17) rest on one game repo.** The generalization claims are reasoned, not
  observed. A second repo with outside users would confirm the field lists.
- **No result yet.** The design was being applied while this was written, so I could not report a
  cold read, check output or word counts for the new files. A follow-up after merge should.

## Addendum: the result, after the files were written

Written the same day, once the branch was complete (game repository pull request 90).

- The extended check passes with no warnings. Every session reads four files: 3,354 words against
  summed limits of 4,550. Before the change the "Start here" list asked for about 36,000 words; it is
  now those four files plus a table of what to open for which task. This supports proposal 6.
- Sizing inherited files (proposal 11) needed a third value besides a number: `no limit`, with a
  reason, for frozen records (the brief, the legacy audit, decided design notes), templates and
  scripts. Without it the check warns on every run about files nobody should shorten.
- Entry folders with many entries from before the limits existed needed one summary warning per
  folder (the count and the three largest), not one warning per entry.
- Codes collided with identifiers the repository's own check already reads: severities `S1` to `S4`
  and testers `P1`, `P2` look like definition-of-done items there. They became `sev1` to `sev4` and
  `tester-1`. A general rule follows for proposals 14 and 15: before fixing a code list, search the
  repository for identifiers of the same shape.
- The compatibility codes of proposal 17 came out as seven (simulation results, network protocol,
  match file, settings file, invite code, event log, mismatch report), each tied to a version
  constant or a format the code really has. The list cannot be written in the prompt; only the rule
  "derive the codes from what the code versions" generalizes.
- The work split cleanly into five parallel tasks with one file owner each (status, notes, record
  formats, check, this report), joined by one lead who owned the index and the root agent files.
  The index is the one shared file, so it is the one thing a parallel run must leave to the lead.
- Not done: a cold read by a fresh session, and the maintainer's choices on the format.
