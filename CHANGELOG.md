# Changelog

All notable changes to **Corpoelec Shield** are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-17

### Fixed
- **String-aware JSONC parsing (`blackout_doctor.py`):** Replaced regex-based comment stripping in `strip_jsonc_comments` with a state-machine parser and UTF-8 BOM (`utf-8-sig`) decoding. Prevents false `CRITICAL JSON_CORRUPT_SYNTAX` alarms on `tsconfig.json` / `jsconfig.json` files containing globs (`"src/**/*"`, `"**/dist"`), URLs (`"https://..."`), inline `//` comments, or trailing commas.
- **Zero-byte working-tree false positives (`blackout_doctor.py`):**
  - Ignored intentionally empty marker files (`__init__.py`, `.gitkeep`, `.keep`, `.nojekyll`, `py.typed`), new untracked non-config placeholders, and committed 0-byte fixtures (including renames).
  - Checked both `HEAD:<orig_file>` and staged index `:<rel_file>` via `_tracked_blob_was_nonzero` so `CRITICAL WORKTREE_ZERO_BYTE_FILE` only fires when previously non-empty tracked/staged content is truncated to 0 bytes.
- **Pack `.keep` files in `.git/objects/pack/` (`blackout_doctor.py`):** Restricted `find_zero_byte_git_objects` to 2-hex-digit loose object directories and pack artifacts (`.pack`, `.idx`, `.rev`, `.bitmap`, `.mtimes`), eliminating false `CRITICAL GIT_ZERO_BYTE_OBJECT` reports on legitimate 0-byte `.keep` files.
- **Clean `--init-state` exit status (`blackout_doctor.py`):** Initializing `.blackout/SESSION_STATE.md` with `--init-state` no longer triggers `MEDIUM SESSION_INTERRUPTED_STATE` (`rc=1`) during the same initialization run.
- **Filename & unborn-repo handling (`blackout_doctor.py`):** Switched to `git -c core.quotePath=false status --porcelain=v1 -z` for safe parsing of spaces, Unicode names, and renames; added `git symbolic-ref --short HEAD` fallback for unborn repositories with zero commits.
- **`git fsck` timeout handling (`blackout_doctor.py`):** Added `run_cmd_status` timeout detection (`MEDIUM GIT_FSCK_TIMEOUT` instead of false `CRITICAL GIT_FSCK_FAILED`), plus `--skip-fsck` and `--fsck-timeout` flags for large repositories.
- **Multiline checkpoint parsing (`blackout_doctor.py`):** Updated `parse_session_state` to capture full multiline sections under `## Goal` and `## Exact Next Step`.
- **Installer argument validation (`scripts/install.sh`):** Added missing-value guard for `--target`.
- **Claude Code subagent path (`providers/claude-code/agents/corpoelec-guardian.md`):** Replaced hardcoded `~/.claude/skills/...` script path with flexible skill-path discovery.

### Changed
- **Honest scope & UPS recommendation:** Updated `README.md`, `rules/corpoelec-shield-protocol.md`, and `skills/corpoelec-shield/SKILL.md` to emphasize that software cannot replace a hardware UPS on the PC and that micro-batches/checkpoints serve to enforce discipline and bound the blast radius.
- **Expanded test suite (`tests/test_blackout_doctor.py`):** Added regression tests covering JSONC globs/BOM, empty markers, renamed 0-byte fixtures, `pack/*.keep`, spaced/Unicode paths, unborn repositories, and multiline `SESSION_STATE.md` parsing (8/8 tests passing).

## [1.0.0] - 2026-12-17

### Added
- Initial release of the **Corpoelec Shield** resilience triad:
  - Always-on protocol rule (`rules/corpoelec-shield-protocol.md`).
  - On-demand `/corpoelec-shield` workflow skill (`recover`, `checkpoint`, `handoff`) with recovery playbook and state template.
  - Hybrid `corpoelec-guardian` agent for Google Antigravity (`flash`) and Claude Code (`haiku`).
  - Deterministic zero-dependency scanner (`skills/corpoelec-shield/scripts/blackout_doctor.py`).
  - Cross-platform installers (`scripts/install.ps1`, `scripts/install.sh`) for Antigravity, Claude Code, Codex, and universal `~/.agents/skills`.
  - Pixel-art emblem (`assets/logo.png`), MIT license, and initial unit tests.
