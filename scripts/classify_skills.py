#!/usr/bin/env python3
"""
classify_skills.py — Taxonomy Engine for AgentConventions.
Parses YAML frontmatter across thousands of skills and generates:
1. Clean hierarchical symlink tree in ~/.skills-library/tree/
2. Human-readable SKILLS_INDEX.md
3. Programmatic SKILLS_INDEX.json
"""
import os, sys, re, json, shutil
from collections import defaultdict

TAXONOMY = [
    ('01_design_ui_ux', {
        'design_systems_hig': [
            'apple-design', 'design-tokens', 'design-doctrine', 'design-component',
            'design-screen', 'design-code', 'design-review', 'design-qa', 'apply-aesthetic',
            'token-build', 'figma-', 'hig-', 'brandkit', 'styles', 'theme'
        ],
        'anti_slop_craft': [
            'antislop', 'anti-ui-slop', 'impeccable', 'hallmark', 'design-taste',
            'frontend-design', 'ui-skills', 'ux-writing', 'a11y', 'accessibility',
            'appllama', 'mobile-design', 'baseline-ui', 'industrial-brutalist',
            'superior-ui', 'superior-ux', 'superior-responsive'
        ],
        'animations_visuals': [
            'bang-motion', 'diagram-design', 'animejs', 'animation', 'threejs',
            'motion', 'canvas', 'remotion', 'magic-animator', 'data-dashboard'
        ],
        'frontend_frameworks': [
            'react', 'nextjs', 'next-', 'zustand', 'tanstack', 'shadcn', 'remix',
            'vue', 'angular', 'svelte', 'astro', 'nuxt', 'tailwind', 'css'
        ]
    }),
    ('02_mobile', {
        'android_compose': [
            'android', 'compose-', 'kotlin-', 'camerax', 'gradle', 'agp',
            'navigation-3', 'edge-to-edge', 'r8-analyzer', 'perfetto',
            'appfunctions', 'play-billing', 'engage-sdk', 'display-glasses', 'adaptive'
        ],
        'ios_macos': ['ios', 'swift', 'xcode', 'swiftui', 'tuist', 'macho'],
        'flutter_react_native': ['flutter', 'dart', 'react-native', 'expo']
    }),
    ('03_core_engineering_audit', {
        'debugging_diagnostics': [
            'systematic-debugging', 'diagnosing-bugs', 'debug', 'troubleshoot',
            'incident', 'error-diagnostics', 'perfetto-trace'
        ],
        'code_review_audit': [
            'code-review', 'reviewer', 'ponytail', 'clean-code', 'poka-yoke',
            'simplify-code', 'audit', 'refactor', 'codebase-design',
            'improve-codebase-architecture', 'superior-lean', 'superior-comments',
            'superior-logic', 'superior-performance', 'superior-reliability',
            'app-quality-standard'
        ],
        'testing_tdd': [
            'tdd', 'test-driven', 'test-guard', 'testing-setup', 'superior-testing',
            'junit', 'pytest', 'cypress', 'e2e', 'webdriver', 'mock', 'shoehorn'
        ],
        'architecture_planning': [
            'architect', 'planning-with-files', 'writing-plans', 'concise-planning',
            'domain-modeling', 'domain-driven', 'ddd', 'c4-', 'spec-driven',
            'ask-questions', 'grilling', 'grill-me', 'prototype', 'research'
        ]
    }),
    ('04_security_reverse_eng', {
        'reverse_engineering': [
            'reverse-engineer', 'reverse', 'ghidra', 'ida', 'radare', 'frida',
            'decompil', 'apk-', 'dwarf', 'binary', 'bytecode', 'wasm',
            'firmware', 'disassembl', 'cutter', 'rizin'
        ],
        'security_pentesting': [
            'security', 'pentest', 'vulnerability', 'red-team', 'owasp',
            'burp', 'ffuf', 'secret', 'bypass', 'exploit', 'injection', 'xss'
        ]
    }),
    ('05_backend_systems', {
        'golang': ['golang', 'go-concurrency', 'go-in-depth', 'go-rod', 'grpc-golang', 'dbos-golang', 'temporal-golang'],
        'python': ['fastapi', 'django', 'python', 'pydantic', 'flask', 'async-python'],
        'java_jvm': ['java', 'spring', 'jvm', 'scala', 'minecraft'],
        'rust_c_cpp': ['rust', 'c-pro', 'cpp', 'boost', 'bevy'],
        'nodejs_ts': ['node', 'nest', 'express', 'hono', 'bun', 'deno', 'typescript', 'fp-'],
        'api_protocols': ['graphql', 'grpc', 'rest', 'api-', 'openapi', 'trpc', 'websocket']
    }),
    ('06_database_data', {
        'relational_sql': ['postgres', 'mysql', 'sqlite', 'drizzle', 'prisma', 'migration', 'database', 'sql', 'neon'],
        'nosql_cache': ['redis', 'mongo', 'nosql', 'upstash'],
        'data_engineering': ['dbt', 'spark', 'data-pipeline', 'warehouse', 'snowflake', 'databricks', 'clickhouse']
    }),
    ('07_devops_cloud_git', {
        'docker_k8s': ['docker', 'container', 'k8s', 'kubernetes', 'helm', 'istio', 'linkerd', 'gitops'],
        'cloud_infra': ['aws', 'azure', 'gcp', 'terraform', 'cloud-', 'serverless', 'lambda', 'vps'],
        'ci_cd_git_linux': [
            'git-', 'github', 'gitlab', 'smart-git', 'resolving-merge-conflicts',
            'shepherd', 'pr', 'pre-commit', 'actions', 'ci', 'linux', 'bash',
            'shell', 'nginx', 'deploy', 'superior-delivery'
        ]
    }),
    ('08_ai_ml_agents', {
        'vision_audio': ['yolo', 'opencv', 'vision', 'audio', 'voice', 'whisper', 'fal-', 'nanobanana'],
        'llm_rag_prompts': ['llm', 'rag', 'embedding', 'vector', 'openai', 'gemini', 'claude', 'prompt', 'transformer', 'deep-research'],
        'agents_orchestration': [
            'subagent', 'multi-agent', 'delegating-to-agents', 'agent', 'crewai',
            'autogen', 'langchain', 'langgraph', 'dispatcher', 'conductor',
            'writing-for-agents', 'find-skills'
        ]
    }),
    ('09_writing_automation_tools', {
        'writing_docs_id': ['humanizer-indonesia', 'naskah-id', 'copywriting', 'writing-', 'docs', 'seo'],
        'automation_scraping': ['n8n', 'scrape', 'crawler', 'apify', 'playwright', 'puppeteer', 'hasdata', 'firecrawl'],
        'saas_integrations': [
            'shopify', 'slack', 'notion', 'jira', 'airtable', 'salesforce',
            'stripe', 'hubspot', 'odoo', 'bamboohr', 'trello', 'asana',
            'intercom', 'zendesk', 'mail', 'telegram', 'discord', 'gdocs', 'gdrive', 'gsheets'
        ],
        'general_tools': []
    })
]

