#!/usr/bin/env python3
"""Regression checks for timestamped input, editing, and no-music audio policy."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skill" / "scripts"))

from plan_tool import validate_plan  # noqa: E402
from transcribe_video import normalize_segments  # noqa: E402

base = json.loads((ROOT / "skill" / "references" / "example-plan.json").read_text(encoding="utf-8"))

segments = normalize_segments([
    {"start": 0.0, "end": 1.25, "text": "第一句话。"},
    {"start": 1.25, "end": 2.8, "text": "第二句话。"},
])
if segments[1]["start_sec"] != 1.25 or segments[1]["text"] != "第二句话。":
    raise SystemExit("timestamp normalization failed")

video_plan = copy.deepcopy(base)
video_plan["source"] = {
    "input_mode": "talking_head_video",
    "video_path": "/tmp/source.mp4",
    "transcript_path": "/tmp/timestamped-transcript.json",
    "transcription_backend": "mlx_whisper",
    "timebase": "seconds",
}
video_plan["edit"]["enabled"] = True
for index, segment in enumerate(video_plan["segments"]):
    segment["start_sec"] = float(index * 2)
    segment["end_sec"] = float(index * 2 + 1.8)

errors = validate_plan(video_plan)
if errors:
    raise SystemExit("video-input plan should validate:\n- " + "\n- ".join(errors))

missing_timestamp = copy.deepcopy(video_plan)
missing_timestamp["segments"][1]["start_sec"] = None
if not any("start_sec" in item for item in validate_plan(missing_timestamp)):
    raise SystemExit("talking-head plans must reject missing timestamps")

music_prompt = copy.deepcopy(video_plan)
music_prompt["shots"][0]["prompt"] = music_prompt["shots"][0]["prompt"].replace("不要背景音乐", "可以有背景配乐")
if not any("forbid background music" in item for item in validate_plan(music_prompt)):
    raise SystemExit("schema 1.6 must reject prompts without an explicit no-music clause")

print("Video pipeline tests passed")
