#!/usr/bin/env python3
"""
curator_engine.py — Gemini RAG & Rolling-Key LLM Curator for the 3-Tier Skill Framework.

Features:
- Rolling API key rotation across multiple Google AI Studio keys (~/.config/skill-curator/keys.env)
  with automatic 429/503 failover and multi-model fallback chain.
- Incremental pure Gemini Embedding 2 vector store (~/.skills-library/embeddings.npz) for 2,100+ skills.
- Real RAG retrieval: retrieves Top-K semantically closest ACTIVE Tier 1 Core skills (overlap check)
  and Top-K INACTIVE Tier 2 Tree skills (taxonomy placement hint only).
- Structured Gemini systemInstruction + 5-dimension weighted rubric (0-100) + hard promotion gates.
"""
import hashlib
import json
import os
import time
import urllib.error
import urllib.request

import numpy as np

HOME = os.path.expanduser('~')
LIB_DIR = os.path.join(HOME, '.skills-library')
CATALOG_DIR = os.path.join(LIB_DIR, 'catalog')
INDEX_JSON = os.path.join(LIB_DIR, 'SKILLS_INDEX.json')
AI_CLASS_JSON = os.path.join(LIB_DIR, 'ai_classifications.json')
EMB_NPZ = os.path.join(LIB_DIR, 'embeddings.npz')
EMB_META = os.path.join(LIB_DIR, 'embeddings_meta.json')

KEYS_FILE = os.path.join(HOME, '.config/skill-curator/keys.env')
ROTATOR_STATE = os.path.join(HOME, '.config/skill-curator/rotator_state.json')

# Single consistent embedding space (never mix different embedding models)
EMBED_MODELS = ['gemini-embedding-2']
EMBED_DIM = 768

CURATE_MODELS_DEEP = [
    'gemini-3.6-flash',
    'gemini-3.5-flash-lite',
    'gemini-3.8-flash',
    'gemini-4-hydrogen',
    'gemini-3.1-flash-lite',
    'gemini-2.5-flash-lite',
]
CURATE_MODELS_FAST = [
    'gemini-3.5-flash-lite',
    'gemini-3.6-flash',
    'gemini-3.1-flash-lite',
    'gemini-2.5-flash-lite',
]

# Deterministic Tier 1 Core promotion thresholds
CORE_MIN_TOTAL = 78       # out of 100
CORE_MIN_DEPTH = 15       # out of 25
CORE_MIN_UNIQUENESS = 14  # out of 25
CORE_MIN_SAFETY = 7       # out of 10
MAX_AUTO_CORE_BUDGET = 82

VALID_TAXONOMY = {
    '01_design_ui_ux': [
        'design_systems_hig',
        'anti_slop_craft',
        'animations_visuals',
        'frontend_frameworks',
    ],
    '02_mobile': [
        'android_compose',
        'ios_macos',
        'flutter_react_native',
    ],
    '03_core_engineering_audit': [
        'debugging_diagnostics',
        'code_review_audit',
        'testing_tdd',
        'architecture_planning',
    ],
    '04_security_reverse_eng': [
        'reverse_engineering',
        'security_pentesting',
    ],
    '05_backend_systems': [
        'golang',
        'python',
        'java_jvm',
        'rust_c_cpp',
        'nodejs_ts',
        'api_protocols',
    ],
    '06_database_data': [
        'relational_sql',
        'nosql_cache',
        'data_engineering',
    ],
    '07_devops_cloud_git': [
        'docker_k8s',
        'cloud_infra',
        'ci_cd_git_linux',
    ],
    '08_ai_ml_agents': [
        'vision_audio',
        'llm_rag_prompts',
        'agents_orchestration',
    ],
    '09_writing_automation_tools': [
        'writing_docs_id',
        'automation_scraping',
        'saas_integrations',
        'general_tools',
    ],
}

TAXONOMY_TEXT = "\n".join(
    f"- `{p}`: {', '.join(subs)}" for p, subs in VALID_TAXONOMY.items()
)

