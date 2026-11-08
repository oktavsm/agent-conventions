# AgentConventions

> **The Opinionated Engineering Framework for AI Coding Agents**  
> Enforce zero-slop Git conventions, eliminate context-budget truncation via 3-Tier Skill Architecture, and auto-provision project capabilities across **Codex**, **Claude Code**, and **Antigravity**.

---

## 🎯 The Problems It Solves

### 1. The "AI Git Slop" Problem
AI coding agents often contaminate git histories with artificial markers:
- ❌ Branch names like `codex/feature-xyz` or `claude/fix-auth`
- ❌ Commits with AI watermarks: `[Codex] update...` or `Co-authored-by: Codex <...>`
- ❌ Non-conventional commit logs and machine-generated disclaimers

### 2. The "90% Skill Truncation Trap"
Developers collect 1,000–2,000+ skills from community packs. However, AI agents enforce **Context Token Budgets**:
- Over 90% of your installed skills get **their descriptions completely stripped** into raw comma-separated lists.
- The LLM has zero visibility into what they do, when to trigger them, or their tools.
- Turn responses slow down and context windows suffer from heavy prompt bloat.

---

## 🏛️ Architecture: The 3 Core Pillars

```mermaid
flowchart TD
    subgraph P1 ["Pillar 1: Zero-Slop Git Conventions"]
        G1["Strict Ban on AI Identifiers (codex/, claude/, agy/)"]
        G2["Feature Branches: feat/, fix/, refactor/, chore/"]
        G3["Conventional Commits v1.0.0 (Imperative, No AI Trailers)"]
    end

    subgraph P2 ["Pillar 2: 3-Tier Skill Architecture"]
        T1["Tier 1: Global Core (30-40 Skills)<br/>100% visible in context, 0% truncation"]
        T2["Tier 2: Hierarchical Tree Catalog (~2,000+ Skills)<br/>Indexed in SKILLS_INDEX.md + sub-10ms CLI Navigator"]
        T3["Tier 3: Project-Scoped Skills<br/>Linked directly into repository AGENTS.md"]
    end

    subgraph P3 ["Pillar 3: Project Skill Onboarding"]
        O1["Auto-detect Stack (build.gradle.kts, go.mod, package.json)"]
        O2["Map 3-6 Best Domain Skills"]
        O3["Proactive Execution: Agent MUST read SKILL.md before coding"]
    end

    P2 --> P3
```

---

## 🚀 Quick Start

### Installation

Clone and run the automated installer:

```bash
git clone https://github.com/oktavsm/agent-conventions.git
cd agent-conventions
./install.sh
```

The installer:
1. Initializes `~/.skills-library/` with the 9-domain taxonomy.
2. Generates `SKILLS_INDEX.md` and `SKILLS_INDEX.json`.
3. Installs `find-skill` and `agent-onboard` into `~/.local/bin/`.
4. Configures Tier 1 Core Skills into Antigravity, Claude Code, and Codex.

---

## 🛠️ Tools Included

### 1. `find-skill` — Instant Taxonomy Navigator
Search across 2,000+ skills in milliseconds:

```bash
# Explore the 9 hierarchical categories:
find-skill

# Search skills by keyword:
find-skill compose
find-skill golang
find-skill docker
find-skill yolo
```

### 2. `agent-onboard` — Repo Skill Provisioner
Run inside any project to automatically detect its tech stack and document the matching active skills in `AGENTS.md`:

```bash
cd /path/to/my-project
agent-onboard
```

Output example:
```text
Auditing project stack in: /home/oktaavsm/Code/github.com/waste-not-app/wastenot-android
Detected stack(s): Android (Kotlin & Jetpack Compose)

Recommended Active Project Skills:
  • android-dev                     — Android production architecture & guidelines
  • android-jetpack-compose-expert  — Modern declarative UI with Compose & M3
  • kotlin-coroutines-expert        — Structured concurrency, Flow, and ViewModel state
  • mobile-design                   — Mobile touch targets, ergonomics & layout reflow
  • systematic-debugging            — Root-cause analysis before code fixes

[OK] Appended Active Project Skills to AGENTS.md
```

---

## 📋 The Rules Specification

### Git Branch & Commit Hygiene
All agents follow standard human software engineering protocols:
- **Branches**: `<type>/<kebab-case-short-description>` (e.g., `feat/auth-flow`, `fix/token-race`).
- **Commits**: `<type>(<optional-scope>): <imperative summary>` (e.g., `feat(android): integrate AI waste scanning bottom sheet`).
- **Forbidden**: No `codex/` or `claude/` branch prefixes; no `Co-authored-by: AI` trailers.

### Proactive Skill Triggering
Agents do not code blindly. Global rules require:
- **Bugs/Incidents**: Agent must consult `systematic-debugging` before editing code.
- **UI & Components**: Agent must consult `antislop` and `ui-skills` (strict zero-emoji and token architecture).
- **Architecture & Refactoring**: Agent must consult `tdd-workflow` and `clean-code`.

---

## 🤝 Supported AI Agents
- **Google Antigravity (agy)** (`~/.gemini/GEMINI.md`)
- **OpenAI Codex CLI & Desktop** (`~/.codex/AGENTS.md`)
- **Anthropic Claude Code** (`~/.claude/CLAUDE.md`)
- **Cursor & Copilot** (`AGENTS.md` and `.cursorrules`)

---

## 📄 License
[MIT](LICENSE) © 2026 oktavsm
