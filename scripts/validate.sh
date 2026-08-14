#!/usr/bin/env bash
set -euo pipefail

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

python3 -c 'import ast, pathlib, sys; [ast.parse(pathlib.Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:]]' \
  "$repo_dir/skill/scripts/plan_tool.py" \
  "$repo_dir/skill/scripts/minimax_h3.py" \
  "$repo_dir/skill/scripts/transcribe_video.py" \
  "$repo_dir/skill/scripts/assemble_edit.py"

python3 "$repo_dir/skill/scripts/plan_tool.py" validate \
  "$repo_dir/skill/references/example-plan.json"

python3 "$repo_dir/skill/scripts/minimax_h3.py" \
  "$repo_dir/skill/references/example-plan.json" \
  --output-dir /tmp/minimax-h3-broll-generator-dry-run \
  --dry-run >/dev/null

python3 "$repo_dir/tests/test_prompt_profiles.py"
python3 "$repo_dir/tests/test_video_pipeline.py"
python3 "$repo_dir/tests/test_assemble_edit.py"
bash -n "$repo_dir/skill/scripts/setup_transcription.sh"

python3 - "$repo_dir/skill/SKILL.md" <<'PY'
import pathlib
import sys

path = pathlib.Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
if not text.startswith("---\n"):
    raise SystemExit("SKILL.md is missing YAML frontmatter")
frontmatter = text.split("---\n", 2)[1]
for required in ("name: minimax-broll-generator", "description:"):
    if required not in frontmatter:
        raise SystemExit(f"SKILL.md is missing {required}")
print("Skill validation passed")
PY
