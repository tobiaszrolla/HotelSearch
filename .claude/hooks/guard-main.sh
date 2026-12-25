#!/bin/bash
CMD=$(jq -r '.tool_input.command // ""') || exit 2
if [[ "$(git branch --show-current)" == "main" && "$CMD" =~ git\ (commit|push) ]]; then
  echo "Jesteś na main. Najpierw utwórz branch." >&2
  exit 2   # 2 = zablokuj, 0 = brak sprzeciwu
fi
exit 0