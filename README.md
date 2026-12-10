<div align="center">
  <h1>agent-conventions</h1>

  <p>
    3-tier skill management, zero-slop Git conventions, and a Gemini RAG skill curator for <strong>Antigravity (<code>agy</code>)</strong>, <strong>Codex</strong>, and <strong>Claude Code</strong>.
  </p>

  <p>
    <a href="https://github.com/oktavsm/agent-conventions/stargazers"><img alt="GitHub Stars" src="https://img.shields.io/github/stars/oktavsm/agent-conventions?style=flat-square&color=2da44e" /></a>
    <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-444d56?style=flat-square" /></a>
    <img alt="Python >= 3.10" src="https://img.shields.io/badge/python-%3E%3D3.10-18181b?style=flat-square" />
    <img alt="Agents: agy | Codex | Claude" src="https://img.shields.io/badge/agents-agy%20%7C%20codex%20%7C%20claude-1f6feb?style=flat-square" />
    <img alt="RAG: Gemini Embedding 2" src="https://img.shields.io/badge/rag-gemini%20embedding%202-0f766e?style=flat-square" />
  </p>

  <p>
    <a href="#architecture">Architecture</a> ·
    <a href="#install">Install</a> ·
    <a href="#features">Features</a> ·
    <a href="#usage">Usage</a> ·
    <a href="#curation-rubric">Curation Rubric</a> ·
    <a href="#supported-agents">Agents</a> ·
    <a href="#security--trust-boundary">Security</a> ·
    <a href="#repository-layout">Layout</a> ·
    <a href="#star-history">Stars</a>
  </p>
</div>

> **Design note:** `agent-conventions` keeps a single canonical skill catalog in `~/.skills-library/catalog/` so large skill collections never overflow agent context budgets. All indexing, symlinking, and keyword search work fully offline; Gemini RAG curation and semantic search are optional and activate automatically when `~/.config/skill-curator/keys.env` is configured.

---

## Architecture

Installing thousands of community skills flat into `~/.agents/skills` or agent directories causes two silent failures: duplicate copies across agents and **context-budget truncation**, where ~90% of skill descriptions are stripped before the model ever sees them. `agent-conventions` replaces flat directories with a 3-tier pipeline backed by a 9-branch taxonomy and an incremental `gemini-embedding-2` vector store.

```mermaid
flowchart LR
  Source["Git Repo / Local Installs"]
  Sync["skill-sync (Harvest & Dedup)"]
  Catalog["Tier 2: ~/.skills-library/catalog<br/>9-Branch Tree + embeddings.npz"]
  Curator["Gemini RAG Curator<br/>(Top-K Overlap + 5-Dim Rubric)"]
  Core["Tier 1: Global Core (<= 82)<br/>agy · Codex · Claude"]
  Repo["Tier 3: Project AGENTS.md<br/>(agent-onboard)"]

  Source --> Sync --> Catalog
  Catalog <-- "Cosine RAG + JSON Schema" --> Curator
  Curator -- "Score >= 78 & passes all gates" --> Core
  Catalog -- "find-skill --rag / stack match" --> Repo
```

---

## Install

Clone the repository and run the installer. It sets up `~/.skills-library/`, builds the taxonomy index if skills are already present, and installs `find-skill`, `skill-sync`, and `agent-onboard` into `~/.local/bin/`:

```sh
git clone https://github.com/oktavsm/agent-conventions.git
cd agent-conventions
./install.sh
```

**Prerequisites:**
- Python `>= 3.10` (`numpy` required only if enabling Gemini RAG vector search & curation)
- `git` and `rsync`
- Optional: one or more Google AI Studio API keys for `gemini-embedding-2` semantic search and Gemini RAG curation

**Enable Gemini RAG Curator & Semantic Search (optional):**

```sh
cp templates/keys.env.example ~/.config/skill-curator/keys.env
chmod 600 ~/.config/skill-curator/keys.env
# Add one or more comma-separated Google AI Studio API keys, then build the vector index:
skill-sync --reindex-rag
```

