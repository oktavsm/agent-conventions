#!/usr/bin/env python3
"""
classify_skills.py — Taxonomy Engine for AgentConventions.
Parses YAML frontmatter across thousands of skills and generates:
1. Hierarchical symlink tree in ~/.skills-library/tree/
2. Human-readable SKILLS_INDEX.md
3. Programmatic SKILLS_INDEX.json
"""
import os, sys, re, json
from collections import defaultdict

TAXONOMY = [
    ('01_mobile', {
        'android': ['android', 'compose', 'camerax', 'gradle', 'agp', 'display-glasses', 'edge-to-edge'],
        'ios': ['ios', 'swift', 'xcode', 'swiftui', 'tuist', 'apple', 'macho'],
        'flutter_react_native': ['flutter', 'dart', 'react-native', 'expo']
    }),
    ('02_ai_ml_agents', {
        'vision_audio': ['yolo', 'opencv', 'vision', 'audio', 'voice', 'whisper', 'fal-', 'nanobanana'],
        'llm_rag_prompts': ['llm', 'rag', 'embedding', 'vector', 'openai', 'gemini', 'claude', 'prompt', 'transformer', 'deep-research'],
        'agents_orchestration': ['agent', 'crewai', 'autogen', 'langchain', 'langgraph', 'subagent', 'multi-agent', 'dispatcher', 'conductor']
    }),
    ('03_security_reverse_eng', {
        'reverse_engineering': ['reverse', 'ghidra', 'ida', 'radare', 'frida', 'decompil', 'apk-', 'dwarf', 'binary', 'bytecode', 'wasm', 'firmware', 'disassembl', 'cutter', 'rizin'],
        'security_pentesting': ['security', 'pentest', 'vulnerability', 'red-team', 'owasp', 'burp', 'ffuf', 'secret', 'bypass', 'exploit', 'injection', 'xss']
    }),
    ('04_database_data', {
        'relational_sql': ['postgres', 'mysql', 'sqlite', 'drizzle', 'prisma', 'migration', 'database', 'sql', 'neon'],
        'nosql_cache': ['redis', 'mongo', 'nosql', 'upstash'],
        'data_engineering': ['dbt', 'spark', 'data-pipeline', 'warehouse', 'snowflake', 'databricks', 'clickhouse']
    }),
    ('05_devops_cloud', {
        'docker_k8s': ['docker', 'container', 'k8s', 'kubernetes', 'helm', 'istio', 'linkerd', 'gitops'],
        'cloud_infra': ['aws', 'azure', 'gcp', 'terraform', 'cloud-', 'serverless', 'lambda', 'vps'],
        'ci_cd_git': ['git-', 'github', 'gitlab', 'smart-git', 'actions', 'ci', 'linux', 'bash', 'shell', 'nginx', 'deploy']
    }),
    ('06_frontend_ui', {
        'react_nextjs': ['react', 'nextjs', 'next-', 'zustand', 'tanstack', 'shadcn', 'remix', 'formik'],
        'vue_angular_svelte': ['vue', 'angular', 'svelte', 'astro', 'nuxt'],
        'styling_design_tokens': ['tailwind', 'css', 'tokens', 'theme', 'ui-', 'ux-', 'frontend-design', 'a11y', 'accessibility', 'hig-', 'design-', 'industrial-brutalist', 'baseline-ui'],
        'animations_motion': ['animejs', 'animation', 'threejs', 'motion', 'canvas', 'remotion', 'magic-animator']
    }),
    ('07_backend_systems', {
        'golang': ['golang', 'go-', 'go '],
        'python': ['fastapi', 'django', 'python', 'pydantic', 'flask', 'async-python'],
        'java_jvm': ['java', 'spring', 'jvm', 'kotlin-pro', 'scala', 'minecraft'],
        'rust_c_cpp': ['rust', 'c-pro', 'cpp', 'boost', 'bevy'],
        'nodejs_ts': ['node', 'nest', 'express', 'hono', 'bun', 'deno', 'typescript', 'fp-'],
        'api_services': ['graphql', 'grpc', 'rest', 'api-', 'openapi', 'trpc', 'websocket']
    }),
    ('08_core_engineering', {
        'debugging': ['debug', 'diagnos', 'troubleshoot', 'incident', 'error'],
        'testing_tdd': ['test', 'tdd', 'junit', 'pytest', 'cypress', 'e2e', 'webdriver', 'mock'],
        'code_quality_review': ['code-review', 'reviewer', 'clean-code', 'anti-slop', 'antislop', 'audit', 'simplify', 'refactor', 'poka-yoke', 'test-guard'],
        'architecture_planning': ['architect', 'planning', 'c4-', 'domain-driven', 'ddd', 'decision', 'spec-driven', 'writing-plans', 'concise-planning']
    }),
    ('09_automation_tools', {
        'automation_scraping': ['n8n', 'scrape', 'crawler', 'apify', 'playwright', 'puppeteer', 'hasdata', 'firecrawl'],
        'saas_integrations': ['shopify', 'slack', 'notion', 'jira', 'airtable', 'salesforce', 'stripe', 'hubspot', 'odoo', 'bamboohr', 'trello', 'asana', 'intercom', 'zendesk', 'mail', 'telegram', 'discord'],
        'seo_marketing_copy': ['seo', 'copywriting', 'content', 'marketing', 'psycholog', 'social', 'brand', 'sales', 'growth'],
        'productivity_general': []
    })
]

