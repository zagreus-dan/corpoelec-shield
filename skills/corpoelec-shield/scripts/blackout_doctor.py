#!/usr/bin/env python3
"""
Corpoelec Shield — Deterministic Blackout Doctor (Python 3 Stdlib Only).

Audits a Git repository and workspace after an unexpected power outage (or before
creating a checkpoint) without requiring any external packages.

Checks performed (READ-ONLY by default):
  1. Stale Git lock files (.git/index.lock, HEAD.lock, refs/**/*.lock) + live git process check.
  2. Interrupted Git operations (MERGE_HEAD, REBASE_HEAD, rebase-merge, CHERRY_PICK_HEAD).
  3. 0-byte corrupted objects inside .git/objects/ + `git fsck --no-dangling --no-progress`.
  4. 0-byte modified files in the working tree (`git status --porcelain`).
  5. Malformed or 0-byte critical JSON configs (package.json, package-lock.json, tsconfig.json, etc.)
     and incomplete node_modules markers.
  6. Checkpoint state in .blackout/SESSION_STATE.md and local exclusion in .git/info/exclude.

Optional write flags (explicit opt-in only):
  --init-state         Ensure .blackout/ is excluded in .git/info/exclude and atomically create
                       .blackout/SESSION_STATE.md if missing.
  --clean-stale-locks  Safely delete stale .git/*.lock files ONLY when zero active git processes exist.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

CRITICAL_JSON_FILES = (
    "package.json",
    "package-lock.json",
    "tsconfig.json",
    "jsconfig.json",
    "composer.json",
    "plugin.json",
    ".antigravity-plugin/plugin.json",
    ".claude-plugin/plugin.json",
)

INTERRUPTED_GIT_MARKERS = (
    ("MERGE_HEAD", "Interrupted git merge detected (.git/MERGE_HEAD)"),
    ("REBASE_HEAD", "Interrupted git rebase detected (.git/REBASE_HEAD)"),
    ("rebase-merge", "Interrupted interactive rebase directory detected (.git/rebase-merge)"),
    ("rebase-apply", "Interrupted rebase/am directory detected (.git/rebase-apply)"),
    ("CHERRY_PICK_HEAD", "Interrupted cherry-pick detected (.git/CHERRY_PICK_HEAD)"),
    ("BISECT_LOG", "Unfinished git bisect detected (.git/BISECT_LOG)"),
)


def run_cmd(args: list[str], cwd: Path | None = None, timeout: int = 20) -> tuple[int, str, str]:
    try:
        res = subprocess.run(
            args,
            cwd=str(cwd) if cwd else None,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return res.returncode, res.stdout.strip(), res.stderr.strip()
    except Exception as exc:
        return 1, "", str(exc)


def resolve_git_dir(repo: Path) -> Path | None:
    rc, out, _ = run_cmd(["git", "rev-parse", "--git-dir"], cwd=repo, timeout=10)
    if rc != 0 or not out:
        candidate = repo / ".git"
        if candidate.is_dir():
            return candidate.resolve()
        return None
    p = Path(out)
    if not p.is_absolute():
        p = (repo / p).resolve()
    return p if p.exists() else None


def is_git_process_running() -> bool:
    """Best-effort check for active git processes before touching lock files."""
    system = platform.system().lower()
    if system == "windows":
        rc, out, _ = run_cmd(["tasklist", "/FI", "IMAGENAME eq git.exe", "/NH"], timeout=10)
        return rc == 0 and "git.exe" in out.lower()
    # POSIX (Linux / macOS)
    rc, out, _ = run_cmd(["pgrep", "-x", "git"], timeout=5)
    if rc == 0 and out.strip():
        return True
    return False


def atomic_write_text(target: Path, content: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(target.parent), prefix=".tmp_", suffix=".md")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, target)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def ensure_blackout_excluded(git_dir: Path | None) -> bool:
    if not git_dir:
        return False
    exclude_file = git_dir / "info" / "exclude"
    exclude_file.parent.mkdir(parents=True, exist_ok=True)
    existing = exclude_file.read_text(encoding="utf-8", errors="ignore") if exclude_file.exists() else ""
    lines = [l.strip() for l in existing.splitlines()]
    if ".blackout/" in lines or ".blackout" in lines:
        return True
    sep = "" if (not existing or existing.endswith("\n")) else "\n"
    new_content = f"{existing}{sep}# Corpoelec Shield local checkpoints (never commit)\n.blackout/\n"
    atomic_write_text(exclude_file, new_content)
    return True


def is_blackout_excluded(repo: Path, git_dir: Path | None) -> bool:
    candidates = []
    if git_dir:
        candidates.append(git_dir / "info" / "exclude")
    candidates.append(repo / ".gitignore")
    for path in candidates:
        if path.exists():
            lines = [l.strip() for l in path.read_text(encoding="utf-8", errors="ignore").splitlines()]
            if any(entry in (".blackout", ".blackout/", "/.blackout", "/.blackout/") for entry in lines):
                return True
    return False


def find_git_locks(git_dir: Path) -> list[Path]:
    locks: list[Path] = []
    for name in ("index.lock", "HEAD.lock", "ORIG_HEAD.lock", "shallow.lock", "config.lock", "packed-refs.lock"):
        cand = git_dir / name
        if cand.exists():
            locks.append(cand)
    refs_dir = git_dir / "refs"
    if refs_dir.is_dir():
        for p in refs_dir.rglob("*.lock"):
            if p.is_file():
                locks.append(p)
    return sorted(set(locks))


def find_zero_byte_git_objects(git_dir: Path) -> list[Path]:
    objects_dir = git_dir / "objects"
    broken: list[Path] = []
    if not objects_dir.is_dir():
        return broken
    for root, dirs, files in os.walk(objects_dir):
        # Skip info/ directory
        dirs[:] = [d for d in dirs if d != "info"]
        for fname in files:
            fpath = Path(root) / fname
            try:
                if fpath.stat().st_size == 0:
                    broken.append(fpath)
            except OSError:
                continue
    return sorted(broken)


def strip_jsonc_comments(raw: str) -> str:
    """Minimal JSONC sanitizer for tsconfig.json / jsconfig.json validation."""
    no_block = re.sub(r"/\*.*?\*/", "", raw, flags=re.S)
    no_line = re.sub(r"(?m)^\s*//.*$", "", no_block)
    no_trailing = re.sub(r",(\s*[}\]])", r"\1", no_line)
    return no_trailing


def parse_session_state(state_path: Path) -> dict[str, Any]:
    info: dict[str, Any] = {"exists": False, "path": str(state_path), "status": None, "updated_at_utc": None, "branch": None, "goal": None, "next_step": None}
    if not state_path.exists():
        return info
    info["exists"] = True
    text = state_path.read_text(encoding="utf-8", errors="ignore")
    for field, key in (("status", "status"), ("updated_at_utc", "updated_at_utc"), ("branch", "branch")):
        m = re.search(rf"\*\*{field}:\*\*\s*`?([^`\n<]+)`?", text, re.I)
        if m:
            info[key] = m.group(1).strip()
    m_goal = re.search(r"##\s+Goal\s*\n+([^\n#]+)", text, re.I)
    if m_goal:
        info["goal"] = m_goal.group(1).strip()
    m_next = re.search(r"##\s+Exact Next Step[^\n]*\n+([^\n#]+)", text, re.I)
    if m_next:
        info["next_step"] = m_next.group(1).strip()
    return info


def init_session_state(repo: Path, git_dir: Path | None) -> Path:
    ensure_blackout_excluded(git_dir)
    state_path = repo / ".blackout" / "SESSION_STATE.md"
    if state_path.exists():
        return state_path
    branch = "(no-git)"
    last_commit = "(none)"
    if git_dir:
        rc_b, out_b, _ = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=repo)
        if rc_b == 0 and out_b:
            branch = out_b
        rc_c, out_c, _ = run_cmd(["git", "log", "-1", "--oneline"], cwd=repo)
        if rc_c == 0 and out_c:
            last_commit = out_c
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    content = (
        "# Corpoelec Shield — Session State Checkpoint\n\n"
        f"- **status:** `IN_PROGRESS`\n"
        f"- **updated_at_utc:** `{now_utc}`\n"
        f"- **branch:** `{branch}`\n"
        f"- **last_safe_commit:** `{last_commit}`\n\n"
        "## Goal\n"
        "Describe the active micro-batch objective here.\n\n"
        "## Completed Micro-Batches\n"
        "- [ ] Initialized crash-safe checkpoint\n\n"
        "## Touched Files\n"
        "- (none yet)\n\n"
        "## Exact Next Step (Resume Here After Power Returns)\n"
        "1. Record the exact next file, line, or command before editing.\n"
    )
    atomic_write_text(state_path, content)
    return state_path


def audit_workspace(repo: Path) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    git_dir = resolve_git_dir(repo)
    git_running = is_git_process_running()
    current_branch = "(no-git)"
    modified_files: list[str] = []

    if git_dir:
        rc_b, out_b, _ = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=repo)
        if rc_b == 0 and out_b:
            current_branch = out_b

        # 1. Stale Git lock files
        locks = find_git_locks(git_dir)
        for lock in locks:
            rel_lock = lock.relative_to(repo).as_posix() if repo in lock.parents else str(lock)
            if git_running:
                findings.append({
                    "severity": "HIGH",
                    "code": "GIT_LOCK_ACTIVE_PROCESS",
                    "path": rel_lock,
                    "message": "Git lock exists AND an active git process is running; do NOT delete it yet.",
                })
            else:
                findings.append({
                    "severity": "CRITICAL",
                    "code": "GIT_STALE_LOCK",
                    "path": rel_lock,
                    "message": "Stale Git lock file detected with no active git process (likely power cut mid-command). Safe to clean with --clean-stale-locks.",
                })

        # 2. Interrupted Git operations
        for marker, msg in INTERRUPTED_GIT_MARKERS:
            cand = git_dir / marker
            if cand.exists():
                findings.append({
                    "severity": "HIGH",
                    "code": f"GIT_INTERRUPTED_{marker.upper().replace('-', '_')}",
                    "path": f".git/{marker}",
                    "message": msg,
                })

        # 3. 0-byte objects inside .git/objects/
        zero_objs = find_zero_byte_git_objects(git_dir)
        for zobj in zero_objs[:10]:
            rel_obj = zobj.relative_to(repo).as_posix() if repo in zobj.parents else str(zobj)
            findings.append({
                "severity": "CRITICAL",
                "code": "GIT_ZERO_BYTE_OBJECT",
                "path": rel_obj,
                "message": "Corrupted 0-byte object inside .git/objects/ (power loss before disk flush). Back up working tree before repairing.",
            })

        # 4. git fsck integrity check (only if no lock prevents it)
        if not locks:
            rc_fsck, out_fsck, err_fsck = run_cmd(["git", "fsck", "--no-dangling", "--no-progress"], cwd=repo, timeout=30)
            combined_fsck = "\n".join(x for x in (out_fsck, err_fsck) if x).strip()
            if rc_fsck != 0:
                findings.append({
                    "severity": "CRITICAL",
                    "code": "GIT_FSCK_FAILED",
                    "path": ".git",
                    "message": f"git fsck reported repository corruption: {combined_fsck[:240]}",
                })

        # 5. Working tree status + 0-byte modified files (preserve leading spaces from porcelain format)
        try:
            st_res = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=str(repo),
                capture_output=True,
                text=True,
                timeout=15,
            )
            rc_st, out_st = st_res.returncode, st_res.stdout.rstrip("\r\n")
        except Exception:
            rc_st, out_st = 1, ""
        if rc_st == 0 and out_st:
            for line in out_st.splitlines():
                if len(line) < 4:
                    continue
                status_xy = line[:2]
                rel_file = line[3:].strip().strip('"')
                if " -> " in rel_file:
                    rel_file = rel_file.split(" -> ", 1)[1].strip().strip('"')
                modified_files.append(f"{status_xy} {rel_file}")
                fpath = repo / rel_file
                if "D" not in status_xy and fpath.is_file():
                    try:
                        if fpath.stat().st_size == 0:
                            findings.append({
                                "severity": "CRITICAL",
                                "code": "WORKTREE_ZERO_BYTE_FILE",
                                "path": rel_file,
                                "message": "Modified or newly written file is truncated to 0 bytes (possible crash mid-write).",
                            })
                    except OSError:
                        pass

        # 6. Check .blackout local exclusion
        if (repo / ".blackout").exists() and not is_blackout_excluded(repo, git_dir):
            findings.append({
                "severity": "MEDIUM",
                "code": "BLACKOUT_DIR_NOT_EXCLUDED",
                "path": ".git/info/exclude",
                "message": ".blackout/ directory is not ignored in .git/info/exclude or .gitignore (risk of accidental commit).",
            })
    else:
        findings.append({
            "severity": "MEDIUM",
            "code": "NOT_A_GIT_REPO",
            "path": ".",
            "message": "Directory is not a Git repository; power-outage rollback safety is severely limited.",
        })

    # 7. Critical JSON integrity checks
    for rel_json in CRITICAL_JSON_FILES:
        jpath = repo / rel_json
        if not jpath.is_file():
            continue
        try:
            raw = jpath.read_text(encoding="utf-8")
            if not raw.strip():
                findings.append({
                    "severity": "CRITICAL",
                    "code": "JSON_EMPTY_TRUNCATED",
                    "path": rel_json,
                    "message": f"Critical JSON file '{rel_json}' is empty (0 bytes / whitespace only).",
                })
                continue
            payload = strip_jsonc_comments(raw) if rel_json in ("tsconfig.json", "jsconfig.json") else raw
            json.loads(payload)
        except Exception as exc:
            findings.append({
                "severity": "CRITICAL",
                "code": "JSON_CORRUPT_SYNTAX",
                "path": rel_json,
                "message": f"Critical JSON file '{rel_json}' failed to parse: {str(exc)[:160]}",
            })

    # 8. Incomplete node_modules detection
    nm_dir = repo / "node_modules"
    if nm_dir.is_dir():
        staging = nm_dir / ".staging"
        if staging.is_dir():
            findings.append({
                "severity": "HIGH",
                "code": "NPM_INTERRUPTED_STAGING",
                "path": "node_modules/.staging",
                "message": "Found node_modules/.staging leftover from an interrupted npm install; re-run `npm ci`.",
            })

    # 9. Session state checkpoint inspection
    state_info = parse_session_state(repo / ".blackout" / "SESSION_STATE.md")
    if state_info["exists"] and (state_info["status"] or "").upper() == "IN_PROGRESS":
        findings.append({
            "severity": "MEDIUM",
            "code": "SESSION_INTERRUPTED_STATE",
            "path": ".blackout/SESSION_STATE.md",
            "message": "Previous session checkpoint is still marked IN_PROGRESS (likely interrupted by power cut or abrupt exit).",
        })

    counts = Counter(f["severity"] for f in findings)
    return {
        "repo": str(repo),
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "is_git_repo": git_dir is not None,
        "branch": current_branch,
        "git_process_running": git_running,
        "modified_count": len(modified_files),
        "modified_sample": modified_files[:15],
        "session_state": state_info,
        "summary": {
            "CRITICAL": counts["CRITICAL"],
            "HIGH": counts["HIGH"],
            "MEDIUM": counts["MEDIUM"],
        },
        "findings": findings,
    }


def render_markdown(report: dict[str, Any]) -> str:
    s = report["summary"]
    out = [
        "# Corpoelec Shield — Blackout Doctor Report",
        "",
        f"- **Repository:** `{report['repo']}`",
        f"- **Branch:** `{report['branch']}` | **Active `git` process:** `{report['git_process_running']}`",
        f"- **Uncommitted paths:** `{report['modified_count']}`",
        f"- **Findings:** CRITICAL={s['CRITICAL']} | HIGH={s['HIGH']} | MEDIUM={s['MEDIUM']}",
        "",
    ]

    st = report["session_state"]
    if st["exists"]:
        out.append("## Last Checkpoint (`.blackout/SESSION_STATE.md`)")
        out.append(f"- **Status:** `{st['status']}` | **Updated (UTC):** `{st['updated_at_utc']}`")
        if st["goal"]:
            out.append(f"- **Goal:** {st['goal']}")
        if st["next_step"]:
            out.append(f"- **Exact Next Step:** {st['next_step']}")
        out.append("")

    by_sev: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in report["findings"]:
        by_sev[f["severity"]].append(f)

    for sev in ("CRITICAL", "HIGH", "MEDIUM"):
        items = by_sev.get(sev, [])
        out.append(f"## {sev} ({len(items)})")
        if not items:
            out.append("_None._")
        else:
            for it in items:
                out.append(f"- `[{it['code']}]` `{it['path']}` — {it['message']}")
        out.append("")

    if report["modified_sample"]:
        out.append("## Working Tree Changes (Sample)")
        for entry in report["modified_sample"]:
            out.append(f"- `{entry}`")
        out.append("")

    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description="Corpoelec Shield — Deterministic Post-Blackout Repository Doctor")
    parser.add_argument("repo_path", nargs="?", default=".", help="Target repository path (default: current directory)")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output")
    parser.add_argument("--init-state", action="store_true", help="Ensure .blackout/ is excluded and create .blackout/SESSION_STATE.md atomically if absent")
    parser.add_argument("--clean-stale-locks", action="store_true", help="Remove stale .git/*.lock files ONLY if zero git processes are running")
    args = parser.parse_args()

    repo = Path(args.repo_path).resolve()
    if not repo.exists() or not repo.is_dir():
        print(f"ERROR: Invalid directory: {repo}", file=sys.stderr)
        return 3

    git_dir = resolve_git_dir(repo)

    if args.init_state:
        state_file = init_session_state(repo, git_dir)
        print(f"Initialized crash-safe checkpoint: {state_file}")

    if args.clean_stale_locks:
        if not git_dir:
            print("ERROR: Not a Git repository; no lock files to clean.", file=sys.stderr)
            return 3
        if is_git_process_running():
            print("ABORTED: An active git process is currently running. Wait for it to exit before removing locks.", file=sys.stderr)
            return 3
        removed = []
        for lock in find_git_locks(git_dir):
            lock.unlink()
            removed.append(str(lock))
        print(f"Cleaned {len(removed)} stale Git lock file(s).")

    report = audit_workspace(repo)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(render_markdown(report))

    if report["summary"]["CRITICAL"] > 0:
        return 2
    if report["summary"]["HIGH"] > 0 or report["summary"]["MEDIUM"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