CURATOR_SYSTEM_INSTRUCTION = f"""You are the Principal Skill Curator for a unified 3-Tier AI Agent Skill Framework shared across Antigravity (agy), Codex, and Claude Code.

Your job is twofold:
1. Classify every skill into the single most accurate `(parent_cat, sub_cat)` in our 9-branch taxonomy.
2. Decide objectively whether the skill earns a scarce slot in **Tier 1 (Global Core)** or belongs in **Tier 2 (Tree Archive)**.

## 1. Architecture & Context Budget
- **Tier 1 (Global Core)**: Always loaded in every new session across agy, Codex, and Claude Code. Hard safety budget is <= {MAX_AUTO_CORE_BUDGET} skills (alongside ~52 native plugin skills, keeping total < ~140 so 0% of descriptions get truncated).
- **Tier 2 (Tree Archive)**: Stored in `~/.skills-library/catalog/` and indexed by `find-skill --rag` + `SKILLS_INDEX.md`. Zero token cost when idle; pulled on demand.
- **Active Native Plugins (ALREADY ALWAYS ACTIVE — count as Tier 1 overlap!)**:
  - `antislop` suite: `antislop`, `antislop-pixel`, `antislop-ui`, `antislop-human`, `antislop-layoutmobile`, `antislop-copywriting`, `antislop-code`
  - `ux-ui-agent-skills` suite: `design-doctrine`, `design-screen`, `design-component`, `design-code`, `design-tokens`, `design-review`, `design-qa`, `a11y-audit`, `apply-aesthetic`, `data-dashboard`, `ux-writing`, `performance`, `token-build`, `figma-integration`
  - `ponytail` suite: `ponytail`, `ponytail-audit`, `ponytail-review`, `ponytail-debt`
  - `android-cli-plugin`: `android-cli`, `compose-preview`, `device-hub`
  - `figma` suite (18 skills), `gdrive`/`gdocs`/`gsheets`

## 2. User Priority Profile
- **Primary daily domains (high fit)**:
  - High-craft UI/Visual Design (Apple HIG / Liquid Glass, Anti-Slop, pixel-accurate UI, mobile & web design systems, motion/diagrams)
  - Technical Engineering & Auditing (debugging, architecture, TDD, code review, API security, reliability/SRE, CI/CD delivery, performance profiling, reverse engineering)
  - Core dev stacks: Android (Kotlin, Jetpack Compose, CameraX), Go Backend + PostgreSQL, Python AI (YOLO, Gemini, FastAPI, RAG), React/TypeScript/Tailwind, Linux/Docker/Bash, Indonesian academic/natural writing.
- **Low fit (belongs in Tier 2 Tree)**: Single-vendor enterprise SaaS/cloud SDKs (Salesforce, Shopify, Azure C#, Odoo, HubSpot, etc.), niche hobbies, generic beginner checklists.

## 3. Strict 5-Dimension Scoring Rubric (Total 0-100)
Evaluate strictly and honestly based on actual evidence from `SKILL.md` and file inventory:
1. **`depth` (0-25)**: Concrete protocols, verification gates, structured references/scripts, edge-case precision.
   - 20-25: Deep multi-file guide or dense actionable SOP with clear verification/decision gates.
   - 12-19: Solid practical guidance with specific non-obvious rules.
   - 0-11: Generic 1-page checklist, vague advice, or thin prompt wrapper.
2. **`stack_fit` (0-25)**: Alignment with the User Priority Profile above.
   - 20-25: Directly strengthens primary daily design, engineering, audit, or core stack workflows.
   - 11-19: Useful cross-cutting skill used occasionally.
   - 0-10: Outside primary stack or very niche.
3. **`uniqueness` (0-25)**: Non-overlap against **ACTIVE Tier 1 Core skills and Active Native Plugins ONLY**.
   - **CRITICAL RULE**: Inactive **Tier 2 Tree** skills NEVER penalize `uniqueness`! Never reject a strong unified skill for Core just because similar inactive skills sit in Tier 2 Tree.
   - 20-25: Fills a genuine gap not covered by active Tier 1 Core or Native Plugins.
   - 14-19: Complementary specialty angle with low overlap against active Tier 1/Plugins.
   - 0-13: Heavily duplicates existing active Tier 1 Core or Native Plugin skills.
4. **`frequency` (0-15)**: How frequently the skill should be passively visible at session start.
   - 11-15: Needed across regular weekly tasks.
   - 6-10: Periodic / milestone tasks.
   - 0-5: Rare / one-off lookup (better fetched via `find-skill --rag`).
5. **`safety_hygiene` (0-10)**: Trigger discipline & non-intrusiveness.
   - 8-10: Clean scope, explicit non-goals, zero unsolicited side effects.
   - 4-7: Slightly broad trigger but safe.
   - 0-3: Intrusive default behavior (e.g., auto-creates/edits files like `docs/` on every turn unless user opts out, conflicts with git/anti-slop rules, or hijacks unrelated prompts).

## 4. Promotion Rules & Hard Disqualifiers
- Set `tier = "core"` ONLY if:
  - `total >= {CORE_MIN_TOTAL}` AND `depth >= {CORE_MIN_DEPTH}` AND `uniqueness >= {CORE_MIN_UNIQUENESS}` AND `safety_hygiene >= {CORE_MIN_SAFETY}`,
  - AND there is NO hard disqualifier (intrusive auto-write behavior, shallow generic checklist, or heavy duplication of an active Tier 1 Core / Native Plugin skill).
- If a candidate is dramatically superior to an active Tier 1 Core skill and should replace it, name that active Core skill in `replaces_core`.
- Only list **ACTIVE Tier 1 Core skills or Active Native Plugins** in `overlap_with` (leave empty if none).

## 5. Exact Valid Taxonomy Branches
{TAXONOMY_TEXT}

Respond strictly in valid JSON matching the schema. Write `summary` and `reason` in concise, sharp Indonesian.
"""


