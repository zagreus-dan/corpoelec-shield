<div align="center">
  <img src="./assets/logo.svg" alt="Corpoelec Shield Logo" width="110" height="110" />
  <h1>Corpoelec Shield</h1>
  <p><strong>Tríada global anti-apagones (Rule + Skill + Subagente Híbrido) para programar con agentes de IA bajo redes eléctricas inestables.</strong></p>
  <p><em>Global power-outage resilience triad (Rule + Skill + Hybrid Subagent) for AI-assisted coding on unstable electricity grids.</em></p>
  <p>
    <a href="#español">🇻🇪 Leer en Español</a> &nbsp;·&nbsp;
    <a href="#english">🇬🇧 Read in English</a>
  </p>
</div>

---

<a id="español"></a>
## 🇻🇪 Español

### ¿Qué problema resuelve?
Si programas con **Google Antigravity**, **Claude Code**, **OpenAI Codex**, **Cursor** u **OpenCode** desde Venezuela (o cualquier país con cortes eléctricos imprevistos y sin UPS en tu PC de escritorio), un apagón a mitad de sesión suele causar tres desastres:
1. **Pérdida de contexto de la IA:** al volver la luz, pierdes el hilo de lo que el agente estaba haciendo y gastas tokens reconstruyéndolo.
2. **Corrupción silenciosa de Git o archivos:** `.git/index.lock` huérfanos, objetos de 0 bytes en `.git/objects/`, `package.json` truncados o `node_modules/.staging` a medias.
3. **Refactors gigantes a mitad de camino:** ediciones masivas sin checkpoint dejan el proyecto roto e imposible de compilar.

**Corpoelec Shield** empaqueta toda su lógica y prompts en **inglés** (para ahorrar tokens y maximizar compatibilidad con cualquier LLM) en una tríada ultraligera con **0 dependencias externas** (solo Python 3 estándar):

```mermaid
flowchart TD
    A["Sesión de Coding Normal<br/>Rule always_on (< 2 KB)"] -->|Micro-lotes 1-3 archivos| B[".blackout/SESSION_STATE.md<br/>(excluido en .git/info/exclude)"]
    B -->|Bajón o refactor riesgoso| C["/corpoelec-shield checkpoint<br/>Commit WIP atómico + push opcional"]
    B -.->|Apagón imprevisto| D["Regresa la electricidad"]
    D --> E["Subagente Híbrido: corpoelec-guardian<br/>(tier flash · contexto aislado)"]
    E --> F["scripts/blackout_doctor.py<br/>Locks Git · git fsck · JSON 0-bytes · node_modules"]
    F --> G["Reporte de rescate en <= 15 líneas<br/>+ siguiente paso exacto"]
    G --> A
    B -->|Racionamiento programado| H["/corpoelec-shield handoff<br/>Cierre limpio + push remoto"]
```

### Componentes de la tríada

| Pieza | Archivo | Rol |
| :--- | :--- | :--- |
| **Rule (`always_on`)** | `rules/corpoelec-shield-protocol.md` | Pesa < 2 KB. Obliga a trabajar en micro-lotes de 1–3 archivos, mantener `.blackout/SESSION_STATE.md` sin ensuciar Git y bloquear acciones destructivas (`git reset --hard`, migraciones, borrados) sin checkpoint previo. |
| **Skill (`/corpoelec-shield`)** | `skills/corpoelec-shield/SKILL.md` + `scripts/blackout_doctor.py` | Carga bajo demanda (0 tokens en reposo). Ejecuta los modos **`recover`**, **`checkpoint`** y **`handoff`**, apoyado en un escáner determinista Python 3 sin dependencias. |
| **Agente Híbrido (`corpoelec-guardian`)** | `agents/corpoelec-guardian.md` (`providers/claude-code/agents/` para Claude) | Configurado en modo **híbrido** (`mainAgent: true` + `subagent: true`, modelo `flash`). Puede trabajar en segundo plano al volver de un apagón sin llenar tu ventana de contexto, o seleccionarse directo desde `/agents`. |

### Instalación rápida

#### 1. Google Antigravity (CLI, App o IDE)
- **Opción recomendada (como Plugin en 1 comando desde Antigravity CLI):**
  ```bash
  agy plugin install https://github.com/zagreus-dan/corpoelec-shield
  ```
- **Opción instalador global (Windows PowerShell):**
  ```powershell
  git clone https://github.com/zagreus-dan/corpoelec-shield.git
  cd corpoelec-shield
  .\scripts\install.ps1 -Target antigravity
  ```
- **Linux / macOS / WSL:**
  ```bash
  git clone https://github.com/zagreus-dan/corpoelec-shield.git
  cd corpoelec-shield
  ./scripts/install.sh --target antigravity
  ```

#### 2. Claude Code, OpenAI Codex, Cursor u OpenCode
El mismo instalador detecta y configura la ruta estándar de cada herramienta (sin borrar tus reglas previas; usa bloques delimitados `<!-- BEGIN corpoelec-shield -->`):

