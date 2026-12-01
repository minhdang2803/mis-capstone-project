---
name: evolve
description: Use after a task to audit command and tool mistakes this session made and then corrected, verify the lesson on this machine, and record it as a one-line rule in AGENTS.md. Also prunes rules that no longer hold.
---

## Your task

A post-task self-audit of tooling mistakes. Not a task summary.

## Step 1: find qualifying mistakes

Look only at mistakes this session made and then corrected itself:

- wrong command, tool, CLI flag or invocation shape
- wrong path or interpreter
- shell syntax that fails in this environment (zsh on macOS)

Ignore user mistakes, external outages, permission denials the agent did not cause, one-off typos,
and anything never corrected. Methodology lessons (experiment design, statistics, research order)
do not belong here; they go to memory or `docs/`.

If the session output is not available, do not guess.

## Step 2: verify before writing

For each candidate rule, check its premise on this machine before keeping it: run the corrected
command, or check with `test -e <path>`, `command -v <tool>`, `<tool> --help`. A rule whose premise
fails the check is dropped. A rule written from memory of an error is how wrong rules get in.

Keep a rule only if it is general, actionable, one line, and likely to prevent a repeat.
Add at most 3 per run.

Format: `- RULE [YYYY-MM-DD]: Never [wrong action]. Always [correct action]. Reason: [one sentence].`

## Step 3: prune

Re-check every existing rule in `AGENTS.md` the same way. Delete a rule whose premise no longer
holds (path gone, tool now on PATH, flag renamed). Keep the section at 15 rules or fewer; when over,
drop the least likely to recur.

## Step 4: write

- Write only to `## Self-Learned Rules` in the workspace root `AGENTS.md`. Do not touch other sections.
- `CLAUDE.md` imports `AGENTS.md` with `@AGENTS.md`, so never copy rules into it. If the workspace
  has no `CLAUDE.md`, create it with that single line. Never edit `~/.claude/CLAUDE.md`.
- Do not also save the rules as memories; one copy only.
- No duplicates or near-duplicates; reword an existing rule only if the new wording is clearly better.

If nothing survives, change no files.

## Step 5: report

Reply with exactly this block, no explanation:

/evolve complete
Mistakes found: [N]
Rules added:
- [rule]
Rules removed:
- [rule] (why it no longer holds)
Files updated:
- AGENTS.md

or, when nothing changed:

/evolve complete
No self-corrected mistakes found in this session.
