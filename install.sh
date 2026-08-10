#!/usr/bin/env bash
set -euo pipefail

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
target_dir="${1:-${CODEX_HOME:-$HOME/.codex}/skills/minimax-broll-generator}"

mkdir -p "$(dirname "$target_dir")"
if [[ -e "$target_dir" ]]; then
  echo "Target already exists: $target_dir" >&2
  echo "Move or remove it explicitly before installing." >&2
  exit 2
fi

cp -R "$repo_dir/skill" "$target_dir"
echo "Installed minimax-broll-generator to $target_dir"

