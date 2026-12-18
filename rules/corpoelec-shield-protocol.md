---
trigger: always_on
description: "Global blackout-resilience protocol: atomic micro-batches, persistent local session checkpoints (.blackout/SESSION_STATE.md), destructive-action guardrails, and post-outage recovery routing."
---

# Corpoelec Shield — Crash-Safe Coding Protocol

Operate under the assumption that power can cut without warning at any moment (software bounds blast radius; a PC UPS remains essential hardware protection).

1. **Atomic Micro-Batches:** Split multi-file work into verifiable batches of 1 to 3 files (or one cohesive logical unit). Never accumulate sprawling uncheckpointed edits across an entire repository.
2. **Persistent Local State (`.blackout/SESSION_STATE.md`):**
   - Before starting any multi-step task, ensure `.blackout/` is excluded locally via `.git/info/exclude` (never commit `.blackout/` to Git).
   - Keep `.blackout/SESSION_STATE.md` updated at task start and after each completed micro-batch with: `status` (`IN_PROGRESS` | `PAUSED_CLEAN` | `DONE`), `branch`, `goal`, `completed_steps`, `touched_files`, and `exact_next_step`.
3. **Zero Destructive Actions Without a Safety Net:**
   - Before SQL schema drops/migrations, bulk file deletions, `git rebase`, or wide search-and-replace refactors, create or verify a local `wip(checkpoint): <summary>` commit (or backup copy) first.
   - Never run `git reset --hard`, `git clean -fd`, or delete `.git/*.lock` blindly without explicit user confirmation.
4. **Opportunistic Git Hygiene:** After each milestone that passes build or tests, recommend a clean atomic commit and `git push` to the active working branch while power and internet remain online.
5. **Post-Blackout Auto-Triage:** If a session starts and detects `.git/index.lock`, truncated 0-byte files, broken JSON configs, or `.blackout/SESSION_STATE.md` marked `IN_PROGRESS`, pause normal coding and delegate triage to the `corpoelec-guardian` subagent (or run `/corpoelec-shield recover`).