<details>
<summary>PATH setup, offline mode, global rule templates, and troubleshooting</summary>

- **`skill-sync: command not found`**: add `~/.local/bin` to your shell profile:
  ```sh
  export PATH="$HOME/.local/bin:$PATH"
  ```
- **Offline / heuristic-only mode**: pass `--no-ai` to `skill-sync` or omit `~/.config/skill-curator/keys.env`. Keyword search (`find-skill <query>`), tree classification (`classify_skills.py`), and manual promotion (`skill-sync --core <name>`) require no network access or API keys.
- **Global agent rules**: copy or merge [templates/global/AGENTS.md](templates/global/AGENTS.md) into `~/.gemini/GEMINI.md`, `~/.codex/AGENTS.md`, and `~/.claude/CLAUDE.md` so every agent enforces zero-slop Git conventions and knows the `find-skill` / `skill-sync` / `agent-onboard` CLIs.
- **Rolling API keys & rate limits**: `curator_engine.py` rotates round-robin across all comma-separated keys in `~/.config/skill-curator/keys.env` (persisting pointer state in `rotator_state.json`), automatically backs off on HTTP `429` TPM limits, and falls back across the Gemini model chain on `503` capacity spikes.

</details>

---

## Features

| Area | Implemented Capabilities |
| --- | --- |
| **Zero-Slop Git Conventions** | Strict ban on AI prefixes (`codex/`, `claude/`, `agy/`, `ai/`), AI commit headers, and `Co-authored-by` bot trailers; enforces `<type>/<kebab-case>` feature branches and Conventional Commits v1.0.0 ([docs/GIT_CONVENTIONS.md](docs/GIT_CONVENTIONS.md)). |
| **3-Tier Skill Architecture** | Separates always-active **Tier 1 Global Core** symlinks (`<= 82` cap for 0% truncation), **Tier 2 Master Catalog & Tree** (`~/.skills-library/`), and **Tier 3 Project-Scoped** `AGENTS.md` registrations ([docs/SKILL_TAXONOMY.md](docs/SKILL_TAXONOMY.md)). |
| **One-Command Sync (`skill-sync`)** | Absorbs newly installed skills from `~/.agents/skills`, `~/.gemini/skills`, `~/.gemini/config/skills`, `~/.codex/skills`, and `~/.claude/skills` (or directly via `--install <git-url>`), removes duplicate copies, rebuilds the 9-branch symlink tree, and deduplicates against native plugins. |
| **Gemini RAG Curator** | Embeds `SKILL.md` in a single pure `gemini-embedding-2` space (768-dim L2-normalized `float32`), retrieves Top-6 nearest active Core skills for overlap detection + Top-3 Tree skills for taxonomy hints, and scores candidates against a 5-dimension rubric with deterministic Python promotion gates. |
| **Hybrid Semantic Navigator (`find-skill`)** | Instant sub-10ms keyword lookup with automatic fallback to `gemini-embedding-2` cosine similarity (`--rag`) for natural-language queries across 2,100+ skills, tagging `CORE` vs `tree` status inline. |
| **Project Onboarding (`agent-onboard`)** | Detects repository manifests (`build.gradle.kts`, `go.mod`, `pyproject.toml`, `package.json`, `vite.config.ts`) and appends stack-matched `Active Project Skills` to `AGENTS.md`. |

---

## Usage

```sh
# Install a skill repo directly from GitHub + auto-curate with Gemini RAG
skill-sync --install https://github.com/user/repo-skill.git

# Absorb skills installed manually (e.g. via `npx skills add`), deduplicate, and curate
skill-sync

# Audit or re-classify existing skills using the 5-dimension rubric
skill-sync --curate <skill-name>           # Preview rubric breakdown & verdict
skill-sync --curate <skill-name> --apply   # Apply Core/Tree promotion or demotion

# Manual Tier 1 Core <-> Tier 2 Tree controls across agy, Codex, and Claude
skill-sync --core <skill-name>
skill-sync --tree <skill-name>
skill-sync --list-core

# Search skills by keyword or natural-language semantic RAG
find-skill compose
find-skill --rag "review ios liquid glass ui and accessibility"

# Auto-register stack-relevant skills inside any repository
agent-onboard
```

