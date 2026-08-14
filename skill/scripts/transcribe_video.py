#!/usr/bin/env python3
"""Transcribe a talking-head video into normalized timestamped JSON."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


BACKENDS = ("openai_whisper", "faster_whisper", "mlx_whisper")


def reexec_local_runtime_if_needed() -> None:
    """Use the skill-local transcription runtime when the host Python has no backend."""
    if available_backend() is not None or os.environ.get("MINIMAX_BROLL_TRANSCRIBE_REEXEC") == "1":
        return
    python = Path(__file__).resolve().parents[1] / ".venv" / "bin" / "python"
    if python.is_file():
        environment = os.environ.copy()
        environment["MINIMAX_BROLL_TRANSCRIBE_REEXEC"] = "1"
        os.execve(str(python), [str(python), str(Path(__file__).resolve()), *sys.argv[1:]], environment)


def available_backend() -> str | None:
    modules = {
        "mlx_whisper": "mlx_whisper",
        "faster_whisper": "faster_whisper",
        "openai_whisper": "whisper",
    }
    for backend in BACKENDS:
        if importlib.util.find_spec(modules[backend]) is not None:
            return backend
    return None


def inspect_media(path: Path) -> dict:
    if shutil.which("ffprobe") is None:
        raise RuntimeError("ffprobe is required but was not found")
    command = [
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=index,codec_type,codec_name,width,height,sample_rate,channels",
        "-of", "json", str(path),
    ]
    completed = subprocess.run(command, check=True, capture_output=True, text=True)
    data = json.loads(completed.stdout)
    streams = data.get("streams", [])
    if not any(item.get("codec_type") == "video" for item in streams):
        raise ValueError("source does not contain a video stream")
    if not any(item.get("codec_type") == "audio" for item in streams):
        raise ValueError("source does not contain an audio stream")
    return data


def normalize_segments(raw_segments) -> list[dict]:
    normalized = []
    for index, item in enumerate(raw_segments, 1):
        if not isinstance(item, dict):
            item = {
                "start": getattr(item, "start", None),
                "end": getattr(item, "end", None),
                "text": getattr(item, "text", ""),
            }
        text = str(item.get("text", "")).strip()
        start = item.get("start")
        end = item.get("end")
        if not text or not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
            continue
        if start < 0 or end <= start:
            continue
        normalized.append({
            "segment_id": f"ASR{index:04d}",
            "start_sec": round(float(start), 3),
            "end_sec": round(float(end), 3),
            "text": text,
        })
    if not normalized:
        raise ValueError("transcription produced no valid timestamped segments")
    return normalized


def transcribe(path: Path, backend: str, model: str, language: str) -> list[dict]:
    if backend == "mlx_whisper":
        import mlx_whisper

        mlx_model = model
        if "/" not in model:
            mlx_model = f"mlx-community/whisper-{model}-mlx"
        result = mlx_whisper.transcribe(str(path), path_or_hf_repo=mlx_model, language=language)
        return normalize_segments(result.get("segments", []))
    if backend == "faster_whisper":
        from faster_whisper import WhisperModel

        compute_type = os.environ.get("WHISPER_COMPUTE_TYPE", "int8")
        device = os.environ.get("WHISPER_DEVICE", "auto")
        instance = WhisperModel(model, device=device, compute_type=compute_type)
        segments, _ = instance.transcribe(str(path), language=language, vad_filter=True)
        return normalize_segments(list(segments))
    if backend == "openai_whisper":
        import whisper

        instance = whisper.load_model(model)
        result = instance.transcribe(str(path), language=language, verbose=False)
        return normalize_segments(result.get("segments", []))
    raise ValueError(f"unsupported backend: {backend}")


def main() -> int:
    reexec_local_runtime_if_needed()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--language", default="zh")
    parser.add_argument("--backend", choices=("auto",) + BACKENDS, default="auto")
    parser.add_argument("--model", default=os.environ.get("WHISPER_MODEL", "small"))
    args = parser.parse_args()
    try:
        video = args.video.expanduser().resolve()
        if not video.is_file():
            raise ValueError(f"video not found: {video}")
        media = inspect_media(video)
        backend = available_backend() if args.backend == "auto" else args.backend
        if backend is None:
            raise RuntimeError(
                "no supported transcription backend is installed; install mlx-whisper, "
                "faster-whisper, or openai-whisper"
            )
        segments = transcribe(video, backend, args.model, args.language)
        payload = {
            "schema_version": "1.0",
            "source_video": str(video),
            "language": args.language,
            "backend": backend,
            "model": args.model,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "duration_sec": float(media.get("format", {}).get("duration", 0)),
            "segments": segments,
            "full_text": "".join(item["text"] for item in segments),
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"TRANSCRIPT_WRITTEN: {args.output}")
        print(f"BACKEND: {backend}; SEGMENTS: {len(segments)}")
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
