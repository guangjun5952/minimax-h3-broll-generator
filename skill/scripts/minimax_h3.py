#!/usr/bin/env python3
"""Submit approved B-roll shots to MiniMax-H3 and download the results."""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from plan_tool import blocking_asset_requests, load_plan, validate_plan


DEFAULT_BASE = "https://api.minimaxi.com"


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def api_call(url: str, key: str, *, method="GET", payload=None) -> dict:
    data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(url, data=data, method=method)
    request.add_header("Authorization", f"Bearer {key}")
    if data is not None:
        request.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} from MiniMax: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"MiniMax network error: {exc}") from exc
    try:
        result = json.loads(body)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"MiniMax returned non-JSON data: {body[:1000]}") from exc
    base_resp = result.get("base_resp")
    if isinstance(base_resp, dict) and base_resp.get("status_code", 0) != 0:
        raise RuntimeError("MiniMax API error: " + json.dumps(result, ensure_ascii=False))
    if result.get("type") == "error":
        raise RuntimeError("MiniMax API error: " + json.dumps(result, ensure_ascii=False))
    return result


def first_frame_value(value: str, plan_path: Path) -> str:
    if value.startswith(("https://", "http://", "data:")):
        return value
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = plan_path.parent / path
    if not path.is_file():
        raise ValueError(f"first-frame file not found: {path}")
    if path.stat().st_size >= 20 * 1024 * 1024:
        raise ValueError(f"first-frame file must be under 20 MB: {path}")
    mime = mimetypes.guess_type(path.name)[0]
    if mime not in {"image/jpeg", "image/png", "image/webp"}:
        raise ValueError(f"unsupported first-frame format: {path.suffix}")
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def reference_content_items(shot: dict) -> list[dict]:
    """Build MiniMax-H3 v2 reference media items from public URLs."""
    items = []
    for index, item in enumerate(shot.get("reference_media", [])):
        if not isinstance(item, dict):
            raise ValueError(f"reference_media[{index}] must be an object")
        media_type = item.get("type")
        if media_type not in {"video_url", "audio_url", "image_url"}:
            raise ValueError(
                f"reference_media[{index}].type must be video_url, audio_url, or image_url"
            )
        url = item.get("url")
        if not isinstance(url, str) or not url.startswith(("https://", "http://")):
            raise ValueError(f"reference_media[{index}].url must be a public HTTP(S) URL")
        role = item.get("role")
        if not isinstance(role, str) or not role:
            raise ValueError(f"reference_media[{index}].role must be non-empty")
        items.append({media_type: {"url": url}, "type": media_type, "role": role})
    return items


def payload_for(shot: dict, plan: dict, plan_path: Path) -> dict:
    api = plan.get("api", {})
    production = plan.get("production", {})
    model = os.environ.get("MINIMAX_VIDEO_MODEL") or api.get("model") or "MiniMax-H3"
    duration = shot.get("duration", production.get("duration", 6))
    resolution = shot.get("resolution", production.get("resolution", "2K" if model == "MiniMax-H3" else "1080P"))
    if model == "MiniMax-H3":
        if resolution not in {"768P", "2K"}:
            raise ValueError("MiniMax-H3 v2 resolution must be 768P or 2K")
        if duration not in range(4, 16):
            raise ValueError("MiniMax-H3 v2 duration must be an integer from 4 to 15 seconds")
        content = [{"type": "text", "text": shot["prompt"]}]
        ratio = production.get("aspect_ratio") or plan.get("project", {}).get("aspect_ratio") or "16:9"
        if shot["mode"] == "image_to_video":
            content.append({
                "type": "image_url",
                "image_url": {"url": first_frame_value(shot["first_frame_image"], plan_path)},
                "role": "first_frame",
            })
            ratio = "adaptive"
        if shot.get("reference_media"):
            content.extend(reference_content_items(shot))
            ratio = shot.get("ratio") or "adaptive"
        return {
            "model": model,
            "content": content,
            "resolution": resolution,
            "duration": duration,
            "ratio": ratio,
            "aigc_watermark": shot.get("aigc_watermark", api.get("aigc_watermark", False)),
        }
    payload = {
        "model": model,
        "prompt": shot["prompt"],
        "duration": duration,
        "resolution": resolution,
        "prompt_optimizer": shot.get("prompt_optimizer", api.get("prompt_optimizer", True)),
        "aigc_watermark": shot.get("aigc_watermark", api.get("aigc_watermark", False)),
    }
    if shot["mode"] == "image_to_video":
        payload["first_frame_image"] = first_frame_value(shot["first_frame_image"], plan_path)
    return payload


