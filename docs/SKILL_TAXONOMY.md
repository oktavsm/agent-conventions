# 3-Tier Skill Architecture & Taxonomy

## The Problem: The 90% Truncation Trap
When developers collect or install hundreds or thousands of agent skills, agent frameworks (like Claude Code, Codex, Antigravity) enforce a **Context Token Budget**.

When the skill registry exceeds this limit:
- ~140 skills are listed with descriptions.
- The remaining **90%+ of skills are completely truncated** to raw comma-separated names.
- The LLM has zero visibility into their purpose, triggers, or tools.
- Massive prompt bloat causes cognitive dilution and slow turn responses.

## The Solution: 3-Tier Hierarchical Architecture

```text
┌────────────────────────────────────────────────────────┐
│  Tier 1: Global Core (30-40 Universal Skills)          │  <-- 0% truncation, always in prompt
├────────────────────────────────────────────────────────┤
│  Tier 2: The Hierarchical Tree (~2,000+ Skills)        │  <-- Indexed via SKILLS_INDEX.md & find-skill
├────────────────────────────────────────────────────────┤
│  Tier 3: Project-Scoped Skills (Lokal Repo)            │  <-- Auto-provisioned into AGENTS.md
└────────────────────────────────────────────────────────┘
```

### The 9 Branches of the Taxonomy
1. **`01_mobile`**: Android, iOS, Flutter, React Native
2. **`02_ai_ml_agents`**: Vision/Audio, LLM/RAG/Prompts, Multi-Agent Orchestration
3. **`03_security_reverse_eng`**: Reverse Engineering, Pentesting, Security Audits
4. **`04_database_data`**: Relational SQL (Postgres/MySQL), NoSQL/Cache, Data Pipelines
5. **`05_devops_cloud`**: Docker/K8s, Cloud Infra (AWS/GCP/Azure), CI/CD & Linux
6. **`06_frontend_ui`**: React/Next.js, Vue/Svelte, Design Tokens/Tailwind, Animation
7. **`07_backend_systems`**: Go, Python, Java/JVM, Rust/C++, Node/TS, API protocols
8. **`08_core_engineering`**: Debugging, Testing/TDD, Clean Code & Code Review, Planning
9. **`09_automation_tools`**: n8n, Web Scraping, SaaS Integrations, SEO & Marketing

### Information Retrieval Complexity
- **Flat 2,000 skills scan**: $O(N)$ with heavy token penalty.
- **Hierarchical tree traversal**: $O(\log N)$ with sub-10ms CLI lookup and bounded subtree inspection.
