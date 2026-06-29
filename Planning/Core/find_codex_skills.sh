#!/usr/bin/env sh
set -eu

START=$(pwd)
PARENT=$(cd "$START/.." && pwd)
PROJECT_CODEX_DIR=""
USER_CODEX_DIR="${HOME}/.codex"
SKILL_NAME="planning-trigger"

while :; do
  if [ -d "${PARENT}/.codex" ]; then
    PROJECT_CODEX_DIR="${PARENT}/.codex"
    break
  fi

  NEXT=$(cd "${PARENT}/.." && pwd)
  if [ "$NEXT" = "$PARENT" ]; then
    break
  fi
  PARENT="$NEXT"
done

echo "Planning skill source:"
echo "${START}/${SKILL_NAME}"
echo
echo "Detected install environments:"
echo

if [ -n "$PROJECT_CODEX_DIR" ]; then
  PROJECT_SKILLS_DIR="${PROJECT_CODEX_DIR}/skills"
  mkdir -p "$PROJECT_SKILLS_DIR"
  echo "[project] ${PROJECT_SKILLS_DIR}"
  if [ -f "${PROJECT_SKILLS_DIR}/${SKILL_NAME}/SKILL.md" ]; then
    echo "Installed:"
    echo "${PROJECT_SKILLS_DIR}/${SKILL_NAME}/SKILL.md"
  else
    echo "Not installed yet."
  fi
  echo "Command:"
  echo "cp -R \"${START}/${SKILL_NAME}\" \"${PROJECT_SKILLS_DIR}/${SKILL_NAME}\""
  echo
else
  echo "[project] not found"
  echo
fi

if [ -d "$USER_CODEX_DIR" ]; then
  USER_SKILLS_DIR="${USER_CODEX_DIR}/skills"
  mkdir -p "$USER_SKILLS_DIR"
  echo "[user] ${USER_SKILLS_DIR}"
  if [ -f "${USER_SKILLS_DIR}/${SKILL_NAME}/SKILL.md" ]; then
    echo "Installed:"
    echo "${USER_SKILLS_DIR}/${SKILL_NAME}/SKILL.md"
  else
    echo "Not installed yet."
  fi
  echo "Command:"
  echo "cp -R \"${START}/${SKILL_NAME}\" \"${USER_SKILLS_DIR}/${SKILL_NAME}\""
  echo
else
  echo "[user] not found: ${USER_CODEX_DIR}"
  echo
fi

echo "Recommendation:"
echo "Use [project] for project-specific planning behavior."
echo "Use [user] only when every project should share the same planning trigger."
