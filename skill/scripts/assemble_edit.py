#!/usr/bin/env python3
"""Insert approved B-roll by transcript timestamp while preserving source speech."""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from plan_tool import load_plan, validate_plan


def probe(path: Path) -> dict:
    command = [
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=index,codec_type,width,height", "-of", "json", str(path),
    ]
    return json.loads(subprocess.run(command, check=True, capture_output=True, text=True).stdout)


def has_audio(media: dict) -> bool:
    return any(item.get("codec_type") == "audio" for item in media.get("streams", []))


def video_size(media: dict) -> tuple[int, int]:
    for item in media.get("streams", []):
        if item.get("codec_type") == "video":
            return int(item["width"]), int(item["height"])
    raise ValueError("source has no video stream")


def generated_paths(plan: dict, generated_dir: Path) -> list[dict]:
    segment_by_shot = {
        segment.get("shot_id"): segment
        for segment in plan.get("segments", [])
        if segment.get("shot_id")
    }
    selected = []
    for shot in plan.get("shots", []):
        if shot.get("approval") != "approved":
            continue
        segment = segment_by_shot.get(shot.get("shot_id"))
        if not segment:
            continue
        start = segment.get("start_sec")
        end = segment.get("end_sec")
        if not isinstance(start, (int, float)) or not isinstance(end, (int, float)) or end <= start:
            raise ValueError(f"{shot.get('shot_id')} has no valid edit timestamp")
        path = generated_dir / Path(shot["output_name"]).name
        if not path.is_file():
            raise ValueError(f"generated clip not found for {shot.get('shot_id')}: {path}")
        selected.append({"shot": shot, "segment": segment, "path": path, "start": float(start), "end": float(end)})
    selected.sort(key=lambda item: item["start"])
    for previous, current in zip(selected, selected[1:]):
        if current["start"] < previous["end"]:
            raise ValueError(
                f"overlapping B-roll ranges are not supported: {previous['shot']['shot_id']} and {current['shot']['shot_id']}"
            )
    return selected


def build_command(
    source: Path,
    clips: list[dict],
    output: Path,
    width: int,
    height: int,
    transition: float,
    generated_audio: str,
    sfx_gain_db: float,
) -> list[str]:
    command = ["ffmpeg", "-y", "-i", str(source)]
    for item in clips:
        command.extend(["-stream_loop", "-1", "-i", str(item["path"])])

    filters = ["[0:v]setpts=PTS-STARTPTS[v0]"]
    current_video = "v0"
    audio_labels = []
    gain = math.pow(10.0, sfx_gain_db / 20.0)
    for index, item in enumerate(clips, 1):
        start, end = item["start"], item["end"]
        duration = end - start
        fade = min(transition, duration / 3)
        filters.append(
            f"[{index}:v]trim=duration={duration:.6f},setpts=PTS-STARTPTS,"
            f"scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},format=rgba,"
            f"fade=t=in:st=0:d={fade:.6f}:alpha=1,"
            f"fade=t=out:st={max(0.0, duration-fade):.6f}:d={fade:.6f}:alpha=1,"
            f"setpts=PTS+{start:.6f}/TB[bv{index}]"
        )
        next_video = f"v{index}"
        filters.append(
            f"[{current_video}][bv{index}]overlay=0:0:eof_action=pass:"
            f"enable='between(t,{start:.6f},{end:.6f})'[{next_video}]"
        )
        current_video = next_video
        if generated_audio == "sfx_only" and has_audio(probe(item["path"])):
            delay_ms = int(round(start * 1000))
            filters.append(
                f"[{index}:a]atrim=duration={duration:.6f},asetpts=PTS-STARTPTS,"
                f"volume={gain:.8f},adelay={delay_ms}|{delay_ms}[sfx{index}]"
            )
            audio_labels.append(f"[sfx{index}]")

    if not has_audio(probe(source)):
        raise ValueError("source talking-head video must contain an audio stream")
    filters.append("[0:a]asetpts=PTS-STARTPTS[voice]")
    if audio_labels:
        inputs = "[voice]" + "".join(audio_labels)
        filters.append(f"{inputs}amix=inputs={1 + len(audio_labels)}:duration=first:dropout_transition=0,alimiter=limit=0.95[aout]")
    else:
        filters.append("[voice]anull[aout]")

    command.extend([
        "-filter_complex", ";".join(filters),
        "-map", f"[{current_video}]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
        "-movflags", "+faststart", "-shortest", str(output),
    ])
    return command


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--generated-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--generated-audio", choices=("sfx_only", "mute"), default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
            raise RuntimeError("ffmpeg and ffprobe are required")
        plan = load_plan(args.plan)
        errors = validate_plan(plan)
        if errors:
            raise ValueError("plan validation failed:\n- " + "\n- ".join(errors))
        source_value = args.source or Path(plan.get("source", {}).get("video_path") or "")
        source = source_value.expanduser().resolve()
        if not source.is_file():
            raise ValueError(f"source video not found: {source}")
        if plan.get("source", {}).get("input_mode") != "talking_head_video":
            raise ValueError("automatic assembly requires source.input_mode=talking_head_video")
        if plan.get("edit", {}).get("enabled") is not True:
            raise ValueError("automatic assembly requires edit.enabled=true")
        clips = generated_paths(plan, args.generated_dir)
        if not clips:
            raise ValueError("no approved generated clips found")
        media = probe(source)
        width, height = video_size(media)
        policy = args.generated_audio or plan["audio_policy"]["generated_audio"]
        command = build_command(
            source, clips, args.output, width, height,
            float(plan["edit"].get("transition_sec", 0.12)), policy,
            float(plan["audio_policy"].get("sfx_gain_db", -18)),
        )
        if args.dry_run:
            print(json.dumps(command, ensure_ascii=False, indent=2))
            return 0
        args.output.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(command, check=True)
        output_media = probe(args.output)
        manifest = {
            "schema_version": "1.0",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "source": str(source),
            "output": str(args.output.resolve()),
            "generated_audio": policy,
            "music": "forbidden",
            "preserve_source_speech": True,
            "shots": [
                {
                    "shot_id": item["shot"]["shot_id"],
                    "source": str(item["path"]),
                    "start_sec": item["start"],
                    "end_sec": item["end"],
                }
                for item in clips
            ],
            "output_probe": output_media,
        }
        manifest_path = args.output.with_name("edit-manifest.json")
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"FINAL_EDIT_WRITTEN: {args.output}")
        print(f"EDIT_MANIFEST_WRITTEN: {manifest_path}")
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
