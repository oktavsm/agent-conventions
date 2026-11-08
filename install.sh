#!/usr/bin/env bash
# AgentConventions Installer
# Sets up the 3-Tier Skill Architecture, CLI tools, and global agent rules.

set -euo pipefail

echo "================================================="
echo "   AgentConventions: The Clean Agent Framework   "
echo "================================================="

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_LIB="${HOME}/.skills-library"
BIN_DIR="${HOME}/.local/bin"

mkdir -p "${SKILLS_LIB}/catalog" "${SKILLS_LIB}/tree" "${BIN_DIR}"

# 1. Install CLI tools
echo "-> Installing find-skill and agent-onboard..."
cp "${SCRIPT_DIR}/scripts/find-skill" "${BIN_DIR}/find-skill"
cp "${SCRIPT_DIR}/scripts/onboard_project.py" "${BIN_DIR}/agent-onboard"
chmod +x "${BIN_DIR}/find-skill" "${BIN_DIR}/agent-onboard"

# 2. Build taxonomy if catalog has skills
if [ -d "${SKILLS_LIB}/catalog" ] && [ "$(ls -A "${SKILLS_LIB}/catalog" 2>/dev/null)" ]; then
    echo "-> Building taxonomy tree and indices..."
    python3 "${SCRIPT_DIR}/scripts/classify_skills.py" \
        "${SKILLS_LIB}/catalog" \
        "${SKILLS_LIB}/tree" \
        "${SKILLS_LIB}/SKILLS_INDEX.md" \
        "${SKILLS_LIB}/SKILLS_INDEX.json"
fi

echo "-> Installation complete!"
echo "Run 'find-skill' to browse skills or 'agent-onboard' inside any repository."
