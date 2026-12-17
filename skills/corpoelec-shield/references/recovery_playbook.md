# Post-Blackout Recovery Playbook (Non-Destructive First)

Use these recipes only **after** running `scripts/blackout_doctor.py .` and getting explicit user confirmation for any write or delete step.

---

## 1. Stale Git Lock Files (`.git/index.lock`, `.git/HEAD.lock`)

- **Cause:** Power failed while Git was updating the index or a branch ref.
- **Safe Check:** Confirm zero `git` processes are running (`tasklist /FI "IMAGENAME eq git.exe"` on Windows, `pgrep -x git` on Linux/macOS).
- **Fix:**
  ```bash
  python3 ./scripts/blackout_doctor.py . --clean-stale-locks
  git status
  ```

---

## 2. Corrupted 0-Byte Objects Inside `.git/objects/`

- **Cause:** OS disk cache had not flushed new Git objects before power loss.
- **Golden Rule:** **NEVER** delete the working tree before backing up uncommitted files.
- **Safe Recovery Steps:**
  1. Copy modified/untracked source files to a safe temp backup folder outside the repo.
  2. Delete ONLY the 0-byte corrupted loose objects reported by `blackout_doctor.py` (never delete healthy packs).
  3. Re-fetch intact objects from your remote:
     ```bash
     git fetch origin
     git fsck --no-dangling
     ```
  4. If `.git/HEAD` or the current branch ref file under `.git/refs/heads/` is 0 bytes, inspect `git reflog` or reset the ref pointer to `origin/<branch>` only after confirming your uncommitted changes are backed up.

---

## 3. Truncated 0-Byte Source or Config Files (`package.json`, `tsconfig.json`, etc.)

- **Cause:** Editor or agent was writing the file when power dropped.
- **Safe Recovery Steps:**
  1. Inspect whether the file is tracked in Git:
     ```bash
     git log -n 1 --stat -- <file>
     ```
  2. Restore the last known good version of **that single file only** (never the whole repo):
     ```bash
     git checkout HEAD -- <file>
     ```
  3. Re-apply only the small micro-batch edit recorded in `.blackout/SESSION_STATE.md`.

---

## 4. Interrupted `npm install` / `pnpm install` / `yarn`

- **Cause:** Power cut mid-installation, leaving half-written folders in `node_modules` or a malformed `package-lock.json`.
- **Safe Recovery Steps:**
  1. Restore `package-lock.json` if corrupted (`git checkout HEAD -- package-lock.json`).
  2. Clean and reinstall deterministically:
     ```bash
     npm ci
     ```
     *(If `npm ci` fails due to locked/corrupt folders inside `node_modules`, remove `node_modules` and re-run `npm ci`.)*

---

## 5. Interrupted Merge or Rebase (`.git/MERGE_HEAD` / `.git/rebase-merge`)

- Inspect `git status` first.
- If the merge/rebase was half-finished and unclear, abort cleanly rather than forcing commits:
  ```bash
  git merge --abort   # or: git rebase --abort
  ```
