#!/bin/bash
# Install Resume Agent as a Claude Code skill + pip CLI.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL_DIR="${HOME}/.claude/skills/resume-agent"

echo "==> pip install -e ${REPO_DIR}"
pip install -e "${REPO_DIR}" >/dev/null

echo "==> install SKILL.md -> ${SKILL_DIR}"
mkdir -p "${SKILL_DIR}"
cp "${REPO_DIR}/SKILL.md" "${SKILL_DIR}/SKILL.md"

if [ ! -f "${REPO_DIR}/.env" ] && [ ! -f "${REPO_DIR}/.env.example" ]; then
  echo "==> create .env from template"
  cp "${REPO_DIR}/.env.example" "${REPO_DIR}/.env"
else
  echo "==> .env exists, skip"
fi

echo ""
echo "Done. Run 'resume-agent' in terminal, or tell Claude: \"帮我定制简历\""
