#!/bin/bash
# Blokuje git commit/push, gdy bieżąca gałąź to dev.
CMD=$(jq -r '.tool_input.command // ""') || exit 2
BRANCH=$(git -C "${CLAUDE_PROJECT_DIR:-.}" branch --show-current 2>/dev/null)
if [[ "$BRANCH" == "dev" && "$CMD" =~ git\ (commit|push) ]]; then
  echo "Jesteś na dev. Najpierw utwórz branch (feat/..., fix/..., docs/...)." >&2
  exit 2   # 2 = zablokuj, 0 = brak sprzeciwu
fi
exit 0