class KeyRotator:
    def __init__(self, keys_file=KEYS_FILE):
        self.keys = self._load_keys(keys_file)
        if not self.keys:
            raise RuntimeError(f'No GEMINI_API_KEYS found in {keys_file}')
        self.idx = self._load_idx() % len(self.keys)

    @staticmethod
    def _load_keys(path):
        if not os.path.exists(path):
            return []
        with open(path, 'r') as f:
            for line in f:
                line = line.strip()
                if line.startswith('GEMINI_API_KEYS='):
                    val = line.split('=', 1)[1].strip().strip('"\'')
                    return [k.strip() for k in val.split(',') if k.strip()]
        return []

    def _load_idx(self):
        try:
            with open(ROTATOR_STATE, 'r') as f:
                return int(json.load(f).get('idx', 0))
        except Exception:
            return 0

    def _save_idx(self):
        try:
            os.makedirs(os.path.dirname(ROTATOR_STATE), exist_ok=True)
            with open(ROTATOR_STATE, 'w') as f:
                json.dump({'idx': self.idx}, f)
            os.chmod(ROTATOR_STATE, 0o600)
        except Exception:
            pass

    def next_key(self):
        k = self.keys[self.idx % len(self.keys)]
        self.idx = (self.idx + 1) % len(self.keys)
        self._save_idx()
        return k

    def request_json(self, models, endpoint_suffix, payload_fn, timeout=40, max_rounds=3):
        """Try models in order; roll through all keys on 429/503 with backoff."""
        last_err = None
        for model in models:
            for rnd in range(max_rounds):
                rate_limited = 0
                for _ in range(len(self.keys)):
                    key = self.next_key()
                    url = (
                        f'https://generativelanguage.googleapis.com/v1beta/models/'
                        f'{model}:{endpoint_suffix}?key={key}'
                    )
                    payload = payload_fn(model)
                    req = urllib.request.Request(
                        url,
                        data=json.dumps(payload).encode('utf-8'),
                        headers={'Content-Type': 'application/json'},
                    )
                    try:
                        with urllib.request.urlopen(req, timeout=timeout) as resp:
                            return model, json.loads(resp.read().decode('utf-8'))
                    except urllib.error.HTTPError as e:
                        code = e.code
                        last_err = f'{model} HTTP {code}'
                        if code == 429:
                            rate_limited += 1
                            time.sleep(0.25)
                            continue
                        if code in (500, 502, 503, 504):
                            time.sleep(0.3)
                            break
                        break
                    except Exception as e:
                        last_err = f'{model} {type(e).__name__}'
                        time.sleep(0.3)
                        continue
                if rate_limited >= len(self.keys) and rnd < max_rounds - 1:
                    wait_s = 12 * (rnd + 1)
                    print(
                        f'  [rate-limit] all {len(self.keys)} keys hit TPM/RPM on {model}, waiting {wait_s}s ...',
                        flush=True,
                    )
                    time.sleep(wait_s)
                    continue
                break
        raise RuntimeError(f'All Gemini models/keys failed (last error: {last_err})')


