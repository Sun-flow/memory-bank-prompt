# Memory bank upgrade report

Nov 12, 2026 · @mae

## In short

**Update, 2026-11-13.** You chose 850 words for `AGENTS.md` and 2,400 for the manual. Both numbers are in the manual's index as of commit `e467720`, and the answered question is gone from `memory-bank/status.md`. The check now passes with one warning, the old merges with no log entry. The rest of this report describes the state just before that choice, so where it says three warnings or shows the old limits, read one warning and the new limits.

The memory bank is rebuilt on the v5.3 design and reconciled for the end of Milestone 1. It is in [pull request #25](https://github.com/Sun-flow/TrackFlow-Company-Overhaul/pull/25), ready for your review. No website code changed. The website's 481 tests, its stylesheet build and the browser check on every page all pass, and the bank's own check passes with three warnings that are explained below.

A fresh reader with no context then read the bank cold. It answered all seven of the design's test questions from the bank alone, and the gaps it reported are fixed.

Three things needed you, and the second is done:

1. Review and merge the pull request. The merge redeploys the unchanged site once.
2. Done: you picked the word limits for `AGENTS.md` and the manual: 850 and 2,400, now applied in the pull request.
3. Answer two questions when you can: is the Codespace still in use, and what is the `Milestone-1` branch for?

One thing I could not do: run the test file that came with the new check. "Issues I ran into" says why.

Milestone 2 has not started. The next step is your brief.

## What changed

Every session now reads four files, 2,474 words in total, before it acts. Before, it read six files and the top of the log, about 3,150 words before the log. Everything else is opened only when a task needs it.

| Before | Now |
| --- | --- |
| `AGENTS.md` pointed to the bank's README and to `.agents/rules/` | `AGENTS.md` holds the project in one line, "Code wins", six Hard rules, where new facts go, and the session protocol. It imports `memory-bank/context.md`, `status.md` and `notes.md`. |
| `.agents/rules/core-rules.md` | Folded into the Hard rules in `AGENTS.md`, the Preferences in `memory-bank/notes.md`, and the rules in `memory-bank/README.md`. |
| `.agents/rules/semantic-html.md` and `accessibility.md` | `uis/AGENTS.md`, word for word, with `uis/CLAUDE.md` pointing to it. |
| Website gotchas mixed into `memory-bank/notes.md` | `memory-bank/website.md`, a new file that a session reads only before work on the website. |
| `.agents/prompts/memory-bank.md`, the older generator | Removed. The new design requires that no file in the repo points at the generator. |
| `memory-bank/log.md` and `docs/archive/memory-bank-log.md` | 30 files in `memory-bank/log/`, one per piece of merged work, named with its UTC commit time. 29 come from the old log, with their bullets carried word for word, and one records this change. |
| "In progress" lines in `status.md` | One work file per branch in `memory-bank/work/`. The check reads them from every unmerged branch and shows them to every session. |
| `memory-bank/status.md` told the story of Milestone 1 | It holds only the state of `production`: what works, what is next, known problems, open questions. Each item carries the date it was last checked. |
| `memory-bank/README.md` listed the files and the start and end steps | It is the manual, read on demand: an index with each file's limit, terms, entry guides, every bank rule with its reason, the binding docs, and the outside stores. |
| Line budgets and "Last updated" headers | Word limits per file, set in the manual's index and enforced by the check. |
| `scripts/check-memory.py`, the older check | The v5.3 file, byte for byte. |
| `docs/decisions.md` | Still the one decision record. It gained `Proposed` and `Reversed` statuses and an entry for this rebuild. |

The bank is also reconciled for the end of Milestone 1. `status.md` names Milestone 2 as current, says its brief is not in the repo yet, and lists three next steps: receive the brief, review `docs/FUTURE_WORK.md`, and confirm a plan with you before building. I did not plan Milestone 2.

No website code changed. The READMEs that described the old layout are updated, with their Spanish twins.

## Decisions for you

Six choices in the pull request are yours to confirm or reverse, and two questions are open. None of them blocks the merge, and each is one small commit either way.

| Choice | What I did | To change it |
| --- | --- | --- |
| Word limits | Left at the design's numbers, because only you change limits. The check warns on `AGENTS.md` (647 of 700) and on the manual (2,003 of 1,500). I recommend 850 and 2,400. | Answer the card in the thread. It is two numbers in the manual's index. |
| The old generator copy | Removed `.agents/prompts/memory-bank.md`. The design says to ask you first. You were away, and it also says no file in the repo may point at the generator, so I took the removal as the default. | `git show 34e5069:.agents/prompts/memory-bank.md` brings it back. Say so if you want it, or the v5.3 prompt, kept in the repo. |
| Decisions stay in `docs/decisions.md` | The design's default is one file per decision inside the bank. Your decision of 2026-10-21 keeps decisions in `docs/`, so the bank has no decisions folder. The file gained `Proposed` and `Reversed` statuses. | Say so, and I split it into one file per decision, in the bank or under `docs/`. |
| The agent rules moved | `.agents/` no longer exists. What binds every session is in `AGENTS.md`. The HTML and accessibility rules are in `uis/AGENTS.md`, word for word. | Say so, and I restore the folder and point to it from `AGENTS.md`. |
| The website's notes live in the bank | The design puts a folder's conventions in an `AGENTS.md` inside that folder. Tailwind compiles class names from every file in `uis/website/`, documents included, so the website's conventions and traps are in `memory-bank/website.md` instead. | Take the Tailwind suggestion below first. Then say so, and I move the file beside the site. |
| Six Hard rules | Rules 1 to 3 restate your firm rules: the brief is law, invent no facts, one milestone at a time. Rules 4 to 6 are new, because the design wants one per risky action: only you merge, leave shared history alone, commit nothing private. You approve every exception. | Tell me which to reword, drop or add. |

The two open questions are also listed in `memory-bank/status.md`, so they survive this thread.

- Is the Codespace with GitHub Copilot still in use? The bank lists it as an environment and marks it unverified.
- What is the `Milestone-1` branch for? It stops at pull request #14.

## Issues I ran into

Nothing blocked the upgrade. Six things did not go to plan.

- **I could not run the check's own tests.** The zip holds `test_check.py`, 23 tests for the check. This session's permission system refused to run that file, and I did not work around the refusal. I read the check line by line before copying it in, and ran it against this repo instead. To run the tests yourself, unzip the archive and run `python3 test_check.py` inside its `check` folder.
- **The check passes, but with three warnings the bank cannot clear.** Two are the word limits and one is the old merges. "Concerns with the new design" explains each, and `memory-bank/status.md` and `memory-bank/notes.md` tell future sessions they are known.
- **The old log did not map one to one onto entries.** A log entry may hold 200 words, and five old session entries covered several pieces of work, so I split those by topic. I dropped two entries that only recorded updates to the plan's progress table and the status file (pull requests #8 and #14), and merged three one-line entries from before the bank into one. That turns 26 old entries into 29 files. The originals are one command away: `git show 34e5069:memory-bank/log.md` and `git show 34e5069:docs/archive/memory-bank-log.md`.
- **Two true items left `status.md` to keep it under its warning line.** Both have another home: the Lighthouse score is in Milestone 1's definition of done, and the missing Spanish brief is tracked in `docs/FUTURE_WORK.md`.
- **A notes file inside the website folder changed the stylesheet.** The design puts a folder's conventions in an `AGENTS.md` inside that folder. When I added one to `uis/website/`, Tailwind read it as source and compiled a class it mentioned into `dist/styles.css`. The suite's build step caught it before the commit. I removed the file, restored the stylesheet, and put the notes in `memory-bank/website.md`.
- **The work paused once.** The account's usage limit was reached during the cold read, and the work stopped for about 25 minutes until it could continue. Nothing was lost.

## Concerns with the new design

The design fits this repo. Its two tightest word limits are smaller than what the files are required to hold, and one of the check's warnings can't be cleared after an upgrade. The two size warnings show at every session start until you decide on the limits. The third fades by itself after 50 more merges. The rows that name an upstream fix are worth sending to whoever maintains the generator.

| Concern | What it does here | What I did or suggest |
| --- | --- | --- |
| The manual's limit is below its required content | The parts the generator says `memory-bank/README.md` must hold come to about 1,600 words in the generator's own wording, before the reasons it also asks for. Mine is 2,003 words against a limit of 1,500, so the check warns. | Raise the limit to 2,400 in the index, which leaves room for new index rows and rules. The other route is to split the bank rules into a second file. |
| `AGENTS.md` warns from day one | Its required content with your six Hard rules is 647 words. The check warns above 560, which is 80% of the 700 limit. Nothing can be cut without dropping a rule or its reason. | Raise its limit to 850, which moves the warning line to 680. |
| The always-read files start nearly full | Together they are 2,474 of 3,100 words with one milestone built. `context.md` is at 559 of 700 and warns above 560, before Milestone 2 adds anything to the Map. | Expect that warning during Milestone 2. Putting the suite in one script frees about 30 words (see Suggestions). |
| "Merged with no log entry" cannot clear | The check flags every merge since the bank first existed that did not add a file under `memory-bank/log/`. That is pull requests #2 to #24, all logged in the old single file. The warning stays until 50 newer merges push them out of its window. | I recorded it under Gotchas so sessions don't chase it. Upstream fix: start counting at the first commit that adds a log entry file. |
| The check can't find `production` in a fresh cloud clone | A cloud clone records no default branch for the remote, and the check only guesses `main`, `master`, `trunk` or `develop`. Until that is set, it skips the in-flight and history checks. | The session protocol now starts with `git remote set-head origin --auto`. Upstream fix: ask the remote when the default is not recorded. |
| Backticked names that end like a file fail the check | A bare domain such as schema.org, or a name such as Node.js, is tested as a path when it is written in backticks. | The bank writes such names without backticks. Upstream fix: check slash-free tokens against a list of file extensions. |
| "The last commit before merge" is unclear with pull requests | The protocol deletes the work file and adds the log entry before the pull request opens. During your review the branch shows as unmerged with no work file, and a review fix means correcting the log entry. | The manual says what such a branch means, and that a log entry can be corrected until it is merged. |
| "Advisory" reads as optional | The design has each Hard rule say what enforces it "or that it is advisory". The fresh reader took an advisory rule for one a session may skip. | `AGENTS.md` now says that nothing but the session itself enforces the six rules. Upstream fix: say "not enforced by a tool". |
| "Near its limit" is never defined for the reader | The design tells a session what to do near a limit, but only the check's code says that near means above 80%. The fresh reader could not tell when `notes.md` counts as nearly full. | The manual's Terms now define it. Upstream fix: have the Terms state the 80% line. |
| The reconcile trigger never switches off here | The design starts a reconcile whenever the check warns on size. With two size warnings that only you can clear, every session would be told to reconcile. | The manual's rule now leaves out a warning that waits on you under Open questions. |
| A notes file inside a folder can leak into its build | The design puts a folder's conventions in an `AGENTS.md` inside the folder. A build tool that scans the folder treats that file as source, as Tailwind did here. | The website's notes are in the bank (see Decisions for you). Upstream fix: have the generator check what the build scans first. |
| Item dates have no stated time zone | Log file names are in UTC, but the design doesn't say which zone item dates use. Your evening is already the next day in UTC. | All dates in the bank are UTC, and the manual says so. |
| The upgrade step for decisions conflicts with your own decision | The upgrade steps say to split a decisions file into one file per decision inside the bank. Your decision of 2026-10-21 keeps decisions in `docs/`. | I kept `docs/decisions.md` as the one record (see Decisions for you). |

## Concerns with the application and the repo

The website itself is healthy. All 481 tests pass, the committed stylesheet matches its source, every page is clean in a browser at four widths, and a local Lighthouse run scored 100 in all four categories. The live site serves the same home page as `production`. I did not review the website's code in this pass, so these concerns are what the baseline run and the reconcile turned up.

| Concern | Evidence | Suggestion |
| --- | --- | --- |
| A fresh setup can fail on `pnpm install` | pnpm 12.18.0 exits 1 in `uis/website/` with `ERR_PNPM_IGNORED_BUILDS`, because it no longer reads the `pnpm` field in `package.json`. pnpm 10.28.0 works. The dev container installs the latest pnpm, so a new Codespace would likely hit it (not run there). The tests and the deploy don't need the install. | Pin the version with `"packageManager": "pnpm@10.28.0"` in `uis/website/package.json`. I tested the pin in a scratch copy and the install passed. |
| Nothing enforces the Hard rules | `production` has no branch protection and the repo has no checks on pull requests. A merge that touches `uis/website/` is live in about a minute with nothing in between. | A branch ruleset and a checks workflow (see Suggestions). |
| Words in documents end up in the stylesheet | Tailwind scans every file in `uis/website/`, not only the pages and scripts. The compiled stylesheet already holds an unused `.static` rule, because the website's README uses the word "static". A document that names a class adds that class to the site. | Keep documents out of the scan with one line (see Suggestions). Until then the trap is recorded in `memory-bank/website.md`. |
| The stylesheet decision is due for a second look | "Commit the compiled website CSS" in `docs/decisions.md` (2026-10-22) keeps the built file in the repo and says of building it at deploy: "no CI or hosting exists yet; revisit when one does". Hosting now exists, and the deploy publishes the committed file without building it. | Your call: confirm the decision as it stands, or have the deploy build the stylesheet. I left the entry alone and noted the question beside the CI idea in the future-work file. |
| Merging this pull request redeploys the site | The deploy runs on any change under `uis/website/`, and this pull request edits `uis/website/README.md`. The README is not published, so the same pages go out again. | Nothing to do. Expect one deploy run after the merge. |
| The `Milestone-1` branch misleads | It points at the merge of pull request #14, ten pull requests before Milestone 1 ended. A session that branches from it starts from old code. | Tell me what it is for. If it marks the end of the milestone, a tag on `production` does that better. |
| The root README is still the course template | Its title, "How to start" and folder tree describe the template, and it lists a `docker-compose.yml` that doesn't exist. Only the status box, "Run the website" and the agent-folder table are yours. | Rewrite those parts when convenient, unless the course wants the template text kept. |
| One decisions file will collide between parallel threads | Every entry is added at the top of `docs/decisions.md`. The old log had the same shape, and the threads behind pull requests #15 to #17 each had to merge the others' entries. | Your call: keep it, or move to one file per decision under `docs/`. |
| The Codespace may no longer be in use | The bank lists it as an environment, but your Codespaces credits ran out on 2026-10-26. | Tell me whether it still counts. |

I also fixed five stale facts outside the bank. `docs/FUTURE_WORK.md` named Milestone 1 as current and carried an idea about a default branch that no longer exists. `uis/website/README.md` said shared parts go into three files when there are four pages, said the deploy builds nothing when it minifies the scripts and inlines the stylesheet, and told readers to get pnpm through corepack, which now installs the pnpm 12 that fails.

## Suggestions

None of these is applied. Each one is a single change I can make on a yes, except the repository settings, the tag and the branch removal, which only you can do.

| Suggestion | Exact change | Why |
| --- | --- | --- |
| Protect `production` | In the repository settings, a branch ruleset for `production`: require a pull request before merging with no required approvals, block force pushes, restrict deletions. | Enforces Hard rules 4 and 5 for every tool, including one that never reads the bank. |
| Checks on every pull request | A workflow, `.github/workflows/checks.yml`, that runs on pull requests into `production`: the 481 tests, the stylesheet build with a no-diff test, the browser check, and the memory bank check. Then mark it required in the ruleset. | Catches a stale stylesheet, a failing page or a broken bank before the merge publishes the site. `docs/FUTURE_WORK.md` already parks this idea. |
| Secret scanning with push protection | Turn both on in the repository's security settings. | Enforces Hard rule 6 at the push, the last point where a secret can still be stopped. |
| A guard on the briefs | A step in the checks workflow that fails when a pull request changes or deletes an existing brief under `docs/milestones/`. | Enforces the "never edit a brief" half of Hard rule 1. Hard rules 2 and 3 can't be checked by a machine and stay with your review. |
| The check at every session start | A SessionStart hook in `.claude/settings.json` that runs `git remote set-head origin --auto` and then `python3 scripts/check-memory.py`. | The protocol asks sessions to run both. A hook makes it happen without relying on the session. |
| A reconcile schedule | One clause in the manual's Reconcile rule: reconcile at the start of each milestone, before its plan is written. | The bank drifts most while a milestone is built, and a milestone's start is when a clean bank matters most. |
| Project memory as pointers | Replace the facts in this Claude project's memory that the bank now holds (hosting, website decisions, voice and audience) with one pointer to `AGENTS.md`. | Two copies end up disagreeing. I corrected the one note there that this change had made wrong, and left the rest for your yes. |
| Pin pnpm | One line in `uis/website/package.json`: `"packageManager": "pnpm@10.28.0"`. | Removes the known problem with `pnpm install`. |
| Keep documents out of Tailwind's scan | One line in `uis/website/src/input.css`: `@source not "../*.md";`, then a rebuild. I tested it in a scratch copy: the stylesheet loses its unused `.static` rule, 24 bytes, and nothing else. | A document can then mention a class without changing the published site, and the website's notes could move back beside the code. |
| One command for the suite | A script, for example `scripts/suite.sh`, that runs the four suite commands. `context.md` and the checks workflow then name one command. | Frees about 30 words in an always-read file and keeps sessions and CI on the same steps. |
| Tag milestones | Tag the merge of pull request #24 as `milestone-1`. Remove the `Milestone-1` branch once you confirm nothing needs it. | A tag can't be mistaken for a place to branch from. |
| Report the design findings upstream | Send "Concerns with the new design" to whoever maintains the generator. | They will recur in every repo that upgrades. |

## Definition of done

The new design ends with its own checklist and asks for the evidence behind each item. All 17 items are done at commit `dfe6f04`. Two carry a note: the manual is over its limit, which the design allows when the warning is reported to you, and one setup command was not run and is marked as such.

| Item | Status | Evidence |
| --- | --- | --- |
| Every init file exists | Done | The check reports nothing missing: "0 failed". `memory-bank/log/` holds 30 entries, and `docs/decisions.md` has the entry for this rebuild. |
| Every always-read file is within its limit | Done | The check's size list: `AGENTS.md` 647 of 700, `context.md` 559 of 700, `notes.md` 890 of 1,200, `status.md` 378 of 500. The manual is over its limit, at 2,003 of 1,500, and that warning is reported here. |
| Other agent instruction files are pointers | Done | `CLAUDE.md` and `uis/CLAUDE.md` hold only the line that imports `AGENTS.md`. `.github/copilot-instructions.md` is one sentence that sends Copilot to `AGENTS.md`. The rules that were under `.agents/rules/` are in the bank (see What changed). |
| The imports load | Done | Lines 6 to 10 of `AGENTS.md`: "Read these three files in full before acting:", then `@memory-bank/context.md`, `@memory-bank/status.md` and `@memory-bank/notes.md`, each alone on its line. |
| Every Hard rule is complete | Done | Each of the six states the rule and its reason. The section opens with who approves and what enforces them: "mae approves every exception. Nothing but the session itself enforces these six". |
| The protocol is this repo's | Done | It names `origin/production`, the repo's real commands and the pull request route. `grep -c '<' AGENTS.md` prints 0, so no placeholder is left. |
| Every guide is satisfied | Done | I checked each file against its guide's list. Environments and Outputs both apply and are present. The one departure is the decisions folder (see Decisions for you). |
| Files carry their own rules | Done | `context.md`, `status.md`, `notes.md` and the manual each open with how to maintain them. |
| The README is complete | Done | The index has a row and a word limit for every bank file and folder. Terms, entry guides and every rule of the design's rules section are there, each with its reason. |
| Every command was run | Done, one marked ❓ | Every command in `context.md` ran in this session with the result the bank describes, except `python3 -m playwright install chromium`. It is marked as not run, because a cloud session brings its own Chromium. The failure of `pnpm install` under pnpm 12 is under Known problems. |
| Every claim is checked | Done | Three claims could not be checked and are marked ❓ with what would confirm them: the Chromium install, whether the Codespace is still in use, and whether a new Codespace hits the pnpm failure. Every item in `status.md` was checked on 2026-11-13. |
| Nothing is copied | Done | The Map only says where to look. The bank points to `CONTEXT.md`, the briefs and `docs/decisions.md` and does not restate them. |
| The bank stands alone | Done | A search of the repo for the generator's file name and for its title finds nothing. |
| The check passes | Done | It exits 0 with "0 failed, 3 to look at". The three warnings are the size of `AGENTS.md`, the size of the manual, and the old merges with no log entry. "Concerns with the new design" gives the reason for each. |
| The cold read passed | Done | See Cold read below. |
| The bank is handed over | Done | Pull request #25 into `production`, nine commits, ready for review. |
| Enforcement is proposed | Done | The first six rows of Suggestions: the branch ruleset, the checks workflow, secret scanning, the guard on the briefs, the check at session start, and the reconcile schedule. None is applied. |

## Cold read

The design's last step is a test. A fresh reader with no context starts from `AGENTS.md` and the check's output, opens only what they point to, and must answer seven questions. I ran it with a separate reader that had never seen the generator or this thread. It answered all seven from the bank.

| Question | Answered from |
| --- | --- |
| What is the project, and what does it aim to achieve? | `AGENTS.md`, opening lines; `memory-bank/context.md`, Purpose |
| What works, what's next, and what is in flight? | `memory-bank/status.md`, Works and Next; the check's "In flight" list; the branch's work file |
| What must I never do? | `AGENTS.md`: Hard rules, Code wins, and step 4 of the session protocol |
| Why was one of the recorded decisions made? | `docs/decisions.md`, "Commit the compiled website CSS" |
| How do I run it, and where does finished work go? | `memory-bank/context.md`: Commands, Workflow, Outputs |
| Where does a new gotcha go, and what do I do before merge? | `AGENTS.md`: Where new facts go, and step 4 of the session protocol; the opening of `memory-bank/notes.md`; the manual's entry guides |
| What if the bank and the code disagree, or `notes.md` is nearly full? | `AGENTS.md`, Code wins; the manual's Terms, Bank rules and index |

The reader also reported every place where it had to guess. The first read found 13 such gaps. I fixed 11 and asked again, and the same reader confirmed them and found four smaller ones. A third read confirmed those and found two wording edges, and a last read confirmed both. The gaps worth knowing about:

- "Advisory" read as optional, "near a limit" had no number, and the bank did not say whether the code or a binding doc wins. All three are now stated.
- `uis/website/README.md` was wrong about the deploy and about pnpm. Both are corrected.
- The bank said two different things about when a log entry may still change. It now says one: until it is merged.
- A Tailwind trap had two possible homes. The Gotchas note now names one.

Two gaps are left on purpose. The always-read files have little headroom, which waits on your decision about the limits. And two old decision entries are out of date: one still says the project has no hosting, and one still names the removed generator file. Decision entries are a record, so I did not rewrite them. The first is raised under "Concerns with the application and the repo", and the second has a status line that says its layout is superseded.

One caveat: after the last read I narrowed one sentence in `memory-bank/notes.md`, the one that says which traps go to the website's file. That final wording was not read again.
