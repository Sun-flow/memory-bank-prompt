<!-- SKELETON for `memory-bank/context.md`. Budget: 700 words. Read every session.
     What a newcomer needs before opening any code. Nothing here should describe code an agent could read.
     Replace every <placeholder>. Delete every comment, including this one, when you fill it in. -->
# Context

## Purpose

<What the project is, and who it is for.>
Goal: <what it is trying to achieve.>
Not: <what it deliberately is not, or does not do.>

## Map

<!-- Ten entries at most, one sentence per main part. A pointer list, not a tour. -->
- `<dir>/`: <what it is>; <built with>; <what it reads from or is called by>
- `<dir>/`: <what it is>; <built with>; <what it reads from or is called by>

## Commands

<!-- Exact, and run by you before you write them down. -->
| To | Run |
|---|---|
| Set up a fresh clone | `<command>` |
| Run it | `<command>` |
| Run one test | `<command> <path/to/test>` |
| Run every test | `<command>` |
| Smoke check | `<command>`, which should <what success looks like> |

## Flow

- Default branch: `<branch>`
- Pull requests: <where they go, who reviews them, how they merge>
- Finished means: <how finished work is judged>

<!-- Include only if sessions run in more than one place, the person's own machine included. -->
## Environments

| Where | Has | Lacks | An agent can't | The person does instead |
|---|---|---|---|---|
| <place> | <tools, access> | <tools, access> | <action> | <action> |

<!-- Include only if the project publishes anything outside the repo. -->
## Outputs

| Output | Lives at | Built by | Updates itself |
|---|---|---|---|
| <site, package, report> | <URL or `host:path`> | `<command or workflow>` | <yes | no, run the command> |
