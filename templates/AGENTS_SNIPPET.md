<!-- BEGIN corpoelec-shield -->
## Corpoelec Shield — Crash-Safe Power-Outage Protocol

Operate under the assumption that electricity can fail without warning:

1. **Atomic Micro-Batches:** Limit each edit pass to 1–3 files (or one cohesive logical unit) and verify before expanding scope.
2. **Persistent Local State:** Keep `.blackout/SESSION_STATE.md` updated at task start and after every micro-batch (`status`, `branch`, `goal`, `touched_files`, `exact_next_step`). Always exclude `.blackout/` via `.git/info/exclude` (never commit it).
3. **No Destructive Commands Without a Checkpoint:** Before DB drops, bulk deletions, `git rebase`, or wide refactors, create a local `wip(checkpoint): <summary>` commit first. Never run `git reset --hard`, `git clean -fd`, or delete `.git/*.lock` blindly without user confirmation.
4. **Opportunistic Commits & Pushes:** After each verified milestone, propose a clean commit and `git push` to the active working branch while power and internet remain online.
5. **Post-Blackout Recovery:** On session start, if `.git/index.lock`, 0-byte modified files, malformed JSON, or an `IN_PROGRESS` `.blackout/SESSION_STATE.md` is present, pause feature work and run the `corpoelec-shield` skill (`scripts/blackout_doctor.py .` in read-only mode) inside an isolated worker/subagent before resuming edits.
<!-- END corpoelec-shield -->
