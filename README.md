# AgentConventions

> **The Opinionated Engineering Framework for AI Coding Agents**  
> Enforce zero-slop Git conventions, eliminate context-budget truncation via a 3-Tier Skill Architecture, and automate skill curation & semantic search with a Gemini RAG engine across **Codex**, **Claude Code**, and **Antigravity**.

---

## The Problems It Solves

### 1. AI Git Slop
AI coding agents frequently contaminate git histories with artificial markers:
- Branch names like `codex/feature-xyz` or `claude/fix-auth`
- Commits with AI watermarks: `[Codex] update...` or `Co-authored-by: Codex <...>`
- Non-conventional commit logs and machine-generated disclaimers

### 2. The 90% Skill Truncation Trap
Developers collect 1,000–2,000+ skills from community packs, but AI agents enforce strict **Context Token Budgets**:
- Over 90% of installed skills have their descriptions stripped into raw comma-separated lists.
- The LLM has zero visibility into what those skills do or when to invoke them.
- Duplicate copies scattered across `~/.agents/skills`, `~/.gemini/skills`, `~/.codex/skills`, and `~/.claude/skills` silently consume context budget.

---

## Architecture: 3 Core Pillars + Gemini RAG Curator

```mermaid
flowchart TD
    subgraph P1 ["Pillar 1: Zero-Slop Git Conventions"]
        G1["Strict Ban on AI Identifiers (codex/, claude/, agy/)"]
        G2["Feature Branches: feat/, fix/, refactor/, chore/"]
        G3["Conventional Commits v1.0.0 (Imperative, No AI Trailers)"]
    end

    subgraph P2 ["Pillar 2: 3-Tier Skill Architecture"]
        T1["Tier 1: Global Core (<= 82 Skills)<br/>100% visible in context, 0% truncation"]
        T2["Tier 2: Hierarchical Tree Catalog (~2,100+ Skills)<br/>9 branches + Gemini Embedding 2 Vector Store"]
        T3["Tier 3: Project-Scoped Skills<br/>Linked into repository AGENTS.md via agent-onboard"]
    end

    subgraph P3 ["Pillar 3: Gemini RAG Curator (skill-sync)"]
        C1["Harvest new skills from agent folders or Git URL"]
        C2["Incremental Embed (gemini-embedding-2) + Top-K RAG Retrieval"]
        C3["5-Dimension Rubric (0-100) + Deterministic Promotion Gates"]
    end

    C1 --> C2 --> C3
    C3 -->|Score >= 78 & passes all gates| T1
    C3 -->|Overlap / niche / intrusive| T2
    T2 --> T3
```

---

## Quick Start

### 1. Install the Framework

```bash
git clone https://github.com/oktavsm/agent-conventions.git
cd agent-conventions
./install.sh
```

The installer:
1. Initializes `~/.skills-library/` (`catalog/`, `tree/`, `classify_skills.py`, `curator_engine.py`).
2. Installs `find-skill`, `skill-sync`, and `agent-onboard` into `~/.local/bin/`.
3. Builds `SKILLS_INDEX.md` and `SKILLS_INDEX.json` across the 9-branch taxonomy.

### 2. Enable Gemini RAG Curator & Semantic Search (Optional)

Requires `numpy` and one or more Google AI Studio API keys (supports automatic multi-key rolling rotation and `429`/`503` failover):

```bash
cp templates/keys.env.example ~/.config/skill-curator/keys.env
chmod 600 ~/.config/skill-curator/keys.env
# Edit ~/.config/skill-curator/keys.env and add your comma-separated API key(s)

# Build the pure gemini-embedding-2 vector index across your catalog:
skill-sync --reindex-rag
```

---

## CLI Tools Included

### 1. `skill-sync` — Auto-Sync & Gemini RAG Curator
Install skills cleanly from GitHub or absorb newly installed skills from any agent folder in one command:

```bash
# Install directly from GitHub, classify into tree, and auto-promote if Core-worthy:
skill-sync --install https://github.com/user/repo-skill.git

# After installing manually or via `npx skills add ...`:
skill-sync

# Audit/re-evaluate existing skills with Gemini RAG Curator:
skill-sync --curate <skill-name>          # Preview 5-dimension rubric & verdict
skill-sync --curate <skill-name> --apply  # Apply Tier 1 Core / Tier 2 Tree decision

# Manual overrides & inspection:
skill-sync --core <skill-name>            # Force promote to Tier 1 Core (agy, codex, claude)
skill-sync --tree <skill-name>            # Demote to Tier 2 Tree only
skill-sync --list-core                    # Inspect active Tier 1 Core skills
skill-sync --reindex-rag                  # Incrementally update RAG vector embeddings
```

#### How the Automated Core Promotion Gate Works
Every candidate skill is evaluated via RAG retrieval (Top-6 nearest **active Tier 1 Core** skills for overlap check + Top-3 **Tier 2 Tree** skills for taxonomy placement hint) and scored across 5 dimensions (0–100):
- **`depth` (0–25)**: Concrete SOPs, reference depth, verification gates vs shallow checklists.
- **`stack_fit` (0–25)**: Alignment with daily engineering, design, and audit workflows.
- **`uniqueness` (0–25)**: Non-overlap against **active Tier 1 Core and native plugins only** (inactive Tier 2 archive skills never penalize uniqueness).
- **`frequency` (0–15)**: How frequently the skill should be passively visible every session.
- **`safety_hygiene` (0–10)**: Non-intrusive trigger discipline (rejects unsolicited auto-writes).

A skill auto-promotes to **Tier 1 Core** only when it passes **all deterministic gates**: `total >= 78`, `depth >= 15`, `uniqueness >= 14`, `safety_hygiene >= 7`, zero hard disqualifiers, and Core count below the context safety cap (`82`).

### 2. `find-skill` — Hybrid Keyword + Semantic RAG Navigator

```bash
# Browse the 9 hierarchical categories:
find-skill

# Fast keyword search (<10ms, zero API calls):
find-skill compose

# Natural-language semantic RAG search (Gemini Embedding 2):
find-skill --rag "review ios liquid glass ui and accessibility"
```

### 3. `agent-onboard` — Repository Skill Provisioner
Run once inside any repository to auto-detect its stack and append matching `Active Project Skills` to `AGENTS.md`:

```bash
cd /path/to/my-project
agent-onboard
```

---

## Documentation
- [Git Conventions Specification](docs/GIT_CONVENTIONS.md)
- [3-Tier Skill Taxonomy & RAG Architecture](docs/SKILL_TAXONOMY.md)
- [Global Agent Template](templates/global/AGENTS.md)
- [Project Template](templates/project/AGENTS.md)

## Supported AI Agents
- **Google Antigravity (`agy`)** (`~/.gemini/GEMINI.md`)
- **OpenAI Codex CLI & Desktop** (`~/.codex/AGENTS.md`, `~/.codex/config.toml`)
- **Anthropic Claude Code** (`~/.claude/CLAUDE.md`)
- **Cursor & Copilot** (`AGENTS.md` / `.cursorrules`)

---

## License
[MIT](LICENSE) © 2026 oktavsm
