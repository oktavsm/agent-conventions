#!/usr/bin/env python3
"""
onboard_project.py — Automatic Skill Provisioning for Repositories.
Detects project stack (Android, Go, Python, React, etc.) and injects
the appropriate Active Project Skills into AGENTS.md / CLAUDE.md.
"""
import os, sys, glob

STACK_RULES = [
    {
        'name': 'Android (Kotlin & Jetpack Compose)',
        'markers': ['build.gradle.kts', 'app/build.gradle.kts', 'app/src/main/AndroidManifest.xml'],
        'skills': [
            ('android-dev', 'Android production architecture & guidelines'),
            ('android-jetpack-compose-expert', 'Modern declarative UI with Compose & M3'),
            ('kotlin-coroutines-expert', 'Structured concurrency, Flow, and ViewModel state'),
            ('mobile-design', 'Mobile touch targets, ergonomics & layout reflow'),
            ('systematic-debugging', 'Root-cause analysis before code fixes')
        ]
    },
    {
        'name': 'Go Backend (REST / gRPC)',
        'markers': ['go.mod'],
        'skills': [
            ('golang-pro', 'Modern Go 1.21+ patterns, microservices & performance'),
            ('go-concurrency-patterns', 'Goroutines, channels, mutexes & worker pools'),
            ('api-design-principles', 'RESTful API contracts & standard error envelopes'),
            ('postgres-best-practices', 'PostgreSQL indexing, connection pooling & schema'),
            ('docker-expert', 'Containerization, health checks & multi-stage builds'),
            ('systematic-debugging', 'Root-cause analysis before code fixes')
        ]
    },
    {
        'name': 'Python AI & Backend',
        'markers': ['pyproject.toml', 'requirements.txt', 'Pipfile'],
        'skills': [
            ('python-pro', 'Modern Python 3.12+, async & typing standards'),
            ('fastapi-pro', 'FastAPI, Pydantic V2 & async microservices'),
            ('rag-engineer', 'Retrieval-Augmented Generation, chunking & vector DBs'),
            ('llm-structured-output', 'Reliable JSON schema & tool responses from LLMs'),
            ('systematic-debugging', 'Root-cause analysis before code fixes')
        ]
    },
    {
        'name': 'Frontend Web (React / Next.js / Vite)',
        'markers': ['package.json', 'vite.config.ts', 'next.config.js'],
        'skills': [
            ('react-patterns', 'Modern React composition, hooks & performance'),
            ('tailwind-patterns', 'Tailwind CSS token architecture & container queries'),
            ('ui-skills', 'Accessible, zero-emoji, clean design systems'),
            ('antislop', 'Anti-slop coding and UI hygiene filter'),
            ('systematic-debugging', 'Root-cause analysis before code fixes')
        ]
    }
]

def detect_stack(cwd):
    detected = []
    for stack in STACK_RULES:
        for m in stack['markers']:
            if os.path.exists(os.path.join(cwd, m)) or glob.glob(os.path.join(cwd, m)):
                detected.append(stack)
                break
    return detected

def main():
    cwd = os.getcwd()
    print(f"Auditing project stack in: {cwd}")
    
    stacks = detect_stack(cwd)
    if not stacks:
        print("No specific framework stack detected. Using general Clean Code & TDD profile.")
        selected_skills = [
            ('systematic-debugging', 'Root-cause analysis before code fixes'),
            ('clean-code', 'Clean Code and SOLID principles'),
            ('tdd-workflow', 'Test-Driven Development RED-GREEN-REFACTOR'),
            ('code-reviewer', 'Pre-completion code quality review')
        ]
    else:
        print(f"Detected stack(s): {', '.join(s['name'] for s in stacks)}")
        selected_skills = []
        seen = set()
        for s in stacks:
            for sk, desc in s['skills']:
                if sk not in seen:
                    selected_skills.append((sk, desc))
                    seen.add(sk)

    print("\nRecommended Active Project Skills:")
    for sk, desc in selected_skills:
        print(f"  • {sk:<32} — {desc}")

    # Generate snippet
    snippet = "\n\n## Active Project Skills (Mandatory for AI Agents)\n"
    for sk, desc in selected_skills:
        snippet += f"- **{sk}**: `~/.skills-library/catalog/{sk}/SKILL.md` ({desc})\n"

    agents_md = os.path.join(cwd, 'AGENTS.md')
    if os.path.exists(agents_md):
        with open(agents_md, 'r') as f:
            content = f.read()
        if 'Active Project Skills' not in content:
            with open(agents_md, 'a') as f:
                f.write(snippet)
            print(f"\n[OK] Appended Active Project Skills to {agents_md}")
        else:
            print(f"\n[INFO] {agents_md} already has Active Project Skills section.")
    else:
        with open(agents_md, 'w') as f:
            f.write(f"# Project Guidelines\n{snippet}")
        print(f"\n[OK] Created {agents_md} with Active Project Skills.")

if __name__ == '__main__':
    main()