DESC_RE = re.compile(r'^description:\s*(.+)$', re.MULTILINE)

def build_catalog(catalog_dir, output_tree_dir, output_md, output_json):
    skills_info = {}
    tree_mapping = defaultdict(lambda: defaultdict(list))

    print(f"Reading skills from: {catalog_dir}")
    for entry in os.scandir(catalog_dir):
        if not entry.is_dir():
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
                    if desc.startswith('>'):
                        desc = desc.lstrip('> ').strip('\"\' ')
                if not desc:
                    lines = [l.strip() for l in content.split('\n') if l.strip() and not l.startswith('#') and not l.startswith('---')]
                    desc = lines[0] if lines else 'No description available'
        except Exception:
            desc = 'No description available'

        search_text = (name + ' ' + desc).lower()
        assigned = False
        for pcat, subs in TAXONOMY:
            for scat, keywords in subs.items():
                if scat == 'productivity_general':
                    continue
                if any(kw in search_text for kw in keywords):
                    tree_mapping[pcat][scat].append(name)
                    skills_info[name] = {
                        'name': name,
                        'description': desc,
                        'parent_cat': pcat,
                        'sub_cat': scat,
                        'path': f'~/.skills-library/catalog/{name}/SKILL.md'
                    }
                    assigned = True
                    break
            if assigned:
                break

        if not assigned:
            tree_mapping['09_automation_tools']['productivity_general'].append(name)
            skills_info[name] = {
                'name': name,
                'description': desc,
                'parent_cat': '09_automation_tools',
                'sub_cat': 'productivity_general',
                'path': f'~/.skills-library/catalog/{name}/SKILL.md'
            }

    print(f"Total skills classified: {len(skills_info)}")

    # Symlink tree
    os.makedirs(output_tree_dir, exist_ok=True)
    for pcat, subs in tree_mapping.items():
        pcat_dir = os.path.join(output_tree_dir, pcat)
        for scat, slist in subs.items():
            scat_dir = os.path.join(pcat_dir, scat)
            os.makedirs(scat_dir, exist_ok=True)
            for sname in slist:
                link_path = os.path.join(scat_dir, sname)
                target_path = f'../../../catalog/{sname}'
                if os.path.islink(link_path) or os.path.exists(link_path):
                    os.remove(link_path)
                os.symlink(target_path, link_path)

    # JSON index
    with open(output_json, 'w') as f:
        json.dump({
            'total_skills': len(skills_info),
            'taxonomy': {p: {s: len(l) for s, l in subs.items()} for p, subs in tree_mapping.items()},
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
                    clean_desc = s_info['description'].replace('|', '-').replace('\n', ' ')[:100]
                    f.write(f"| `{sname_entry}` | {clean_desc} | `~/.skills-library/catalog/{sname_entry}/SKILL.md` |\n")
                f.write("\n")

if __name__ == '__main__':
    cat = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/.skills-library/catalog')
    tree = sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser('~/.skills-library/tree')
    md = sys.argv[3] if len(sys.argv) > 3 else os.path.expanduser('~/.skills-library/SKILLS_INDEX.md')
    js = sys.argv[4] if len(sys.argv) > 4 else os.path.expanduser('~/.skills-library/SKILLS_INDEX.json')
    build_catalog(cat, tree, md, js)
