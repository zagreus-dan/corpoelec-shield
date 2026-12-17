<#
.SYNOPSIS
  Installs or uninstalls Corpoelec Shield globally for Google Antigravity, Claude Code, Codex, and universal Agent Skills tools.
.EXAMPLE
  .\scripts\install.ps1 -Target antigravity
  .\scripts\install.ps1 -Target all
  .\scripts\install.ps1 -Target antigravity -Uninstall
#>
param(
  [ValidateSet("antigravity", "claude", "codex", "universal", "all")]
  [string]$Target = "antigravity",
  [switch]$Uninstall
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$HomeDir = $env:USERPROFILE

function Merge-Snippet {
  param([string]$TargetFile, [string]$SnippetFile)
  $beginMarker = "<!-- BEGIN corpoelec-shield -->"
  $endMarker = "<!-- END corpoelec-shield -->"
  $snippet = (Get-Content -Raw -Encoding UTF8 $SnippetFile).Trim()
  $dir = Split-Path -Parent $TargetFile
  if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }

  if (-not (Test-Path $TargetFile)) {
    Set-Content -Path $TargetFile -Value ($snippet + "`n") -Encoding UTF8
    return
  }

  $existing = Get-Content -Raw -Encoding UTF8 $TargetFile
  $pattern = "(?s)" + [regex]::Escape($beginMarker) + ".*?" + [regex]::Escape($endMarker)
  if ($existing -match $pattern) {
    $updated = [regex]::Replace($existing, $pattern, $snippet)
  } else {
    $sep = if ($existing.EndsWith("`n")) { "`n" } else { "`n`n" }
    $updated = $existing + $sep + $snippet + "`n"
  }
  Set-Content -Path $TargetFile -Value $updated -Encoding UTF8
}

function Remove-Snippet {
  param([string]$TargetFile)
  if (-not (Test-Path $TargetFile)) { return }
  $beginMarker = "<!-- BEGIN corpoelec-shield -->"
  $endMarker = "<!-- END corpoelec-shield -->"
  $existing = Get-Content -Raw -Encoding UTF8 $TargetFile
  $pattern = "(?s)\r?\n*" + [regex]::Escape($beginMarker) + ".*?" + [regex]::Escape($endMarker) + "\r?\n*"
  $updated = [regex]::Replace($existing, $pattern, "`n").Trim()
  if ([string]::IsNullOrWhiteSpace($updated)) {
    Remove-Item -Force $TargetFile
  } else {
    Set-Content -Path $TargetFile -Value ($updated + "`n") -Encoding UTF8
  }
}

function Copy-SkillDir {
  param([string]$DestParent)
  New-Item -ItemType Directory -Force -Path $DestParent | Out-Null
  $dest = Join-Path $DestParent "corpoelec-shield"
  if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
  Copy-Item -Recurse -Force (Join-Path $RepoRoot "skills\corpoelec-shield") $dest
}

$targets = if ($Target -eq "all") { @("antigravity", "claude", "codex", "universal") } else { @($Target) }

foreach ($t in $targets) {
  switch ($t) {
    "antigravity" {
      $cfg = Join-Path $HomeDir ".gemini\config"
      $ruleDst = Join-Path $cfg "rules\corpoelec-shield-protocol.md"
      $skillDst = Join-Path $cfg "skills\corpoelec-shield"
      $agentDst = Join-Path $cfg "agents\corpoelec-guardian.md"
      if ($Uninstall) {
        Remove-Item -Force -ErrorAction SilentlyContinue $ruleDst, $agentDst
        if (Test-Path $skillDst) { Remove-Item -Recurse -Force $skillDst }
        Write-Host "[antigravity] Uninstalled Corpoelec Shield."
      } else {
        New-Item -ItemType Directory -Force -Path (Join-Path $cfg "rules"), (Join-Path $cfg "agents") | Out-Null
        Copy-Item -Force (Join-Path $RepoRoot "rules\corpoelec-shield-protocol.md") $ruleDst
        Copy-SkillDir (Join-Path $cfg "skills")
        Copy-Item -Force (Join-Path $RepoRoot "agents\corpoelec-guardian.md") $agentDst
        Write-Host "[antigravity] Installed Rule + Skill + Hybrid Agent into $cfg"
      }
    }
    "claude" {
      $cfg = Join-Path $HomeDir ".claude"
      $claudeMd = Join-Path $cfg "CLAUDE.md"
      $skillDst = Join-Path $cfg "skills\corpoelec-shield"
      $agentDst = Join-Path $cfg "agents\corpoelec-guardian.md"
      if ($Uninstall) {
        Remove-Snippet -TargetFile $claudeMd
        Remove-Item -Force -ErrorAction SilentlyContinue $agentDst
        if (Test-Path $skillDst) { Remove-Item -Recurse -Force $skillDst }
        Write-Host "[claude] Uninstalled Corpoelec Shield."
      } else {
        New-Item -ItemType Directory -Force -Path (Join-Path $cfg "agents") | Out-Null
        Merge-Snippet -TargetFile $claudeMd -SnippetFile (Join-Path $RepoRoot "templates\CLAUDE_SNIPPET.md")
        Copy-SkillDir (Join-Path $cfg "skills")
        Copy-Item -Force (Join-Path $RepoRoot "providers\claude-code\agents\corpoelec-guardian.md") $agentDst
        Write-Host "[claude] Installed CLAUDE.md snippet + Skill + Subagent into $cfg"
      }
    }
    "codex" {
      $codexMd = Join-Path $HomeDir ".codex\AGENTS.md"
      $skillDst = Join-Path $HomeDir ".agents\skills\corpoelec-shield"
      if ($Uninstall) {
        Remove-Snippet -TargetFile $codexMd
        if (Test-Path $skillDst) { Remove-Item -Recurse -Force $skillDst }
        Write-Host "[codex] Uninstalled Corpoelec Shield."
      } else {
        Merge-Snippet -TargetFile $codexMd -SnippetFile (Join-Path $RepoRoot "templates\AGENTS_SNIPPET.md")
        Copy-SkillDir (Join-Path $HomeDir ".agents\skills")
        Write-Host "[codex] Installed AGENTS.md snippet + universal Skill (~/.agents/skills)"
      }
    }
    "universal" {
      $skillDst = Join-Path $HomeDir ".agents\skills\corpoelec-shield"
      if ($Uninstall) {
        if (Test-Path $skillDst) { Remove-Item -Recurse -Force $skillDst }
        Write-Host "[universal] Removed ~/.agents/skills/corpoelec-shield"
      } else {
        Copy-SkillDir (Join-Path $HomeDir ".agents\skills")
        Write-Host "[universal] Installed Skill into ~/.agents/skills/corpoelec-shield (Cursor, OpenCode, Codex, Antigravity)"
      }
    }
  }
}
