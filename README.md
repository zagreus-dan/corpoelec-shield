<div align="center">
  <img src="./assets/logo.png" alt="Corpoelec Shield 16/32-bit Pixel Art Logo" width="144" height="144" />
  <h1>Corpoelec Shield</h1>
  <p><strong>Trifuerza global anti-apagones (Rule + Skill + Subagente Híbrido) para programar con agentes de IA bajo redes eléctricas inestables.</strong></p>
  <p><em>Global power-outage resilience triad (Rule + Skill + Hybrid Subagent) for AI-assisted coding on unstable electricity grids.</em></p>
  <p>
    <a href="#español">🇻🇪 Leer en Español</a> &nbsp;·&nbsp;
    <a href="#english">🇬🇧 Read in English</a>
  </p>
</div>

---

<a id="español"></a>
## 🇻🇪 Español

### Contexto: ¿Por qué existe este proyecto?
Si desarrollas software desde **Venezuela**, conoces demasiado bien el escenario: estás en pleno *flow* trabajando con un agente de IA ya sea **Google Antigravity**, **Claude Code** (Si no te han baneado todavia), **OpenAI Codex**, **Cursor** u **OpenCode**, el agente está editando varios archivos o ejecutando una migración, y de golpe llega un **bajón de voltaje** o un **corte eléctrico imprevisto de 4 a 6 horas**.

Muchos devs venezolanos trabajamos en **PCs o mini PCs de escritorio o equipos sin UPS** (manteniendo solo el router/internet vivo con un MiniUPS). Cuando la electricidad se va sin avisar como es común en medio de una sesión agéntica, pasan tres cosas:
1. **Pérdida total de contexto:** al volver la luz, la sesión anterior murió y terminas quemando tokens y tiempo tratando de reconstruir en qué archivo ibas.
2. **Corrupción silenciosa de Git y del proyecto:** archivos `.git/index.lock` huérfanos, objetos truncados a 0 bytes dentro de `.git/objects/`, `package.json` vacíos o `node_modules/.staging` rotos a mitad de un `npm install`.
3. **Refactors gigantes a medias:** el agente modificó 12 archivos sin hacer un solo checkpoint y al encender el equipo nada compila.

**Corpoelec Shield** nació exactamente para sobrevivir a esa realidad cotidiana y compartir una solución práctica con otros connacionales (y con cualquier desarrollador en Latinoamérica o el mundo que lidie con redes eléctricas inestables).

> **Alcance real y recomendación de hardware (UPS)**
> - **Un software no sustituye a un UPS:** Si la electricidad se corta en seco mientras el sistema operativo o el agente está escribiendo en disco, **lo que no se haya guardado ni commiteado se va a perder**. Siempre que puedas, **la primera recomendación es conectar la PC a un UPS** (no solo el router a un MiniUPS).
> - **Qué resuelve exactamente esta herramienta:** El protocolo de micro-lotes, checkpoints y `SESSION_STATE.md` existe para **forzar disciplina operativa** y **acotar el radio de daño**: si se va la luz (o el UPS se agota en un corte de 4–6 h), pierdes a lo sumo un lote pequeño de 1–3 archivos y tienes triaje determinista al encender el equipo.

> **Aviso Open Source y Disclaimer**
> - **Proyecto abierto a la comunidad:** Este repositorio se publica bajo licencia **MIT** y **queda completamente abierto a correcciones, sugerencias, Issues y Pull Requests** (mejoras al detector, soporte para más IDEs/agentes, casos borde en Windows/Linux/macOS o nuevas recetas de recuperación). Si te salvó un proyecto o encontraste un fallo, ¡contribuye sin pena!
> - **Aclaratoria de marca:** *Corpoelec Shield* es una iniciativa independiente y comunitaria de código abierto. **No está afiliada, respaldada ni vinculada oficialmente con CORPOELEC (Corporación Eléctrica Nacional)**. Tanto el nombre como el emblema retro en *pixel art* son un guiño humorístico y cultural a la experiencia diaria de programar en Venezuela.

---

### ¿Cómo funciona esta "trifuerza"?

Toda la lógica interna, reglas, prompts y scripts están escritos en **inglés conciso** (para minimizar consumo de tokens y maximizar la compatibilidad con cualquier LLM), con **0 dependencias externas** (solo Python 3 estándar):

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

### Componentes de la trifuerza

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

### Cómo desactivar o desinstalar cuando no lo necesites
- **Si instalaste vía plugin de Antigravity:**
  ```bash
  agy plugin disable corpoelec-shield   # desactiva todo sin borrar
  agy plugin enable corpoelec-shield    # vuelve a activar
  ```
- **Si instalaste vía `install.ps1` / `install.sh` y solo quieres silenciar el subagente:**
  - Desde **Antigravity App/IDE:** *Customizations → Installed* y desactiva `corpoelec-guardian` (o `corpoelec-shield-protocol`).
  - O agrega en `~/.gemini/config/agents.json`:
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

### Background & Context (Born in Venezuela)
Coding with AI agents like **Google Antigravity**, **Claude Code** (if you're not banned yet), **OpenAI Codex**, **Cursor**, **OpenCode** from **Venezuela** comes with a very specific boss fight: sudden voltage dips (*bajones*) and unannounced **4-to-6-hour power outages** right in the middle of a refactor, database migration, or `npm install`—often on desktop mini-PCs without a UPS while only the router stays alive on a MiniUPS.

When the grid drops mid-turn, developers lose AI session context and face stale `.git/index.lock` files, 0-byte corrupted objects in `.git/objects/`, truncated `package.json` / `tsconfig.json` files, or half-finished multi-file edits. **Corpoelec Shield** was built out of that daily necessity and shared openly for fellow Venezuelan developers—and anyone else coding under unreliable electricity grids worldwide.

> **Honest Scope & Hardware Recommendation (UPS First)**
> - **Software cannot replace a UPS:** If power cuts mid-write without battery backup, unsaved/unflushed buffers will be lost. **Using a UPS on your PC (not just a MiniUPS on the router) is always the #1 recommendation.**
> - **What Corpoelec Shield actually provides:** Micro-batches, local `SESSION_STATE.md` checkpoints, and frequent `wip(checkpoint)` commits enforce **engineering discipline to bound the blast radius**—losing at most 1–3 files instead of an entire multi-file refactor—and give you deterministic post-blackout triage when power returns.

> **Open Source Notice & Disclaimer**
> - **Contributions & Corrections Welcome:** Released under the **MIT License**, this project is **100% open to corrections, bug reports, Issues, and Pull Requests** (new recovery checks, edge-case fixes on Windows/Linux/macOS, or adapters for additional AI IDEs).
> - **Trademark Disclaimer:** *Corpoelec Shield* is an independent, community-driven open-source project. It is **not affiliated with, sponsored by, or endorsed by CORPOELEC (Corporación Eléctrica Nacional)**. Both the name and the retro 16/32-bit pixel-art lightning shield emblem are a playful cultural nod to Venezuelan developer life.

---

### What's Inside

All rules, skill instructions, subagent prompts, and scripts are written in **concise English** for minimal token overhead and universal LLM compatibility, with **zero external runtime dependencies** (Python 3 standard library only):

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
python3 skills/corpoelec-shield/scripts/blackout_doctor.py /path/to/your/repo --skip-fsck   # large monorepos
```

### Running Tests

```bash
python3 -m unittest discover -s tests -v
```

### License
MIT © 2026 [zagreus-dan](https://github.com/zagreus-dan)
