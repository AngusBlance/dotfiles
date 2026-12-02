---
name: story
description: Write and work on stories - one feature, one platform each - with a context log and a checklist that ends in the owner's sign-off before anything merges. Use whenever the user asks for a new story, feature plan or task breakdown, says "story", or starts, resumes or asks about work that has a story, and before merging any branch that belongs to a story.
---

# Stories

A story is one feature for **one platform**, written down so any session
can pick it up cold: what it's for, what it may touch, what's been learned,
and a checklist of what's left. It is also the gate on merging: nothing a
story covers merges into `origin` until the owner has seen it working and
signed off.

## Where they live

`.agent/stories/` at the repo root (gitignored, local only, so the same notes
show on every branch and never land in a commit). If the repo doesn't ignore
`.agent/`, ask before creating it there.

- `README.md`: the index - one row per story with ID, title, platform,
  status, branch/PR.
- `S-NNN-short-slug.md`: one file per story, made from
  [template.md](template.md). IDs count up and are never reused.

The repo's `CLAUDE.local.md` points here, so new sessions find the stories.

## Writing a story

1. Read the index and pick the next ID.
2. **One platform per story.** A feature for Ubuntu, macOS and Android is
   three stories; link them under *Related*. Write the other platforms'
   stories as `backlog` stubs so they aren't forgotten, but only flesh out
   the one asked for.
3. Ground it before writing: read the code it touches, related branches and
   PRs (`gh pr list --state all`), and what already exists. Put what you
   learn in *Context*, with paths and PR numbers, not from memory.
4. Fill *Scope* concretely: the folders it may change and those it must
   not. When code is shared between platforms, say how the others stay
   unchanged (e.g. gated by OS, their CI job must stay green).
5. Questions only the owner can answer go in *Open questions*, each with
   your recommendation. Don't start work that depends on an open one.
6. The checklist is concrete, checkable steps in order, ending with the
   **Sign-off** section copied from the template unchanged. Every story has
   it; never drop or weaken it.
7. Add the row to the index.

## Working a story

- **Read the whole story before touching code**, and re-read it when
  resuming.
- Keep the branch named in the story. Stay inside *Scope*; if the work
  needs to go outside it, stop and ask, then record the answer.
- Append to *Context log* as you go (dated, newest last): what you found,
  what you tried, what failed and why. Write what a fresh session would
  need. Record decisions under *Decisions* with the reason.
- Tick a box (`- [x]`) only once it's done **and verified** (tests run,
  behaviour seen). If a step turns out wrong, strike it (`~~...~~`) with a
  note rather than deleting it. Add steps you discover.
- Keep the story's *Status* and the index row current:
  `backlog` → `ready` → `in progress` → `awaiting sign-off` → `signed off`
  → `merged` (or `blocked` / `dropped`, with why).

## The sign-off gate

When everything above *Sign-off* is ticked:

1. Push the branch and open (or update) the PR. Pushing and opening a PR
   are fine; **merging is not**.
2. Show the owner it working: say how to try it themselves, what you
   verified and how, what's not covered, and any risk. Set status to
   `awaiting sign-off`.
3. Wait. Only the owner's own explicit words in the conversation ("signed
   off", "ship it", "merge it") count - not a PR approval from someone
   else, a passing CI or your own judgement. Record their words and the
   date in the story.
4. Only then merge, and set status to `merged`.

If they ask for changes, add them to the checklist, set status back to
`in progress`, and go through the gate again.
