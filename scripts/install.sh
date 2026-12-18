#!/usr/bin/env bash
set -euo pipefail

# Corpoelec Shield Installer (Linux / macOS / WSL)
# Usage:
#   ./scripts/install.sh --target antigravity
#   ./scripts/install.sh --target all
#   ./scripts/install.sh --target antigravity --uninstall

TARGET="antigravity"
UNINSTALL=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      if [[ $# -lt 2 || -z "${2:-}" ]]; then
        echo "Error: --target requires a value (antigravity|claude|codex|universal|all)." >&2
        exit 2
      fi
      TARGET="$2"
      shift 2
      ;;
    --uninstall) UNINSTALL=1; shift ;;
    -h|--help)
      echo "Usage: $0 [--target antigravity|claude|codex|universal|all] [--uninstall]"
      exit 0 ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

merge_snippet() {
  local target_file="$1"
  local snippet_file="$2"
  mkdir -p "$(dirname "$target_file")"
  python3 - "$target_file" "$snippet_file" <<'PY'
import re, sys
from pathlib import Path

target = Path(sys.argv[1])
snippet = Path(sys.argv[2]).read_text(encoding="utf-8").strip()
begin = "<!-- BEGIN corpoelec-shield -->"
end = "<!-- END corpoelec-shield -->"

if not target.exists():
    target.write_text(snippet + "\n", encoding="utf-8")
else:
    existing = target.read_text(encoding="utf-8")
    pat = re.compile(re.escape(begin) + r".*?" + re.escape(end), re.S)
    if pat.search(existing):
        updated = pat.sub(snippet, existing)
    else:
        sep = "\n" if existing.endswith("\n") else "\n\n"
        updated = existing + sep + snippet + "\n"
    target.write_text(updated, encoding="utf-8")
PY
}

remove_snippet() {
  local target_file="$1"
  [[ -f "$target_file" ]] || return 0
  python3 - "$target_file" <<'PY'
import re, sys
from pathlib import Path

target = Path(sys.argv[1])
begin = "<!-- BEGIN corpoelec-shield -->"
end = "<!-- END corpoelec-shield -->"
existing = target.read_text(encoding="utf-8")
pat = re.compile(r"\n*" + re.escape(begin) + r".*?" + re.escape(end) + r"\n*", re.S)
updated = pat.sub("\n", existing).strip()
if not updated:
    target.unlink()
else:
    target.write_text(updated + "\n", encoding="utf-8")
PY
}

copy_skill() {
  local dest_parent="$1"
  mkdir -p "$dest_parent"
  rm -rf "$dest_parent/corpoelec-shield"
  cp -R "$REPO_ROOT/skills/corpoelec-shield" "$dest_parent/corpoelec-shield"
  chmod +x "$dest_parent/corpoelec-shield/scripts/blackout_doctor.py"
}

if [[ "$TARGET" == "all" ]]; then
  TARGETS=(antigravity claude codex universal)
else
  TARGETS=("$TARGET")
fi

for t in "${TARGETS[@]}"; do
  case "$t" in
    antigravity)
      CFG="$HOME/.gemini/config"
      if [[ "$UNINSTALL" -eq 1 ]]; then
        rm -f "$CFG/rules/corpoelec-shield-protocol.md" "$CFG/agents/corpoelec-guardian.md"
        rm -rf "$CFG/skills/corpoelec-shield"
        echo "[antigravity] Uninstalled Corpoelec Shield."
      else
        mkdir -p "$CFG/rules" "$CFG/agents"
        cp "$REPO_ROOT/rules/corpoelec-shield-protocol.md" "$CFG/rules/corpoelec-shield-protocol.md"
        copy_skill "$CFG/skills"
        cp "$REPO_ROOT/agents/corpoelec-guardian.md" "$CFG/agents/corpoelec-guardian.md"
        echo "[antigravity] Installed Rule + Skill + Hybrid Agent into $CFG"
      fi
      ;;
    claude)
      CFG="$HOME/.claude"
      if [[ "$UNINSTALL" -eq 1 ]]; then
        remove_snippet "$CFG/CLAUDE.md"
        rm -f "$CFG/agents/corpoelec-guardian.md"
        rm -rf "$CFG/skills/corpoelec-shield"
        echo "[claude] Uninstalled Corpoelec Shield."
      else
        mkdir -p "$CFG/agents"
        merge_snippet "$CFG/CLAUDE.md" "$REPO_ROOT/templates/CLAUDE_SNIPPET.md"
        copy_skill "$CFG/skills"
        cp "$REPO_ROOT/providers/claude-code/agents/corpoelec-guardian.md" "$CFG/agents/corpoelec-guardian.md"
        echo "[claude] Installed CLAUDE.md snippet + Skill + Subagent into $CFG"
      fi
      ;;
    codex)
      if [[ "$UNINSTALL" -eq 1 ]]; then
        remove_snippet "$HOME/.codex/AGENTS.md"
        rm -rf "$HOME/.agents/skills/corpoelec-shield"
        echo "[codex] Uninstalled Corpoelec Shield."
      else
        merge_snippet "$HOME/.codex/AGENTS.md" "$REPO_ROOT/templates/AGENTS_SNIPPET.md"
        copy_skill "$HOME/.agents/skills"
        echo "[codex] Installed AGENTS.md snippet + universal Skill (~/.agents/skills)"
      fi
      ;;
    universal)
      if [[ "$UNINSTALL" -eq 1 ]]; then
        rm -rf "$HOME/.agents/skills/corpoelec-shield"
        echo "[universal] Removed ~/.agents/skills/corpoelec-shield"
      else
        copy_skill "$HOME/.agents/skills"
        echo "[universal] Installed Skill into ~/.agents/skills/corpoelec-shield"
      fi
      ;;
    *)
      echo "Invalid target: $t" >&2
      exit 2
      ;;
  esac
done
