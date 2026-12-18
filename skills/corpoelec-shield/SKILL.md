---
name: corpoelec-shield
description: >-
  Power-outage resilience workflow and deterministic crash-recovery toolkit for software projects
  developed under unstable electricity grids. Provides atomic local checkpoints (.blackout/SESSION_STATE.md),
  post-blackout Git and file integrity triage (scripts/blackout_doctor.py), and clean pre-rationing
  handoffs. Use when creating a safety checkpoint before risky edits, recovering a workspace after
  a power cut, or pausing cleanly before scheduled rationing. Don't use for domain-specific security
  audits or AI Studio template cleanup.
license: MIT
---

# Corpoelec Shield — Blackout-Resilient Workflow Skill

This skill protects active coding sessions against sudden power loss, voltage brownouts, and scheduled electricity rationing across Windows, Linux, and macOS. It enforces micro-batch discipline to bound data loss when power fails (never a substitute for a hardware UPS on the PC) and provides deterministic post-outage triage.

## Hard Safety Rules

1. **Read-Only Triage First:** In `recover` mode, always run `scripts/blackout_doctor.py` in read-only mode before modifying or deleting anything.
2. **Never Track `.blackout/`:** Store session checkpoints strictly under `.blackout/SESSION_STATE.md` and exclude `.blackout/` via `.git/info/exclude` so the project's `.gitignore` and commit history stay clean.
3. **Never Delete `.git/*.lock` Blindly:** Confirm zero active `git` processes before removing any stale lock file.
4. **Never Run Destructive Git Commands Silently:** Never run `git reset --hard`, `git clean -fd`, or `git checkout -- .` without explicit user approval.

---

## Mode 1: `recover` (Post-Blackout Triage & Safe Resume)

Trigger when power returns after an unexpected shutdown, or when the repository shows lock errors, broken JSON, or an `IN_PROGRESS` checkpoint.

1. Run the bundled deterministic doctor script (0 external dependencies; run with `--help` if needed):
   ```bash
   python3 ./scripts/blackout_doctor.py .
   ```
   *(On Windows PowerShell where `python` is the executable, use `python` instead of `python3`.)*
2. Inspect the structured report covering:
   - Stale Git lock files and interrupted merges/rebases.
   - 0-byte corrupted objects in `.git/objects/` and `git fsck --no-dangling`.
   - 0-byte modified working files and malformed `package.json` / `tsconfig.json` / lockfiles.
   - Last saved state in `.blackout/SESSION_STATE.md`.
3. If `CRITICAL` or `HIGH` issues exist, consult [references/recovery_playbook.md](./references/recovery_playbook.md) and present the exact recovery action for user approval:
   - For stale Git locks with no active `git` process, offer:
     ```bash
     python3 ./scripts/blackout_doctor.py . --clean-stale-locks
     ```
   - For corrupted `.git/objects/` or truncated tracked files, follow the non-destructive restore recipes in `references/recovery_playbook.md`.
4. Once healthy, summarize in <= 10 lines what survived, what was interrupted, and the exact `exact_next_step` to resume.

---

## Mode 2: `checkpoint` (Atomic Save Point Before Risky Edits or Voltage Dips)

Trigger before large refactors, schema migrations, bulk edits, or whenever the power grid flickers.

1. Ensure `.blackout/` is excluded via `.git/info/exclude` and initialize/update `.blackout/SESSION_STATE.md` atomically (using the format in [references/state_template.md](./references/state_template.md)):
   ```bash
   python3 ./scripts/blackout_doctor.py . --init-state
   ```
2. Update `.blackout/SESSION_STATE.md` with current `status: IN_PROGRESS`, active `branch`, `goal`, `completed_steps`, `touched_files`, and `exact_next_step`.
3. Check `git status --short`. If there are valid changes on a working branch (and no secrets like `.env`), offer a fast local safety commit:
   ```bash
   git add -A
   git commit -m "wip(checkpoint): <short-summary>"
   ```
4. If the user asks (or on a feature branch), run `git push` to mirror the checkpoint remotely while power and internet are up.

---

## Mode 3: `handoff` (Clean Pause Before Scheduled Rationing or Mobile/Tablet Switch)

Trigger before scheduled power cuts or when switching from desktop to tablet/phone review.

1. Verify tests/build status on the current micro-batch and commit cleanly (never leave half-edited files uncheckpointed).
2. Update `.blackout/SESSION_STATE.md` with:
   - `status: PAUSED_CLEAN`
   - Exact resume command / file + line number for the next PC session.
   - Offline/tablet-friendly tasks (docs review, design notes, courses) while PC power is off.
3. Push the active working branch to `origin` (with user confirmation) so progress is safely off-machine before shutting down.