<details>
<summary>CLI Flags Reference</summary>

| Command & Flag | Description |
| --- | --- |
| `skill-sync` | Harvest loose/duplicate skills from agent folders into `catalog/`, update incremental RAG embeddings, run Gemini RAG Curator on new skills, and rebuild `tree/` + `SKILLS_INDEX.{md,json}` |
| `skill-sync --install <git-url>` | Shallow-clone a Git repo, extract every `SKILL.md` directory into `catalog/`, and curate each skill with Gemini RAG |
| `skill-sync --install <url> --core` | Force-promote all extracted skills to Tier 1 Core across `agy`, `codex`, and `claude` |
| `skill-sync --install <url> --no-auto-core` | Keep newly installed skills in Tier 2 Tree even if Gemini recommends Core |
| `skill-sync --curate <name...> [--apply]` | Run Gemini RAG Curator on one or more existing skills; add `--apply` to update Core symlinks |
| `skill-sync --fast` | Prefer `gemini-3.5-flash-lite` first (highest RPD tier) for bulk curation |
| `skill-sync --no-ai` | Skip Gemini RAG curation and run offline heuristic classification only |
| `skill-sync --reindex-rag` | Build or incrementally sync `gemini-embedding-2` vectors (`embeddings.npz`) across the entire catalog |
| `skill-sync --core <name...>` / `--tree <name...>` | Manually promote skill(s) to Tier 1 Core or demote them back to Tier 2 Tree |
| `skill-sync --list-core` | Print active Tier 1 Core skill counts and rosters per agent |
| `find-skill [query]` | Show taxonomy summary (no args) or run instant keyword search with automatic RAG fallback |
| `find-skill --rag "<query>"` | Force `gemini-embedding-2` cosine similarity search across all indexed skills |
| `agent-onboard` | Inspect manifests in the current working directory and append matching `Active Project Skills` to `AGENTS.md` |

</details>

<details>
<summary>Taxonomy Branches (9 Domains · 29 Subcategories)</summary>

| Domain | Subcategories |
| --- | --- |
| `01_design_ui_ux` | `design_systems_hig`, `anti_slop_craft`, `animations_visuals`, `frontend_frameworks` |
| `02_mobile` | `android_compose`, `ios_macos`, `flutter_react_native` |
| `03_core_engineering_audit` | `debugging_diagnostics`, `code_review_audit`, `testing_tdd`, `architecture_planning` |
| `04_security_reverse_eng` | `reverse_engineering`, `security_pentesting` |
| `05_backend_systems` | `golang`, `python`, `java_jvm`, `rust_c_cpp`, `nodejs_ts`, `api_protocols` |
| `06_database_data` | `relational_sql`, `nosql_cache`, `data_engineering` |
| `07_devops_cloud_git` | `docker_k8s`, `cloud_infra`, `ci_cd_git_linux` |
| `08_ai_ml_agents` | `vision_audio`, `llm_rag_prompts`, `agents_orchestration` |
| `09_writing_automation_tools` | `writing_docs_id`, `automation_scraping`, `saas_integrations`, `general_tools` |

</details>

---

## Curation Rubric

When evaluating whether a candidate skill belongs in **Tier 1 (Global Core)** or **Tier 2 (Tree Archive)**, `curator_engine.py` uses Gemini `systemInstruction` + structured JSON output (`responseSchema`) followed by deterministic Python promotion gates:

| Dimension | Weight | Evaluation Criteria |
| --- | --- | --- |
| **`depth`** | `0–25` | Concrete SOPs, verification gates, `references/` or scripts vs shallow generic checklists |
| **`stack_fit`** | `0–25` | Alignment with primary daily design, engineering, auditing, and language stacks |
| **`uniqueness`** | `0–25` | Gap-filling value against **active Tier 1 Core and native plugins only** (inactive Tier 2 skills never penalize uniqueness) |
| **`frequency`** | `0–15` | How often the skill should be passively visible at session start vs fetched on demand |
| **`safety_hygiene`** | `0–10` | Trigger discipline and non-intrusiveness (penalizes unsolicited auto-edits such as auto-writing `docs/` every turn) |