def is_v2(payload: dict) -> bool:
    return payload.get("model") == "MiniMax-H3"


def redact_data_urls(value):
    if isinstance(value, str) and value.startswith("data:"):
        return "[base64 data URL omitted]"
    if isinstance(value, list):
        return [redact_data_urls(item) for item in value]
    if isinstance(value, dict):
        return {key: redact_data_urls(item) for key, item in value.items()}
    return value


def write_manifest(path: Path, manifest: dict) -> None:
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def download_file(url: str, destination: Path) -> None:
    request = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=300) as response, destination.open("wb") as handle:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                handle.write(chunk)
    except (urllib.error.URLError, OSError) as exc:
        if destination.exists():
            destination.unlink()
        raise RuntimeError(f"video download failed: {exc}") from exc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--approved", action="store_true", help="required acknowledgement for real paid calls")
    parser.add_argument("--shot", action="append", help="limit to a shot ID; repeatable")
    parser.add_argument("--poll-interval", type=float, default=10)
    parser.add_argument("--timeout", type=float, default=3600)
    args = parser.parse_args()
    try:
        plan = load_plan(args.plan)
        errors = validate_plan(plan)
        if errors:
            raise ValueError("plan validation failed:\n- " + "\n- ".join(errors))
        shots = plan.get("shots", [])
        if args.shot:
            requested = set(args.shot)
            known = {s["shot_id"] for s in shots}
            if requested - known:
                raise ValueError("unknown shot IDs: " + ", ".join(sorted(requested - known)))
            shots = [s for s in shots if s["shot_id"] in requested]
        elif not args.dry_run:
            approved_ids = set(plan.get("approval", {}).get("approved_shots", []))
            shots = [s for s in shots if s["shot_id"] in approved_ids and s.get("approval") == "approved"]
        if not shots:
            raise ValueError("no MiniMax-H3 shots selected; approve at least one shot or use --shot with --dry-run")

        payloads = [(shot, payload_for(shot, plan, args.plan)) for shot in shots]
        if args.dry_run:
            printable = [{
                "shot_id": s["shot_id"],
                "submit_endpoint": "/v2/video_generation" if is_v2(p) else "/v1/video_generation",
                "payload": redact_data_urls(p),
            } for s, p in payloads]
            print(json.dumps(printable, ensure_ascii=False, indent=2))
            return 0

        if not args.approved:
            raise ValueError("real generation is blocked without --approved")
        blockers = blocking_asset_requests(plan, shots)
        if blockers:
            details = "; ".join(
                f"{item.get('request_id')}: {item.get('description')}（{item.get('delivery_spec')}）"
                for item in blockers
            )
            raise ValueError("real generation is blocked by missing required assets: " + details)
        approved_ids = set(plan.get("approval", {}).get("approved_shots", []))
        if plan.get("approval", {}).get("status") not in {"approved", "partially_approved"}:
            raise ValueError("plan approval status is not approved")
        not_approved = [s["shot_id"] for s in shots if s["shot_id"] not in approved_ids or s.get("approval") != "approved"]
        if not_approved:
            raise ValueError("shots are not explicitly approved: " + ", ".join(not_approved))
        key = os.environ.get("MINIMAX_API_KEY")
        if not key:
            raise ValueError("MINIMAX_API_KEY is not set")

        args.output_dir.mkdir(parents=True, exist_ok=True)
        base = (os.environ.get("MINIMAX_API_BASE") or plan.get("api", {}).get("base_url") or DEFAULT_BASE).rstrip("/")
        manifest_path = args.output_dir / "generation-manifest.json"
        manifest = {
            "schema_version": "1.0",
            "model": payloads[0][1]["model"],
            "api_version": "v2" if is_v2(payloads[0][1]) else "v1",
            "base_url": base,
            "started_at": now(),
            "shots": [],
        }
        write_manifest(manifest_path, manifest)

        for shot, payload in payloads:
            record = {"shot_id": shot["shot_id"], "status": "submitting", "payload": redact_data_urls(payload), "started_at": now()}
            manifest["shots"].append(record)
            write_manifest(manifest_path, manifest)
            try:
                v2 = is_v2(payload)
                submit_path = "/v2/video_generation" if v2 else "/v1/video_generation"
                submitted = api_call(base + submit_path, key, method="POST", payload=payload)
                task_id = submitted.get("task_id")
                if not task_id:
                    raise RuntimeError("MiniMax response missing task_id: " + json.dumps(submitted, ensure_ascii=False))
                record.update({"task_id": task_id, "status": "polling", "submit_response": submitted})
                write_manifest(manifest_path, manifest)
                deadline = time.monotonic() + args.timeout
                while True:
                    if time.monotonic() > deadline:
                        raise RuntimeError(f"task timed out after {args.timeout} seconds: {task_id}")
                    if v2:
                        query_url = base + "/v2/query/video_generation/" + urllib.parse.quote(str(task_id), safe="")
                    else:
                        query = urllib.parse.urlencode({"task_id": task_id})
                        query_url = base + "/v1/query/video_generation?" + query
                    status_response = api_call(query_url, key)
                    task = status_response.get("task", {}) if v2 else status_response
                    status = str(task.get("status", "")).lower()
                    record["last_status_response"] = status_response
                    record["status"] = status or "unknown"
                    write_manifest(manifest_path, manifest)
                    if status in {"success", "succeeded"}:
                        if v2:
                            download_url = task.get("content", {}).get("url")
                            if not download_url:
                                raise RuntimeError("successful v2 task response missing content.url: " + json.dumps(status_response, ensure_ascii=False))
                        else:
                            file_id = status_response.get("file_id")
                            if not file_id:
                                raise RuntimeError("successful task response missing file_id: " + json.dumps(status_response, ensure_ascii=False))
                        break
                    if status in {"failed", "failure", "fail", "cancelled"}:
                        raise RuntimeError("MiniMax task failed: " + json.dumps(status_response, ensure_ascii=False))
                    time.sleep(max(1, args.poll_interval))
                if not v2:
                    file_query = urllib.parse.urlencode({"file_id": file_id})
                    file_response = api_call(base + "/v1/files/retrieve?" + file_query, key)
                    download_url = file_response.get("file", {}).get("download_url") or file_response.get("download_url")
                    if not download_url:
                        raise RuntimeError("file response missing download_url: " + json.dumps(file_response, ensure_ascii=False))
                destination = args.output_dir / Path(shot["output_name"]).name
                download_file(download_url, destination)
                completion = {"status": "downloaded", "output": str(destination), "completed_at": now()}
                if not v2:
                    completion["file_id"] = file_id
                record.update(completion)
                write_manifest(manifest_path, manifest)
                print(f"DOWNLOADED {shot['shot_id']}: {destination}")
            except Exception as exc:
                record.update({"status": "failed", "error": str(exc), "failed_at": now()})
                write_manifest(manifest_path, manifest)
                raise
        manifest["completed_at"] = now()
        write_manifest(manifest_path, manifest)
        return 0
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
