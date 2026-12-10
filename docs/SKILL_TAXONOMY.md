# 3-Tier Skill Architecture, Taxonomy & Gemini RAG

## The Problem: The 90% Truncation Trap
When developers collect hundreds or thousands of agent skills, AI coding agents enforce a **Context Token Budget**.

When the active skill directory exceeds that budget:
- Only ~140 skills keep their descriptions.
- The remaining **90%+ of skills are truncated** to raw comma-separated names.
- Duplicate copies scattered across `~/.agents/skills`, `~/.gemini/skills`, `~/.codex/skills`, and `~/.claude/skills` double-count against the budget.

## The Solution: 3-Tier Hierarchical Architecture

```text
┌────────────────────────────────────────────────────────────────┐
│  Tier 1: Global Core (<= 82 Curated Symlinks + Native Plugins) │  0% truncation, active every session
├────────────────────────────────────────────────────────────────┤
│  Tier 2: Master Catalog & Tree (~2,100+ Real Folders)          │  9 branches + Gemini Embedding 2 RAG
├────────────────────────────────────────────────────────────────┤
│  Tier 3: Project-Scoped Skills (Repository AGENTS.md)          │  Auto-provisioned via agent-onboard
└────────────────────────────────────────────────────────────────┘
```

### The 9 Taxonomy Branches
1. **`01_design_ui_ux`**: `design_systems_hig`, `anti_slop_craft`, `animations_visuals`, `frontend_frameworks`
2. **`02_mobile`**: `android_compose`, `ios_macos`, `flutter_react_native`
3. **`03_core_engineering_audit`**: `debugging_diagnostics`, `code_review_audit`, `testing_tdd`, `architecture_planning`
4. **`04_security_reverse_eng`**: `reverse_engineering`, `security_pentesting`
5. **`05_backend_systems`**: `golang`, `python`, `java_jvm`, `rust_c_cpp`, `nodejs_ts`, `api_protocols`
6. **`06_database_data`**: `relational_sql`, `nosql_cache`, `data_engineering`
7. **`07_devops_cloud_git`**: `docker_k8s`, `cloud_infra`, `ci_cd_git_linux`
8. **`08_ai_ml_agents`**: `vision_audio`, `llm_rag_prompts`, `agents_orchestration`
9. **`09_writing_automation_tools`**: `writing_docs_id`, `automation_scraping`, `saas_integrations`, `general_tools`

## Gemini RAG Curator & Semantic Search

### Vector Store (`~/.skills-library/embeddings.npz`)
- Uses a single consistent embedding space (`gemini-embedding-2`, 768 dimensions, L2-normalized `float32`).
- Incremental hashing (`embeddings_meta.json`): rebuilding only embeds newly added or changed `SKILL.md` files.
- Cosine similarity over 2,100+ skills runs locally via NumPy in under 2 ms.

### Automated Curation Pipeline (`curator_engine.py`)
1. **RAG Retrieval**: Embeds the candidate skill and retrieves:
   - Top-6 nearest **active Tier 1 Core** skills (for overlap detection).
   - Top-3 nearest **inactive Tier 2 Tree** skills (for taxonomy placement hints only — never penalizing uniqueness).
2. **Structured LLM Evaluation**: Sends the framework doctrine via `systemInstruction` and enforces a strict JSON schema with a 5-dimension rubric (`depth` 0–25, `stack_fit` 0–25, `uniqueness` 0–25, `frequency` 0–15, `safety_hygiene` 0–10).
3. **Deterministic Promotion Gates**: Enforced in Python (`total >= 78`, `depth >= 15`, `uniqueness >= 14`, `safety_hygiene >= 7`, no hard disqualifier, Core count `< 82`).
4. **Persistent Overrides**: Saves AI-assigned categories to `~/.skills-library/ai_classifications.json`, which `classify_skills.py` prioritizes ahead of keyword heuristics.
5. **Multi-Key Rolling Rotation**: Reads comma-separated API keys from `~/.config/skill-curator/keys.env` (`chmod 600`) with persistent round-robin state and automatic `429`/`503` backoff + model fallback.