**Deterministic Auto-Promotion Gates** (all must pass):
- `total >= 78 / 100`
- `depth >= 15 / 25`, `uniqueness >= 14 / 25`, and `safety_hygiene >= 7 / 10`
- Empty `disqualifier` field (no intrusive default side effects or active plugin duplication)
- Active Core count strictly below `MAX_AUTO_CORE_BUDGET` (`82`) to preserve 0% context-budget truncation

AI category assignments persist in `~/.skills-library/ai_classifications.json` and take precedence over keyword heuristics during every `classify_skills.py` rebuild.

---

## Supported Agents

| Agent | Global Rules Path | Active Tier 1 Skills Path |
| --- | --- | --- |
| **Google Antigravity (`agy`)** | `~/.gemini/GEMINI.md` | `~/.gemini/antigravity-cli/skills/` |
| **OpenAI Codex CLI & Desktop** | `~/.codex/AGENTS.md` + `~/.codex/config.toml` | `~/.codex/skills/` |
| **Anthropic Claude Code** | `~/.claude/CLAUDE.md` | `~/.claude/skills/` |
| **Cursor / Copilot / Others** | Project `AGENTS.md` / `.cursorrules` | Project `AGENTS.md` (`Active Project Skills`) |

---

## Security & Trust Boundary

- **Credential isolation (`0700` dir / `0600` file)**: API keys live strictly in `~/.config/skill-curator/keys.env` outside any git repository. Scripts never print raw API keys to stdout, stderr, or state files, and `.gitignore` excludes all `.env`, `keys.env`, `rotator_state.json`, and local index/vector artifacts.
- **Single-space vector integrity**: `curator_engine.py` locks all embeddings to `gemini-embedding-2` (768-dim) rather than mixing incompatible embedding spaces across fallback models, ensuring valid cosine similarity scores.
- **Non-destructive sync**: `skill-sync` dereferences internal catalog symlinks before cleanup and keeps all skills canonically in `~/.skills-library/catalog/` while preserving agent-specific system entries (`.system`, `synced`).
- **Offline fallback**: Every core workflow (`classify_skills.py`, `find-skill`, `skill-sync --no-ai`, `agent-onboard`) runs locally with zero external calls when no API keys are configured.

---

## Repository Layout

| Layer | Files | Responsibility |
| --- | --- | --- |
| **Installer & Config** | `install.sh`, `.gitignore`, `templates/keys.env.example` | Installs CLIs and engines, initializes `~/.skills-library/` and `~/.config/skill-curator/`, and guards local secrets. |
| **Taxonomy & RAG Engine** | `scripts/classify_skills.py`, `scripts/curator_engine.py` | 9-branch taxonomy builder with AI override support, multi-key rolling Gemini client, `gemini-embedding-2` vector store, and 5-dimension Curator rubric. |
| **CLIs** | `scripts/skill-sync`, `scripts/find-skill`, `scripts/onboard_project.py` | One-command skill harvesting/curation/Core management, hybrid keyword + RAG search, and automatic repository onboarding. |
| **Specs & Templates** | `docs/GIT_CONVENTIONS.md`, `docs/SKILL_TAXONOMY.md`, `templates/global/AGENTS.md`, `templates/project/AGENTS.md` | Zero-slop Git standards, 3-tier architecture documentation, and drop-in global/project rule templates. |

---

## Star History

<a href="https://www.star-history.com/#oktavsm/agent-conventions&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=oktavsm/agent-conventions&type=Date&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=oktavsm/agent-conventions&type=Date" />
    <img alt="agent-conventions GitHub Star History" src="https://api.star-history.com/svg?repos=oktavsm/agent-conventions&type=Date" width="100%" />
  </picture>
</a>

---

## License

Licensed under the [MIT License](LICENSE).
