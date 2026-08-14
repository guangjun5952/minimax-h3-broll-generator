#!/usr/bin/env bash
set -euo pipefail

skill_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
runtime_dir="$skill_dir/.venv"

python3 -m venv "$runtime_dir"
"$runtime_dir/bin/python" -m pip install --upgrade pip
"$runtime_dir/bin/python" -m pip install openai-whisper

echo "Transcription runtime installed at $runtime_dir"
