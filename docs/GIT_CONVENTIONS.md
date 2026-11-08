# Git Conventions Specification

## Motivation
AI coding agents (Codex, Claude Code, Antigravity) frequently pollute repository history by introducing machine identifiers:
- Branch names like `codex/android-ai-integration` or `claude/fix-auth`
- Commit trailers like `Co-authored-by: Codex <codex@openai.com>`
- Commit headers like `[Codex] Fix database deadlock`

This specification standardizes git interactions across all agents so that all generated branches, commits, and pull requests look 100% human-crafted and production-grade.

## Specification

### 1. Zero AI Identifiers Policy
Agents MUST NOT output or write any agent name (`codex`, `claude`, `agy`, `antigravity`, `ai`, `bot`, `agent`, `copilot`, `gemini`) in:
1. Branch names
2. Commit messages (subject, body, or footer)
3. Pull request titles and bodies
4. Code comments (unless discussing actual business domain AI algorithms)

### 2. Feature Branch Standard
```text
<type>/<kebab-case-short-description>
```
Or when linked to an issue tracking ID:
```text
<type>/<issue-number>-<kebab-case-description>
```

#### Allowed Types:
- `feat/`: New feature or user capability
- `fix/`: Bug fix or defect remediation
- `refactor/`: Restructuring without changing behavior
- `chore/`: Dependency updates, configs, build scripts
- `docs/`: Documentation additions or revisions
- `test/`: Adding or modifying tests
- `perf/`: Performance enhancements
- `ci/`: CI/CD pipeline adjustments

### 3. Conventional Commits v1.0.0
```text
<type>(<optional-scope>): <imperative description>

[optional body explaining motivation and technical context]

[optional footer e.g., Closes #123]
```

- Mood: Imperative present tense (`add`, `fix`, `update`, `refactor`).
- Casing: Lowercase after colon (`:`).
- Punctuation: No period at end of subject line.
- Length: Max 72 characters for subject line.