def skill_doc_text(skill_name, skill_info=None):
    """Build compact representative text for embedding a skill."""
    sf = os.path.join(CATALOG_DIR, skill_name, 'SKILL.md')
    desc = (skill_info or {}).get('description', '')
    excerpt = ''
    if os.path.exists(sf):
        try:
            with open(sf, 'r', errors='ignore') as f:
                excerpt = f.read(450).strip()
        except Exception:
            pass
    text = f"Skill: {skill_name}\nDescription: {desc}\n{excerpt}"
    return text[:650]


def text_hash(text):
    return hashlib.sha1(text.encode('utf-8', errors='ignore')).hexdigest()[:12]


class EmbeddingStore:
    def __init__(self):
        self.names = []
        self.hashes = {}
        self.vectors = np.zeros((0, EMBED_DIM), dtype=np.float32)
        self.load()

    def load(self):
        if os.path.exists(EMB_NPZ) and os.path.exists(EMB_META):
            try:
                with open(EMB_META, 'r') as f:
                    meta = json.load(f)
                self.names = meta.get('names', [])
                self.hashes = meta.get('hashes', {})
                data = np.load(EMB_NPZ)
                vecs = data['vectors']
                if len(self.names) == vecs.shape[0]:
                    self.vectors = vecs.astype(np.float32)
            except Exception:
                self.names, self.hashes = [], {}
                self.vectors = np.zeros((0, EMBED_DIM), dtype=np.float32)

    def save(self):
        np.savez_compressed(EMB_NPZ, vectors=self.vectors.astype(np.float32))
        with open(EMB_META, 'w') as f:
            json.dump({'names': self.names, 'hashes': self.hashes, 'dim': EMBED_DIM}, f)

    def sync_all(self, rotator, batch_size=60, verbose=True):
        if not os.path.exists(INDEX_JSON):
            raise FileNotFoundError(f'Index not found: {INDEX_JSON}')
        with open(INDEX_JSON, 'r') as f:
            idx_data = json.load(f)
        skills = idx_data.get('skills', {})

        existing_map = {n: i for i, n in enumerate(self.names)}
        to_embed = []
        new_hashes = {}

        for name in sorted(skills.keys()):
            doc = skill_doc_text(name, skills[name])
            h = text_hash(doc)
            new_hashes[name] = h
            if name not in existing_map or self.hashes.get(name) != h:
                to_embed.append((name, doc, h))

        kept_names = []
        kept_vecs = []
        for name in sorted(skills.keys()):
            if name in existing_map and self.hashes.get(name) == new_hashes[name]:
                kept_names.append(name)
                kept_vecs.append(self.vectors[existing_map[name]])

        if not to_embed:
            if len(kept_names) != len(self.names):
                self.names = kept_names
                self.vectors = np.vstack(kept_vecs) if kept_vecs else np.zeros((0, EMBED_DIM), dtype=np.float32)
                self.hashes = {n: new_hashes[n] for n in kept_names}
                self.save()
            if verbose:
                print(f'[rag] Embeddings up to date ({len(self.names)} skills).')
            return 0

        if verbose:
            print(f'[rag] Embedding {len(to_embed)} new/changed skills (batch={batch_size}) ...')

        embedded_vecs = {}
        total_batches = (len(to_embed) + batch_size - 1) // batch_size
        for b_idx in range(0, len(to_embed), batch_size):
            batch = to_embed[b_idx:b_idx + batch_size]

            def make_payload(model, b=batch):
                return {
                    'requests': [
                        {
                            'model': f'models/{model}',
                            'content': {'parts': [{'text': doc}]},
                            'taskType': 'RETRIEVAL_DOCUMENT',
                            'outputDimensionality': EMBED_DIM,
                        }
                        for _, doc, _ in b
                    ]
                }

            used_model, resp = rotator.request_json(
                EMBED_MODELS, 'batchEmbedContents', make_payload, timeout=45
            )
            embs = resp.get('embeddings', [])
            for (name, _, _), emb in zip(batch, embs):
                v = np.array(emb['values'], dtype=np.float32)
                norm = np.linalg.norm(v)
                if norm > 0:
                    v = v / norm
                embedded_vecs[name] = v

            if verbose:
                b_num = (b_idx // batch_size) + 1
                print(f'  batch {b_num}/{total_batches} done ({used_model})')

        final_names = []
        final_vecs = []
        final_hashes = {}
        kept_lookup = {n: v for n, v in zip(kept_names, kept_vecs)}

        for name in sorted(skills.keys()):
            if name in embedded_vecs:
                final_names.append(name)
                final_vecs.append(embedded_vecs[name])
                final_hashes[name] = new_hashes[name]
            elif name in kept_lookup:
                final_names.append(name)
                final_vecs.append(kept_lookup[name])
                final_hashes[name] = new_hashes[name]

        self.names = final_names
        self.vectors = np.vstack(final_vecs).astype(np.float32) if final_vecs else np.zeros((0, EMBED_DIM), dtype=np.float32)
        self.hashes = final_hashes
        self.save()

        if verbose:
            print(f'[rag] Saved {len(self.names)} normalized vectors to {EMB_NPZ}')
        return len(to_embed)

    def embed_query(self, rotator, query_text):
        def make_payload(model):
            return {
                'model': f'models/{model}',
                'content': {'parts': [{'text': query_text}]},
                'taskType': 'RETRIEVAL_QUERY',
                'outputDimensionality': EMBED_DIM,
            }

        _, resp = rotator.request_json(EMBED_MODELS, 'embedContent', make_payload, timeout=20)
        v = np.array(resp['embedding']['values'], dtype=np.float32)
        norm = np.linalg.norm(v)
        return v / norm if norm > 0 else v

    def search_by_vector(self, qvec, top_k=10, allowed_names=None, exclude_names=None):
        if len(self.names) == 0:
            return []
        sims = self.vectors @ qvec
        order = np.argsort(-sims)
        results = []
        for idx in order:
            name = self.names[idx]
            if exclude_names and name in exclude_names:
                continue
            if allowed_names is not None and name not in allowed_names:
                continue
            results.append((name, float(sims[idx])))
            if len(results) >= top_k:
                break
        return results

    def search_query(self, rotator, query_text, top_k=10, allowed_names=None):
        qvec = self.embed_query(rotator, query_text)
        return self.search_by_vector(qvec, top_k=top_k, allowed_names=allowed_names)


def get_active_core_skills():
    agy_dir = os.path.join(HOME, '.gemini/antigravity-cli/skills')
    if not os.path.isdir(agy_dir):
        return set()
    return {
        e.name for e in os.scandir(agy_dir)
        if not e.name.startswith('.')
    }


def load_ai_classifications():
    if os.path.exists(AI_CLASS_JSON):
        try:
            with open(AI_CLASS_JSON, 'r') as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def save_ai_classifications(data):
    with open(AI_CLASS_JSON, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def apply_promotion_gates(result):
    """Enforce deterministic Python promotion gates on top of Gemini's rubric scores."""
    rb = result.get('rubric', {})
    depth = max(0, min(25, int(rb.get('depth', 0))))
    stack_fit = max(0, min(25, int(rb.get('stack_fit', 0))))
    uniqueness = max(0, min(25, int(rb.get('uniqueness', 0))))
    frequency = max(0, min(15, int(rb.get('frequency', 0))))
    safety = max(0, min(10, int(rb.get('safety_hygiene', 0))))
    total = depth + stack_fit + uniqueness + frequency + safety

    gate_failures = []
    if total < CORE_MIN_TOTAL:
        gate_failures.append(f'total {total} < {CORE_MIN_TOTAL}')
    if depth < CORE_MIN_DEPTH:
        gate_failures.append(f'depth {depth} < {CORE_MIN_DEPTH}')
    if uniqueness < CORE_MIN_UNIQUENESS:
        gate_failures.append(f'uniqueness {uniqueness} < {CORE_MIN_UNIQUENESS}')
    if safety < CORE_MIN_SAFETY:
        gate_failures.append(f'safety {safety} < {CORE_MIN_SAFETY}')
    if result.get('disqualifier'):
        gate_failures.append(f'disqualifier: {result["disqualifier"]}')

    final_tier = 'core' if (result.get('tier') == 'core' and not gate_failures) else 'tree'
    result['rubric'] = {
        'depth': depth,
        'stack_fit': stack_fit,
        'uniqueness': uniqueness,
        'frequency': frequency,
        'safety_hygiene': safety,
    }
    result['score_100'] = total
    result['score'] = round(total / 10.0, 1)
    result['tier'] = final_tier
    result['gate_failures'] = gate_failures
    return result


def curate_skill(skill_name, rotator=None, store=None, fast=False):
    """Use RAG + Gemini systemInstruction + 5-dimension rubric to classify & gate Core vs Tree."""
    skill_dir = os.path.join(CATALOG_DIR, skill_name)
    skill_md = os.path.join(skill_dir, 'SKILL.md')
    if not os.path.exists(skill_md):
        raise FileNotFoundError(f'SKILL.md not found for {skill_name} in {CATALOG_DIR}')

    rotator = rotator or KeyRotator()
    store = store or EmbeddingStore()

    with open(INDEX_JSON, 'r') as f:
        skills_index = json.load(f).get('skills', {})

    with open(skill_md, 'r', errors='ignore') as f:
        md_content = f.read(6500)

    rel_files = []
    total_bytes = 0
    for root, dirs, files in os.walk(skill_dir):
        dirs[:] = [d for d in dirs if d != '.git']
        for fn in files:
            p = os.path.join(root, fn)
            total_bytes += os.path.getsize(p)
            rel_files.append(os.path.relpath(p, skill_dir))
    rel_files.sort()

    core_set = get_active_core_skills()

    nearest_core = []
    nearest_tree = []
    if len(store.names) > 0:
        if skill_name in store.names:
            qvec = store.vectors[store.names.index(skill_name)]
        else:
            qvec = store.embed_query(rotator, skill_doc_text(skill_name, skills_index.get(skill_name)))
        nearest_core = store.search_by_vector(
            qvec, top_k=6, allowed_names=core_set, exclude_names={skill_name}
        )
        nearest_tree = store.search_by_vector(
            qvec, top_k=3, exclude_names=core_set | {skill_name}
        )

    def fmt_neighbors(pairs, include_cat=False):
        if not pairs:
            return "  (none)"
        lines = []
        for n, sc in pairs:
            info = skills_index.get(n, {})
            desc = info.get('description', '')[:120]
            cat_tag = f" [{info.get('parent_cat','')}/{info.get('sub_cat','')}]" if include_cat else ""
            lines.append(f"  - `{n}` (sim={sc:.2f}){cat_tag}: {desc}")
        return "\n".join(lines)

    user_prompt = f"""Evaluate the following candidate skill using the system rubric.

## Current Tier 1 Core State
- Active Core count: {len(core_set)} / {MAX_AUTO_CORE_BUDGET} max budget.

## RAG Nearest ACTIVE Tier 1 Core Skills (CHECK OVERLAP HERE ONLY)
{fmt_neighbors(nearest_core)}

## RAG Nearest INACTIVE Tier 2 Tree Skills (TAXONOMY HINT ONLY — DO NOT penalize uniqueness for these!)
{fmt_neighbors(nearest_tree, include_cat=True)}

## Candidate Skill
- **Name**: `{skill_name}`
- **Inventory**: {len(rel_files)} files, {total_bytes:,} bytes total
- **Files (sample)**: {', '.join(rel_files[:24])}

### SKILL.md Content:
```markdown
{md_content}
```
"""

    response_schema = {
        'type': 'OBJECT',
        'properties': {
            'parent_cat': {
                'type': 'STRING',
                'enum': list(VALID_TAXONOMY.keys()),
            },
            'sub_cat': {'type': 'STRING'},
            'summary': {'type': 'STRING', 'description': '1-sentence crisp Indonesian summary'},
            'rubric': {
                'type': 'OBJECT',
                'properties': {
                    'depth': {'type': 'INTEGER', 'description': '0-25 technical/design depth'},
                    'stack_fit': {'type': 'INTEGER', 'description': '0-25 fit with user daily stacks'},
                    'uniqueness': {'type': 'INTEGER', 'description': '0-25 non-overlap vs ACTIVE Core/Plugins ONLY'},
                    'frequency': {'type': 'INTEGER', 'description': '0-15 passive session frequency'},
                    'safety_hygiene': {'type': 'INTEGER', 'description': '0-10 non-intrusive trigger safety'},
                },
                'required': ['depth', 'stack_fit', 'uniqueness', 'frequency', 'safety_hygiene'],
            },
            'disqualifier': {
                'type': 'STRING',
                'description': 'Empty string if none; otherwise short reason for hard disqualification (e.g. intrusive auto-write, shallow checklist, active plugin duplicate)',
            },
            'tier': {'type': 'STRING', 'enum': ['core', 'tree']},
            'overlap_with': {
                'type': 'ARRAY',
                'items': {'type': 'STRING'},
                'description': 'Overlapping ACTIVE Tier 1 Core or Native Plugin names ONLY',
            },
            'replaces_core': {
                'type': 'STRING',
                'description': 'Empty string if none, or active Core skill name this candidate cleanly replaces',
            },
            'reason': {'type': 'STRING', 'description': 'Concise, specific Indonesian justification'},
        },
        'required': [
            'parent_cat', 'sub_cat', 'summary', 'rubric',
            'disqualifier', 'tier', 'overlap_with', 'replaces_core', 'reason',
        ],
    }

    models = CURATE_MODELS_FAST if fast else CURATE_MODELS_DEEP

    def make_payload(_model):
        return {
            'systemInstruction': {
                'parts': [{'text': CURATOR_SYSTEM_INSTRUCTION}],
            },
            'contents': [{'role': 'user', 'parts': [{'text': user_prompt}]}],
            'generationConfig': {
                'responseMimeType': 'application/json',
                'responseSchema': response_schema,
                'temperature': 0.1,
            },
        }

    used_model, resp = rotator.request_json(models, 'generateContent', make_payload, timeout=45)
    raw_text = resp['candidates'][0]['content']['parts'][0]['text']
    result = json.loads(raw_text)

    # Validate taxonomy pair
    pcat = result.get('parent_cat', '09_writing_automation_tools')
    if pcat not in VALID_TAXONOMY:
        pcat = '09_writing_automation_tools'
    scat = result.get('sub_cat', '')
    if scat not in VALID_TAXONOMY[pcat]:
        scat = VALID_TAXONOMY[pcat][0]
    result['parent_cat'] = pcat
    result['sub_cat'] = scat

    # Enforce deterministic promotion gates
    result = apply_promotion_gates(result)
    result['model'] = used_model
    result['rag_core_neighbors'] = [n for n, _ in nearest_core[:4]]

    ai_map = load_ai_classifications()
    ai_map[skill_name] = {
        'parent_cat': pcat,
        'sub_cat': scat,
        'tier': result['tier'],
        'score_100': result['score_100'],
        'score': result['score'],
        'rubric': result['rubric'],
        'disqualifier': result.get('disqualifier', ''),
        'gate_failures': result.get('gate_failures', []),
        'summary': result['summary'],
        'overlap_with': result.get('overlap_with', []),
        'replaces_core': result.get('replaces_core', ''),
        'reason': result['reason'],
        'model': used_model,
    }
    save_ai_classifications(ai_map)
    return result


if __name__ == '__main__':
    print('curator_engine loaded OK')