| Herramienta | Windows (PowerShell) | Linux / macOS / WSL | Qué instala |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `.\scripts\install.ps1 -Target claude` | `./scripts/install.sh --target claude` | Bloque en `~/.claude/CLAUDE.md`, Skill en `~/.claude/skills/`, Subagente `haiku` en `~/.claude/agents/` |
| **OpenAI Codex** | `.\scripts\install.ps1 -Target codex` | `./scripts/install.sh --target codex` | Bloque en `~/.codex/AGENTS.md` + Skill universal en `~/.agents/skills/` |
| **Cursor / OpenCode** | `.\scripts\install.ps1 -Target universal` | `./scripts/install.sh --target universal` | Skill universal en `~/.agents/skills/corpoelec-shield/` |
| **Todos a la vez** | `.\scripts\install.ps1 -Target all` | `./scripts/install.sh --target all` | Instala en todas las herramientas anteriores |

### Uso diario

- **Al volver la luz tras un apagón:**
  ```text
  /corpoelec-shield recover
  ```
  *(O corre el escáner directo en terminal sin gastar ni 1 token de IA):*
  ```powershell
  python "$env:USERPROFILE\.gemini\config\skills\corpoelec-shield\scripts\blackout_doctor.py" .
  ```
- **Antes de un refactor grande o si baja el voltaje:**
  ```text
  /corpoelec-shield checkpoint "antes de migrar tablas MariaDB"
  ```
- **Antes de un racionamiento programado (cierre limpio + push):**
  ```text
  /corpoelec-shield handoff
  ```
- **Invocar directo al agente híbrido en Antigravity CLI:**
  ```bash
  agy --agent corpoelec-guardian
  ```

### Cómo desactivar o desinstalar el agente / plugin cuando no lo necesites
- **Si instalaste vía plugin de Antigravity:**
  ```bash
  agy plugin disable corpoelec-shield   # desactiva todo sin borrar
  agy plugin enable corpoelec-shield    # vuelve a activar
  ```
- **Si instalaste vía `install.ps1` / `install.sh` y solo quieres silenciar el subagente:**
  - Desde **Antigravity App/IDE:** *Customizations → Installed* y desactiva `corpoelec-guardian` (o `corpoelec-shield-protocol`).
  - O crea/agrega en `~/.gemini/config/agents.json`:
    ```json
    { "exclude": ["corpoelec-guardian"] }
    ```
- **Desinstalación completa:**
  ```powershell
  .\scripts\install.ps1 -Target antigravity -Uninstall
  # Linux/macOS: ./scripts/install.sh --target antigravity --uninstall
  ```

---

<a id="english"></a>
## 🇬🇧 English

### Why Corpoelec Shield?
Built for developers working with **Google Antigravity**, **Claude Code**, **OpenAI Codex**, **Cursor**, or **OpenCode** on unstable electricity grids (especially without a desktop UPS). Sudden power outages commonly leave behind stale `.git/index.lock` files, 0-byte corrupted objects in `.git/objects/`, truncated `package.json` / `tsconfig.json` files, half-written refactors, and lost AI session context.

All rules, skills, subagent prompts, and scripts are written in **concise English** for minimal token overhead and universal LLM compatibility, with **zero external runtime dependencies** (Python 3 standard library only).

### What's Inside

- **`rules/corpoelec-shield-protocol.md`** (`trigger: always_on`, `< 2 KB`): Enforces atomic 1–3 file micro-batches, local crash-safe checkpoints in `.blackout/SESSION_STATE.md` (automatically ignored via `.git/info/exclude`, never polluting `.gitignore`), destructive-command guardrails, and post-outage triage routing.
- **`skills/corpoelec-shield/`** (`/corpoelec-shield`): On-demand workflow supporting `recover`, `checkpoint`, and `handoff`, powered by `scripts/blackout_doctor.py` (read-only by default; checks live `git` processes before ever cleaning stale locks via `--clean-stale-locks`, validates `git fsck`, detects 0-byte objects/working files, checks JSON configs, and reads `.blackout/SESSION_STATE.md`).
- **`agents/corpoelec-guardian.md`** (+ Claude Code variant under `providers/claude-code/agents/`): Hybrid agent (`mainAgent: true`, `subagent: true`, `model: flash`) that runs post-outage diagnostics in an isolated context window or can be launched directly via `/agents` / `agy --agent corpoelec-guardian`.

### Quick Install

```bash
# Google Antigravity CLI (native plugin)
agy plugin install https://github.com/zagreus-dan/corpoelec-shield
```

Or via cross-IDE installers (supports `antigravity`, `claude`, `codex`, `universal`, `all` + uninstall):

```powershell
# Windows PowerShell
git clone https://github.com/zagreus-dan/corpoelec-shield.git
cd corpoelec-shield
.\scripts\install.ps1 -Target antigravity   # or claude | codex | universal | all
```

```bash
# Linux / macOS / WSL
git clone https://github.com/zagreus-dan/corpoelec-shield.git
cd corpoelec-shield
./scripts/install.sh --target antigravity   # or claude | codex | universal | all
```

### Standalone Zero-Token Check

```bash
python3 skills/corpoelec-shield/scripts/blackout_doctor.py /path/to/your/repo
python3 skills/corpoelec-shield/scripts/blackout_doctor.py /path/to/your/repo --json
python3 skills/corpoelec-shield/scripts/blackout_doctor.py /path/to/your/repo --init-state
python3 skills/corpoelec-shield/scripts/blackout_doctor.py /path/to/your/repo --clean-stale-locks
```

### Running Tests

```bash
python3 -m unittest discover -s tests -v
```

### License
MIT © 2026 [zagreus-dan](https://github.com/zagreus-dan)