DESC_RE = re.compile(r'^description:\s*(.+)$', re.MULTILINE)
AI_CLASS_PATH = os.path.expanduser('~/.skills-library/ai_classifications.json')

VALID_CAT_PAIRS = {
    (pcat, scat)
    for pcat, subs in TAXONOMY
    for scat in subs.keys()
}


def load_ai_overrides():
    if os.path.exists(AI_CLASS_PATH):
        try:
            with open(AI_CLASS_PATH, 'r') as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def classify_skill(name, desc, ai_overrides=None):
    if ai_overrides and name in ai_overrides:
        ov = ai_overrides[name]
        pair = (ov.get('parent_cat'), ov.get('sub_cat'))
        if pair in VALID_CAT_PAIRS:
            return pair

    name_l = name.lower()
    desc_l = desc.lower()

    # Pass 1: Match against skill name first (highest precision)
    for pcat, subs in TAXONOMY:
        for scat, keywords in subs.items():
            if not keywords:
                continue
            for kw in keywords:
                if kw == 'pr' and name_l != 'pr':
                    continue
                if kw == 'ci' and not (name_l == 'ci' or name_l.startswith('ci-') or '-ci' in name_l):
                    continue
                if kw in name_l:
                    return pcat, scat

    # Pass 2: Match against description
    for pcat, subs in TAXONOMY:
        for scat, keywords in subs.items():
            if not keywords:
                continue
            for kw in keywords:
                if len(kw) <= 3:
                    continue
                if kw in desc_l:
                    return pcat, scat

    return '09_writing_automation_tools', 'general_tools'

