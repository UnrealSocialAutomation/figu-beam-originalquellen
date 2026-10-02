---
name: commit-summary
description: 'Use when summarizing Git changes, reviewing staged or pending changes, drafting a commit message, or writing a concise commit summary. Inspect the relevant Git status and diff before describing changes.'
---

# Commit Summary

Produce an accurate, concise summary of a requested Git change set and, when useful, a commit message.

## Procedure

1. Establish the requested scope before summarizing:
   - Check `git status --short` to distinguish staged, unstaged, and untracked files.
   - For staged changes, inspect `git diff --cached`.
   - For unstaged tracked changes, inspect `git diff`.
   - For untracked files, inspect their contents when they are part of the requested scope.
   - If the user names files, a commit, or a subset, limit the summary to that scope and say what relevant work remains outside it.
2. Read enough of the changed implementation and nearby tests or documentation to describe intent and material behavior accurately. Do not infer behavior from filenames alone.
3. Report concrete review findings first when the user asks for a review. Otherwise, give a short change summary and note meaningful verification results or gaps.
4. Draft a concise commit subject in the repository's established style. If there is no clear convention, use an imperative verb, describe the main outcome, and aim for 72 characters or fewer. Add a body only when it clarifies important context or trade-offs.
5. Keep the response proportional to the change. Do not claim tests passed unless they were run, and distinguish suggestions from actions already performed.

## Git Safety

- Drafting a summary or commit message does not authorize staging or committing.
- Stage, amend, or commit only when the user explicitly asks for that action.
- When asked to stage or commit a subset, name files explicitly; never use broad staging such as `git add -A` or `git add .`.
- Before committing, inspect the staged file list and staged diff to confirm they match the requested scope. Preserve all unrelated staged, unstaged, and untracked work.
- After committing, verify the commit contents and report the commit hash plus any remaining relevant worktree changes.
