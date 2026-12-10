#!/usr/bin/env bash
# AgentConventions Installer
# Sets up the 3-Tier Skill Architecture, Gemini RAG Curator engine, and CLI tools.

set -euo pipefail

echo "================================================="
echo "   AgentConventions: The Clean Agent Framework   "
echo "================================================="

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_LIB="${HOME}/.skills-library"
BIN_DIR="${HOME}/.local/bin"
CURATOR_CFG="${HOME}/.config/skill-curator"

mkdir -p "${SKILLS_LIB}/catalog" "${SKILLS_LIB}/tree" "${BIN_DIR}" "${CURATOR_CFG}"
chmod 700 "${CURATOR_CFG}"

# 1. Install CLI tools
echo "-> Installing find-skill, skill-sync, and agent-onboard to ${BIN_DIR} ..."
cp "${SCRIPT_DIR}/scripts/find-skill" "${BIN_DIR}/find-skill"
cp "${SCRIPT_DIR}/scripts/skill-sync" "${BIN_DIR}/skill-sync"
cp "${SCRIPT_DIR}/scripts/onboard_project.py" "${BIN_DIR}/agent-onboard"
chmod +x "${BIN_DIR}/find-skill" "${BIN_DIR}/skill-sync" "${BIN_DIR}/agent-onboard"

# 2. Install library engines
echo "-> Installing classify_skills.py and curator_engine.py to ${SKILLS_LIB} ..."
cp "${SCRIPT_DIR}/scripts/classify_skills.py" "${SKILLS_LIB}/classify_skills.py"
cp "${SCRIPT_DIR}/scripts/curator_engine.py" "${SKILLS_LIB}/curator_engine.py"
chmod +x "${SKILLS_LIB}/classify_skills.py" "${SKILLS_LIB}/curator_engine.py"

# 3. Build taxonomy if catalog has skills
if [ -d "${SKILLS_LIB}/catalog" ] && [ "$(ls -A "${SKILLS_LIB}/catalog" 2>/dev/null)" ]; then
    echo "-> Building taxonomy tree and indices..."
    python3 "${SKILLS_LIB}/classify_skills.py" \
        "${SKILLS_LIB}/catalog" \
        "${SKILLS_LIB}/tree" \
        "${SKILLS_LIB}/SKILLS_INDEX.md" \
        "${SKILLS_LIB}/SKILLS_INDEX.json"
fi

echo ""
echo "-> Installation complete!"
echo "   Commands installed: find-skill, skill-sync, agent-onboard"
if [ ! -f "${CURATOR_CFG}/keys.env" ]; then
    echo ""
    echo "   Optional: Enable Gemini RAG Curator & Semantic Search:"
    echo "     cp ${SCRIPT_DIR}/templates/keys.env.example ${CURATOR_CFG}/keys.env"
    echo "     chmod 600 ${CURATOR_CFG}/keys.env"
    echo "     # Add your Google AI Studio key(s), then run:"
    echo "     skill-sync --reindex-rag"
fi