def build_catalog(catalog_dir, output_tree_dir, output_md, output_json):
    skills_info = {}
    tree_mapping = defaultdict(lambda: defaultdict(list))
    ai_overrides = load_ai_overrides()

    print(f"Reading skills from: {catalog_dir} (AI overrides: {len(ai_overrides)})")
    for entry in os.scandir(catalog_dir):
        if not entry.is_dir() or entry.name.startswith('.'):
            continue
        sf = os.path.join(entry.path, 'SKILL.md')
        if not os.path.exists(sf):
            continue

        name = entry.name
        desc = ''
        try:
            with open(sf, 'r', errors='ignore') as f:
                content = f.read(2000)
                m = DESC_RE.search(content)
                if m:
                    desc = m.group(1).strip('\"\' ')
                    if desc.startswith('>') or desc.startswith('|'):
                        # Multi-line YAML block scalar: grab next indented lines
                        after = content[m.end():].split('\n')
                        parts = []
                        for l in after[1:5]:
                            if l.startswith('  ') or l.startswith('\t'):
                                parts.append(l.strip())
                            elif l.strip():
                                break
                        desc = ' '.join(parts) if parts else desc.lstrip('>| ').strip('\"\' ')
                if not desc:
                    lines = [l.strip() for l in content.split('\n') if l.strip() and not l.startswith('#') and not l.startswith('---')]
                    desc = lines[0] if lines else 'No description available'
        except Exception:
            desc = 'No description available'

        pcat, scat = classify_skill(name, desc, ai_overrides=ai_overrides)
        tree_mapping[pcat][scat].append(name)
        skills_info[name] = {
            'name': name,
            'description': desc,
            'parent_cat': pcat,
            'sub_cat': scat,
            'path': f'~/.skills-library/catalog/{name}/SKILL.md'
        }

    print(f"Total skills classified: {len(skills_info)}")

    # Clean rebuild of symlink tree so no stale categories/links remain
    if os.path.exists(output_tree_dir):
        shutil.rmtree(output_tree_dir)
    os.makedirs(output_tree_dir, exist_ok=True)

    for pcat, subs in tree_mapping.items():
        pcat_dir = os.path.join(output_tree_dir, pcat)
        for scat, slist in subs.items():
            scat_dir = os.path.join(pcat_dir, scat)
            os.makedirs(scat_dir, exist_ok=True)
            for sname in slist:
                link_path = os.path.join(scat_dir, sname)
                target_path = f'../../../catalog/{sname}'
                os.symlink(target_path, link_path)

    # JSON index
    with open(output_json, 'w') as f:
        json.dump({
            'total_skills': len(skills_info),
            'taxonomy': {p: {s: len(l) for s, l in subs.items()} for p, subs in sorted(tree_mapping.items())},
            'skills': skills_info
        }, f, indent=2)

    # Markdown index
    with open(output_md, 'w') as f:
        f.write("# Master Skills Taxonomy & Index\n\n")
        f.write(f"Total skills indexed: **{len(skills_info)}**\n\n")
        f.write("## Categories\n\n")
        for pcat in sorted(tree_mapping.keys()):
            pname = pcat.replace('_', ' ').title()
            tot = sum(len(l) for l in tree_mapping[pcat].values())
            f.write(f"- [{pname}](#{pcat}) ({tot} skills)\n")
            for scat, slist in sorted(tree_mapping[pcat].items()):
                sname = scat.replace('_', ' ').title()
                f.write(f"  - [{sname}](#{pcat}_{scat}) ({len(slist)})\n")
        f.write("\n---\n\n")

        for pcat in sorted(tree_mapping.keys()):
            pname = pcat.replace('_', ' ').title()
            f.write(f"<a id=\"{pcat}\"></a>\n# {pname}\n\n")
            for scat in sorted(tree_mapping[pcat].keys()):
                slist = sorted(tree_mapping[pcat][scat])
                sname = scat.replace('_', ' ').title()
                f.write(f"<a id=\"{pcat}_{scat}\"></a>\n## {sname} ({len(slist)} skills)\n\n")
                f.write("| Skill Name | Description | Path |\n")
                f.write("|---|---|---|\n")
                for sname_entry in slist:
                    s_info = skills_info[sname_entry]
                    clean_desc = s_info['description'].replace('|', '-').replace('\n', ' ')[:110]
                    f.write(f"| `{sname_entry}` | {clean_desc} | `~/.skills-library/catalog/{sname_entry}/SKILL.md` |\n")
                f.write("\n")

    print("\nTaxonomy Summary:")
    for pcat in sorted(tree_mapping.keys()):
        tot = sum(len(l) for l in tree_mapping[pcat].values())
        print(f"  {pcat:<30} ({tot} skills)")
        for scat, slist in sorted(tree_mapping[pcat].items()):
            print(f"    - {scat:<28}: {len(slist)}")

if __name__ == '__main__':
    cat = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/.skills-library/catalog')
    tree = sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser('~/.skills-library/tree')
    md = sys.argv[3] if len(sys.argv) > 3 else os.path.expanduser('~/.skills-library/SKILLS_INDEX.md')
    js = sys.argv[4] if len(sys.argv) > 4 else os.path.expanduser('~/.skills-library/SKILLS_INDEX.json')
    build_catalog(cat, tree, md, js)
