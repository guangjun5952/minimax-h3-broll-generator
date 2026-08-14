#!/usr/bin/env python3
"""End-to-end smoke test for deterministic B-roll assembly."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
    print("Assembly smoke test skipped: ffmpeg/ffprobe unavailable")
    raise SystemExit(0)

ROOT = Path(__file__).resolve().parents[1]
ASSEMBLER = ROOT / "skill" / "scripts" / "assemble_edit.py"
BASE = json.loads((ROOT / "skill" / "references" / "example-plan.json").read_text(encoding="utf-8"))

with tempfile.TemporaryDirectory(prefix="minimax-broll-edit-") as temporary:
    root = Path(temporary)
    source = root / "source.mp4"
    generated = root / "generated"
    generated.mkdir()
    broll = generated / BASE["shots"][0]["output_name"]
    output = root / "final.mp4"
    plan_path = root / "plan.json"

    subprocess.run([
        "ffmpeg", "-loglevel", "error", "-y",
        "-f", "lavfi", "-i", "color=c=blue:s=640x360:d=3:r=25",
        "-f", "lavfi", "-i", "sine=frequency=440:duration=3",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(source),
    ], check=True)
    subprocess.run([
        "ffmpeg", "-loglevel", "error", "-y",
        "-f", "lavfi", "-i", "color=c=red:s=640x360:d=1:r=25",
        "-f", "lavfi", "-i", "sine=frequency=880:duration=1",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(broll),
    ], check=True)

    BASE["source"] = {
        "input_mode": "talking_head_video",
        "video_path": str(source),
        "transcript_path": str(root / "transcript.json"),
        "transcription_backend": "test",
        "timebase": "seconds",
    }
    BASE["edit"]["enabled"] = True
    BASE["approval"] = {"status": "approved", "approved_shots": ["B001"]}
    BASE["shots"][0]["approval"] = "approved"
    for index, segment in enumerate(BASE["segments"]):
        segment["start_sec"] = index * 0.8
        segment["end_sec"] = index * 0.8 + 0.7
    BASE["segments"][2]["start_sec"] = 1.0
    BASE["segments"][2]["end_sec"] = 2.0
    plan_path.write_text(json.dumps(BASE, ensure_ascii=False, indent=2), encoding="utf-8")

    subprocess.run([
        sys.executable, str(ASSEMBLER), str(plan_path),
        "--generated-dir", str(generated), "--output", str(output),
        "--generated-audio", "sfx_only",
    ], check=True, capture_output=True, text=True)
    if not output.is_file() or output.stat().st_size == 0:
        raise SystemExit("assembly output was not created")
    probe = json.loads(subprocess.run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type",
        "-of", "json", str(output),
    ], check=True, capture_output=True, text=True).stdout)
    if not any(item.get("codec_type") == "audio" for item in probe.get("streams", [])):
        raise SystemExit("assembly output lost the source audio")
    duration = float(probe.get("format", {}).get("duration", 0))
    if not 2.9 <= duration <= 3.1:
        raise SystemExit(f"assembly duration drifted: {duration}")

print("Assembly smoke test passed")
