#!/usr/bin/env python3
"""Validate, review, and approve MiniMax-H3 B-roll plans."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


ROUTES = {"A_ROLL", "REAL_EVIDENCE", "EXISTING_MEDIA", "HYPERFRAMES", "MINIMAX_H3_PACKAGING", "MINIMAX_H3"}
MODES = {"text_to_video", "image_to_video", "multimodal_to_video"}
RENDER_MODES = {"motion_graphics", "hybrid_packaging", "cinematic_plate"}
APPROVALS = {"pending", "approved", "partially_approved", "rejected"}
ASSET_STATUSES = {"missing", "provided", "waived", "not_needed"}
PROMPT_PROFILES = {"v1_simple", "v2_rich", "v3_balanced"}
INPUT_MODES = {"transcript", "talking_head_video"}
GENERATED_AUDIO_POLICIES = {"sfx_only", "mute"}
SECRET_KEYS = re.compile(r"(api[_-]?key|authorization|access[_-]?token|secret)", re.I)
CONFIRMATION = "CONFIRM_MINIMAX_H3_COST"


def load_plan(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("plan root must be a JSON object")
    return data


def _find_secrets(value, trail="root") -> list[str]:
    found = []
    if isinstance(value, dict):
        for key, child in value.items():
            if SECRET_KEYS.search(str(key)):
                found.append(f"{trail}.{key}")
            found.extend(_find_secrets(child, f"{trail}.{key}"))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            found.extend(_find_secrets(child, f"{trail}[{index}]"))
    return found


def blocking_asset_requests(plan: dict, shots: list[dict]) -> list[dict]:
    """Return missing blocking assets that apply to the selected shots."""
    selected_shot_ids = {shot.get("shot_id") for shot in shots}
    selected_segment_ids = {
        segment.get("segment_id")
        for segment in plan.get("segments", [])
        if segment.get("shot_id") in selected_shot_ids
    }
    blocked = []
    for request in plan.get("asset_requests", []):
        if not isinstance(request, dict):
            continue
        if request.get("status") != "missing" or request.get("blocks_generation") is not True:
            continue
        request_shots = set(request.get("shot_ids", []))
        request_segments = set(request.get("segment_ids", []))
        is_global = not request_shots and not request_segments
        if is_global or request_shots & selected_shot_ids or request_segments & selected_segment_ids:
            blocked.append(request)
    return blocked


def validate_profile_complexity(
    complexity: dict,
    profile: str,
    render_mode: str,
    on_screen_text: list[str],
    prefix: str,
) -> list[str]:
    """Validate schema 1.5 complexity and typography budgets for one prompt profile."""
    errors: list[str] = []
    is_cinematic = render_mode == "cinematic_plate"
    configs = {
        "v1_simple": {
            "phase_count": (3, 3),
            "semantic_element_count": (3, 5),
            "active_motion_layers": (2, 3),
            "depth_planes": (3, 4),
            "camera_beats": (1, 1),
            "simultaneous_support_groups": (1, 1),
            "max_simultaneous_motion_layers_during_text": (1, 1),
            "entrances": (2, 2),
            "materials": (2, 2),
            "reading_hold": (1.8, 5),
            "noise": "low",
            "text_groups": 1,
            "text_chars": 12,
        },
        "v2_rich": {
            "phase_count": (3, 5),
            "semantic_element_count": (4 if is_cinematic else 5, 10),
            "active_motion_layers": (3, 8),
            "depth_planes": (3, 6),
            "camera_beats": (2, 4),
            "simultaneous_support_groups": (1, 3),
            "max_simultaneous_motion_layers_during_text": (1, 3),
            "entrances": (2 if is_cinematic else 3, 5),
            "materials": (2, 4),
            "reading_hold": (1.2, 5),
            "noise": "medium",
            "text_groups": 3,
            "text_chars": 28,
        },
        "v3_balanced": {
            "phase_count": (3, 4),
            "semantic_element_count": (3 if is_cinematic else 4, 7),
            "active_motion_layers": (2, 4),
            "depth_planes": (3, 5),
            "camera_beats": (1, 2),
            "simultaneous_support_groups": (1, 2),
            "max_simultaneous_motion_layers_during_text": (1, 2),
            "entrances": (1 if is_cinematic else 2, 3),
            "materials": (2, 3),
            "reading_hold": (1.5, 5),
            "noise": "low",
            "text_groups": 2,
            "text_chars": 18,
        },
    }
    config = configs.get(profile)
    if config is None:
        return [f"{prefix}: prompt_profile is invalid"]

    for field in (
        "phase_count",
        "semantic_element_count",
        "active_motion_layers",
        "depth_planes",
        "camera_beats",
        "simultaneous_support_groups",
        "max_simultaneous_motion_layers_during_text",
    ):
        low, high = config[field]
        value = complexity.get(field)
        if not isinstance(value, int) or not low <= value <= high:
            errors.append(f"{prefix}.{field} must be {low}..{high} for {profile}")

    entrances = complexity.get("entrance_families")
    low, high = config["entrances"]
    if not isinstance(entrances, list) or not low <= len(set(entrances)) <= high:
        errors.append(f"{prefix}.entrance_families needs {low}..{high} distinct items for {profile}")
    materials = complexity.get("material_layers")
    low, high = config["materials"]
    if not isinstance(materials, list) or not low <= len(set(materials)) <= high:
        errors.append(f"{prefix}.material_layers needs {low}..{high} distinct items for {profile}")
    reading_hold = complexity.get("reading_hold_seconds")
    low, high = config["reading_hold"]
    if not isinstance(reading_hold, (int, float)) or not low <= reading_hold <= high:
        errors.append(f"{prefix}.reading_hold_seconds must be {low}..{high} for {profile}")
    if complexity.get("visual_noise_level") != config["noise"]:
        errors.append(f"{prefix}.visual_noise_level must be {config['noise']} for {profile}")
    for field in ("state_change", "transition_anchor"):
        if not isinstance(complexity.get(field), str) or not complexity.get(field, "").strip():
            errors.append(f"{prefix}.{field} must be non-empty")

    if render_mode in {"motion_graphics", "hybrid_packaging"}:
        if len(on_screen_text) > config["text_groups"]:
            errors.append(
                f"{prefix.replace('.complexity_plan', '')}.on_screen_text exceeds the {profile} limit of "
                f"{config['text_groups']} groups"
            )
        visible_chars = sum(len(re.sub(r"\s", "", item)) for item in on_screen_text)
        if visible_chars > config["text_chars"]:
            errors.append(
                f"{prefix.replace('.complexity_plan', '')}.on_screen_text exceeds the {profile} hard limit of "
                f"{config['text_chars']} visible characters"
            )
    return errors


def validate_plan(plan: dict) -> list[str]:
    errors: list[str] = []
    for key in ("schema_version", "project", "production", "api", "approval", "segments", "shots"):
        if key not in plan:
            errors.append(f"missing top-level field: {key}")

    schema_version = str(plan.get("schema_version"))
    prompt_profile = plan.get("prompt_profile")
    if schema_version in {"1.5", "1.6"} and prompt_profile not in PROMPT_PROFILES:
        errors.append(f"schema {schema_version} requires prompt_profile: v1_simple, v2_rich, or v3_balanced")

    if schema_version == "1.6":
        source = plan.get("source")
        if not isinstance(source, dict):
            errors.append("schema 1.6 requires top-level source")
        else:
            input_mode = source.get("input_mode")
            if input_mode not in INPUT_MODES:
                errors.append("source.input_mode must be transcript or talking_head_video")
            if source.get("timebase") != "seconds":
                errors.append("source.timebase must be seconds")
            if input_mode == "talking_head_video":
                for field in ("video_path", "transcript_path", "transcription_backend"):
                    if not isinstance(source.get(field), str) or not source.get(field, "").strip():
                        errors.append(f"source.{field} is required for talking_head_video")
        audio_policy = plan.get("audio_policy")
        if not isinstance(audio_policy, dict):
            errors.append("schema 1.6 requires top-level audio_policy")
        else:
            if audio_policy.get("generated_audio") not in GENERATED_AUDIO_POLICIES:
                errors.append("audio_policy.generated_audio must be sfx_only or mute")
            if audio_policy.get("music") != "forbidden":
                errors.append("audio_policy.music must be forbidden")
            if audio_policy.get("dialogue") != "forbidden":
                errors.append("audio_policy.dialogue must be forbidden")
            if audio_policy.get("preserve_source_speech") is not True:
                errors.append("audio_policy.preserve_source_speech must be true")
            gain = audio_policy.get("sfx_gain_db")
            if not isinstance(gain, (int, float)) or not -36 <= gain <= -6:
                errors.append("audio_policy.sfx_gain_db must be between -36 and -6")
        edit = plan.get("edit")
        if not isinstance(edit, dict):
            errors.append("schema 1.6 requires top-level edit")
        else:
            if not isinstance(edit.get("enabled"), bool):
                errors.append("edit.enabled must be boolean")
            if edit.get("broll_mode") != "fullscreen_replace":
                errors.append("edit.broll_mode must be fullscreen_replace")
            transition = edit.get("transition_sec")
            if not isinstance(transition, (int, float)) or not 0 <= transition <= 0.5:
                errors.append("edit.transition_sec must be between 0 and 0.5")
            if not isinstance(edit.get("output_name"), str) or not edit.get("output_name", "").lower().endswith(".mp4"):
                errors.append("edit.output_name must end in .mp4")

    secret_paths = _find_secrets(plan)
    if secret_paths:
        errors.append("credentials must not be stored in the plan: " + ", ".join(secret_paths))

    segments = plan.get("segments", [])
    shots = plan.get("shots", [])
    asset_requests = plan.get("asset_requests", [])
    if str(plan.get("schema_version")) == "1.2" and "asset_requests" not in plan:
        errors.append("schema 1.2 requires top-level asset_requests")
    if not isinstance(segments, list) or not segments:
        errors.append("segments must be a non-empty array")
        segments = []
    if not isinstance(shots, list):
        errors.append("shots must be an array")
        shots = []

    shot_ids: set[str] = set()
    for i, shot in enumerate(shots):
        prefix = f"shots[{i}]"
        if not isinstance(shot, dict):
            errors.append(f"{prefix} must be an object")
            continue
        shot_id = shot.get("shot_id")
        if not isinstance(shot_id, str) or not shot_id:
            errors.append(f"{prefix}.shot_id must be non-empty")
        elif shot_id in shot_ids:
            errors.append(f"duplicate shot_id: {shot_id}")
        else:
            shot_ids.add(shot_id)
        if shot.get("mode") not in MODES:
            errors.append(f"{prefix}.mode must be text_to_video, image_to_video, or multimodal_to_video")
        render_mode = shot.get("render_mode", "cinematic_plate")
        if render_mode not in RENDER_MODES:
            errors.append(f"{prefix}.render_mode is invalid")
        prompt = shot.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            errors.append(f"{prefix}.prompt must be non-empty")
        elif len(prompt) > 2000:
            errors.append(f"{prefix}.prompt exceeds 2000 characters")
        on_screen_text = shot.get("on_screen_text", [])
        if not isinstance(on_screen_text, list) or any(not isinstance(item, str) or not item.strip() for item in on_screen_text):
            errors.append(f"{prefix}.on_screen_text must be an array of non-empty strings")
            on_screen_text = []
        if render_mode in {"motion_graphics", "hybrid_packaging"}:
            if not on_screen_text:
                errors.append(f"{prefix}.on_screen_text is required for text packaging")
            if shot.get("text_accuracy_required") is not True:
                errors.append(f"{prefix}.text_accuracy_required must be true for text packaging")
            if isinstance(prompt, str):
                for item in on_screen_text:
                    if item not in prompt:
                        errors.append(f"{prefix}.prompt must contain exact on-screen text: {item}")
        elif on_screen_text:
            errors.append(f"{prefix}.on_screen_text must be empty for cinematic_plate")
        if shot.get("mode") == "image_to_video" and not shot.get("first_frame_image"):
            errors.append(f"{prefix}.first_frame_image is required for image_to_video")
        reference_media = shot.get("reference_media", [])
        if not isinstance(reference_media, list):
            errors.append(f"{prefix}.reference_media must be an array")
            reference_media = []
        for j, item in enumerate(reference_media):
            media_prefix = f"{prefix}.reference_media[{j}]"
            if not isinstance(item, dict):
                errors.append(f"{media_prefix} must be an object")
                continue
            if item.get("type") not in {"video_url", "audio_url", "image_url"}:
                errors.append(f"{media_prefix}.type is invalid")
            if not isinstance(item.get("url"), str) or not item.get("url", "").startswith(("https://", "http://")):
                errors.append(f"{media_prefix}.url must be a public HTTP(S) URL")
            if not isinstance(item.get("role"), str) or not item.get("role", "").strip():
                errors.append(f"{media_prefix}.role must be non-empty")
        if shot.get("mode") == "multimodal_to_video" and not reference_media:
            errors.append(f"{prefix}.reference_media is required for multimodal_to_video")
        if not isinstance(shot.get("duration"), int) or shot.get("duration", 0) <= 0:
            errors.append(f"{prefix}.duration must be a positive integer")
        if not isinstance(shot.get("resolution"), str) or not shot.get("resolution"):
            errors.append(f"{prefix}.resolution must be non-empty")
        approval = shot.get("approval", "pending")
        if approval not in {"pending", "approved", "rejected"}:
            errors.append(f"{prefix}.approval is invalid")
        output_name = shot.get("output_name")
        if not isinstance(output_name, str) or not output_name.lower().endswith(".mp4"):
            errors.append(f"{prefix}.output_name must end in .mp4")
        elif Path(output_name).name != output_name:
            errors.append(f"{prefix}.output_name must be a filename, not a path")
        if schema_version == "1.3":
            complexity = shot.get("complexity_plan")
            if not isinstance(complexity, dict):
                errors.append(f"{prefix}.complexity_plan is required for schema 1.3")
            else:
                minimum_elements = 4 if render_mode == "cinematic_plate" else 5
                minimum_entrances = 2 if render_mode == "cinematic_plate" else 3
                numeric_rules = {
                    "phase_count": (3, 5),
                    "semantic_element_count": (minimum_elements, 10),
                    "active_motion_layers": (3, 10),
                    "depth_planes": (3, 6),
                    "camera_beats": (2, 4),
                }
                for field, (low, high) in numeric_rules.items():
                    value = complexity.get(field)
                    if not isinstance(value, int) or not low <= value <= high:
                        errors.append(f"{prefix}.complexity_plan.{field} must be {low}..{high}")
                entrances = complexity.get("entrance_families")
                if not isinstance(entrances, list) or len(set(entrances)) < minimum_entrances:
                    errors.append(f"{prefix}.complexity_plan.entrance_families needs at least {minimum_entrances} distinct items")
                materials = complexity.get("material_layers")
                if not isinstance(materials, list) or len(set(materials)) < 2:
                    errors.append(f"{prefix}.complexity_plan.material_layers needs at least 2 distinct items")
                for field in ("state_change", "transition_anchor"):
                    if not isinstance(complexity.get(field), str) or not complexity.get(field, "").strip():
                        errors.append(f"{prefix}.complexity_plan.{field} must be non-empty")
        elif schema_version == "1.4":
            complexity = shot.get("complexity_plan")
            if not isinstance(complexity, dict):
                errors.append(f"{prefix}.complexity_plan is required for schema 1.4")
            else:
                minimum_elements = 3 if render_mode == "cinematic_plate" else 4
                minimum_entrances = 1 if render_mode == "cinematic_plate" else 2
                numeric_rules = {
                    "phase_count": (3, 4),
                    "semantic_element_count": (minimum_elements, 7),
                    "active_motion_layers": (2, 4),
                    "depth_planes": (3, 5),
                    "camera_beats": (1, 2),
                    "simultaneous_support_groups": (1, 2),
                    "max_simultaneous_motion_layers_during_text": (1, 2),
                }
                for field, (low, high) in numeric_rules.items():
                    value = complexity.get(field)
                    if not isinstance(value, int) or not low <= value <= high:
                        errors.append(f"{prefix}.complexity_plan.{field} must be {low}..{high}")
                entrances = complexity.get("entrance_families")
                if not isinstance(entrances, list) or not minimum_entrances <= len(set(entrances)) <= 3:
                    errors.append(
                        f"{prefix}.complexity_plan.entrance_families needs {minimum_entrances}..3 distinct items"
                    )
                materials = complexity.get("material_layers")
                if not isinstance(materials, list) or not 2 <= len(set(materials)) <= 3:
                    errors.append(f"{prefix}.complexity_plan.material_layers needs 2..3 distinct items")
                reading_hold = complexity.get("reading_hold_seconds")
                if not isinstance(reading_hold, (int, float)) or not 1.5 <= reading_hold <= 5:
                    errors.append(f"{prefix}.complexity_plan.reading_hold_seconds must be 1.5..5")
                if complexity.get("visual_noise_level") != "low":
                    errors.append(f"{prefix}.complexity_plan.visual_noise_level must be low")
                for field in ("state_change", "transition_anchor"):
                    if not isinstance(complexity.get(field), str) or not complexity.get(field, "").strip():
                        errors.append(f"{prefix}.complexity_plan.{field} must be non-empty")
            if render_mode in {"motion_graphics", "hybrid_packaging"}:
                if len(on_screen_text) > 2:
                    errors.append(f"{prefix}.on_screen_text exceeds the schema 1.4 limit of 2 groups")
                visible_chars = sum(len(re.sub(r"\s", "", item)) for item in on_screen_text)
                if visible_chars > 18:
                    errors.append(f"{prefix}.on_screen_text exceeds the schema 1.4 hard limit of 18 visible characters")
        elif schema_version in {"1.5", "1.6"}:
            complexity = shot.get("complexity_plan")
            if not isinstance(complexity, dict):
                errors.append(f"{prefix}.complexity_plan is required for schema 1.5")
            elif prompt_profile in PROMPT_PROFILES:
                errors.extend(
                    validate_profile_complexity(
                        complexity,
                        prompt_profile,
                        render_mode,
                        on_screen_text,
                        f"{prefix}.complexity_plan",
                    )
                )
        if schema_version == "1.6":
            audio_design = shot.get("audio_design")
            if not isinstance(audio_design, dict):
                errors.append(f"{prefix}.audio_design is required for schema 1.6")
            else:
                if audio_design.get("generated_audio") != "sfx_only":
                    errors.append(f"{prefix}.audio_design.generated_audio must be sfx_only")
                if audio_design.get("music") is not False:
                    errors.append(f"{prefix}.audio_design.music must be false")
                if audio_design.get("dialogue") is not False:
                    errors.append(f"{prefix}.audio_design.dialogue must be false")
                sfx = audio_design.get("sfx")
                if not isinstance(sfx, list) or not sfx or any(not isinstance(item, str) or not item.strip() for item in sfx):
                    errors.append(f"{prefix}.audio_design.sfx must be a non-empty string array")
            if isinstance(prompt, str):
                has_no_music_clause = "不要背景音乐" in prompt or "no background music" in prompt.lower()
                if not has_no_music_clause:
                    errors.append(f"{prefix}.prompt must explicitly forbid background music")

    segment_ids: set[str] = set()
    for i, segment in enumerate(segments):
        prefix = f"segments[{i}]"
        if not isinstance(segment, dict):
            errors.append(f"{prefix} must be an object")
            continue
        segment_id = segment.get("segment_id")
        if not isinstance(segment_id, str) or not segment_id:
            errors.append(f"{prefix}.segment_id must be non-empty")
        elif segment_id in segment_ids:
            errors.append(f"duplicate segment_id: {segment_id}")
        else:
            segment_ids.add(segment_id)
        if not isinstance(segment.get("transcript_text"), str) or not segment.get("transcript_text", "").strip():
            errors.append(f"{prefix}.transcript_text must preserve non-empty source text")
        route = segment.get("route")
        if route not in ROUTES:
            errors.append(f"{prefix}.route is invalid")
        if route in {"MINIMAX_H3", "MINIMAX_H3_PACKAGING"} and segment.get("shot_id") not in shot_ids:
            errors.append(f"{prefix}.shot_id must reference a valid shot")
        if schema_version == "1.6" and plan.get("source", {}).get("input_mode") == "talking_head_video":
            start = segment.get("start_sec")
            end = segment.get("end_sec")
            if not isinstance(start, (int, float)) or not isinstance(end, (int, float)) or not 0 <= start < end:
                errors.append(f"{prefix} requires numeric start_sec < end_sec for talking_head_video")

    if not isinstance(asset_requests, list):
        errors.append("asset_requests must be an array")
        asset_requests = []
    asset_ids: set[str] = set()
    for i, request in enumerate(asset_requests):
        prefix = f"asset_requests[{i}]"
        if not isinstance(request, dict):
            errors.append(f"{prefix} must be an object")
            continue
        request_id = request.get("request_id")
        if not isinstance(request_id, str) or not request_id:
            errors.append(f"{prefix}.request_id must be non-empty")
        elif request_id in asset_ids:
            errors.append(f"duplicate request_id: {request_id}")
        else:
            asset_ids.add(request_id)
        for field in ("asset_type", "description", "reason", "delivery_spec"):
            if not isinstance(request.get(field), str) or not request.get(field, "").strip():
                errors.append(f"{prefix}.{field} must be non-empty")
        for field, known in (("shot_ids", shot_ids), ("segment_ids", segment_ids)):
            references = request.get(field, [])
            if not isinstance(references, list) or any(not isinstance(item, str) for item in references):
                errors.append(f"{prefix}.{field} must be an array of IDs")
            else:
                unknown = sorted(set(references) - known)
                if unknown:
                    errors.append(f"{prefix}.{field} contains unknown IDs: " + ", ".join(unknown))
        if request.get("status") not in ASSET_STATUSES:
            errors.append(f"{prefix}.status is invalid")
        if not isinstance(request.get("blocks_generation"), bool):
            errors.append(f"{prefix}.blocks_generation must be boolean")
        if request.get("status") == "provided" and not isinstance(request.get("resolved_path"), str):
            errors.append(f"{prefix}.resolved_path is required when status is provided")

    for i, shot in enumerate(shots):
        required = shot.get("required_asset_ids", [])
        if not isinstance(required, list) or any(not isinstance(item, str) for item in required):
            errors.append(f"shots[{i}].required_asset_ids must be an array of IDs")
            continue
        unknown = sorted(set(required) - asset_ids)
        if unknown:
            errors.append(f"shots[{i}].required_asset_ids contains unknown IDs: " + ", ".join(unknown))

    approval = plan.get("approval", {})
    if not isinstance(approval, dict):
        errors.append("approval must be an object")
    else:
        if approval.get("status", "pending") not in APPROVALS:
            errors.append("approval.status is invalid")
        approved = approval.get("approved_shots", [])
        if not isinstance(approved, list):
            errors.append("approval.approved_shots must be an array")
        else:
            unknown = sorted(set(approved) - shot_ids)
            if unknown:
                errors.append("approval.approved_shots contains unknown IDs: " + ", ".join(unknown))
    return errors


def review_markdown(plan: dict) -> str:
    route_counts = Counter(s.get("route", "UNKNOWN") for s in plan.get("segments", []))
    shots = plan.get("shots", [])
    approval = plan.get("approval", {})
    asset_requests = plan.get("asset_requests", [])
    missing_blockers = [r for r in asset_requests if isinstance(r, dict) and r.get("status") == "missing" and r.get("blocks_generation") is True]
    lines = [
        f"# {plan.get('project', {}).get('name', 'B-roll 生成方案')}",
        "",
        f"- 语义段落：{len(plan.get('segments', []))}",
        f"- MiniMax-H3 付费镜头：{len(shots)}",
        f"- 审批状态：`{approval.get('status', 'pending')}`",
        f"- 提示词版本：`{plan.get('prompt_profile', 'legacy')}`",
        f"- 已批准：{', '.join(approval.get('approved_shots', [])) or '无'}",
        f"- 素材需求：{len(asset_requests)} 项，其中缺失且阻塞生成 {len(missing_blockers)} 项",
        f"- 输入方式：`{plan.get('source', {}).get('input_mode', 'legacy')}`",
        f"- 声音策略：`{plan.get('audio_policy', {}).get('generated_audio', 'legacy')}`，背景音乐 `{plan.get('audio_policy', {}).get('music', 'legacy')}`",
        "- 路由分布：" + "；".join(f"{k} {v}" for k, v in sorted(route_counts.items())),
        "",
        "## 素材需求",
        "",
    ]
    if not asset_requests:
        lines.append("本次没有额外素材需求。")
    for request in asset_requests:
        affected = ", ".join(request.get("shot_ids", []) + request.get("segment_ids", [])) or "全局"
        lines.extend([
            f"### {request.get('request_id')} · {request.get('asset_type', 'other')}",
            "",
            f"- 状态：`{request.get('status', 'missing')}`",
            f"- 是否阻塞生成：{'是' if request.get('blocks_generation') else '否'}",
            f"- 用于：{affected}",
            f"- 需要：{request.get('description', '')}",
            f"- 原因：{request.get('reason', '')}",
            f"- 提交规格：{request.get('delivery_spec', '')}",
        ])
        if request.get("resolved_path"):
            lines.append(f"- 已关联素材：{request.get('resolved_path')}")
        lines.append("")
    lines.extend([
        "## 待审镜头",
        "",
    ])
    segment_by_shot = {s.get("shot_id"): s for s in plan.get("segments", []) if s.get("shot_id")}
    if not shots:
        lines.append("没有需要 MiniMax-H3 生成的镜头。")
    for shot in shots:
        segment = segment_by_shot.get(shot.get("shot_id"), {})
        lines.extend([
            f"### {shot.get('shot_id')} · {shot.get('title', '未命名镜头')}",
            "",
            f"- 原文：{segment.get('transcript_text', '')}",
            f"- 采用原因：{segment.get('reason', '')}",
            f"- 包装模板：{segment.get('template_id', 'NONE')}",
            f"- 生成模式：`{shot.get('mode')}`",
            f"- 画面类型：`{shot.get('render_mode', 'cinematic_plate')}`",
            f"- 规格：{shot.get('resolution')} / {shot.get('duration')} 秒",
            f"- 审批：`{shot.get('approval', 'pending')}`",
            f"- AIGC 标注：{'需要' if shot.get('aigc_disclosure_required') else '按发布规范判断'}",
        ])
        if segment.get("start_sec") is not None and segment.get("end_sec") is not None:
            lines.append(f"- 剪辑时间：{segment.get('start_sec'):.3f}s – {segment.get('end_sec'):.3f}s")
        if shot.get("audio_design"):
            lines.append("- 音效：" + "、".join(shot["audio_design"].get("sfx", [])) + "；禁止音乐和人声")
        if shot.get("first_frame_image"):
            lines.append(f"- 首帧素材：{shot.get('first_frame_image')}")
        if shot.get("on_screen_text"):
            lines.append("- 画面文字：" + " / ".join(f"“{item}”" for item in shot.get("on_screen_text", [])))
        if shot.get("required_asset_ids"):
            lines.append("- 依赖素材：" + "、".join(shot.get("required_asset_ids", [])))
        if shot.get("complexity_plan"):
            complexity = shot["complexity_plan"]
            lines.append(
                "- 复杂度："
                f"{complexity.get('phase_count')} 阶段 / "
                f"{complexity.get('semantic_element_count')} 元素 / "
                f"{complexity.get('active_motion_layers')} 动态层 / "
                f"{complexity.get('depth_planes')} 景深层 / "
                f"{complexity.get('camera_beats')} 次镜头节奏"
            )
            if str(plan.get("schema_version")) in {"1.4", "1.5"}:
                lines.append(
                    "- 清晰度预算："
                    f"同时辅助组 ≤ {complexity.get('simultaneous_support_groups')} / "
                    f"文字期动态层 ≤ {complexity.get('max_simultaneous_motion_layers_during_text')} / "
                    f"稳定阅读 ≥ {complexity.get('reading_hold_seconds')} 秒 / "
                    f"视觉噪声 `{complexity.get('visual_noise_level')}`"
                )
        lines.extend(["", "**MiniMax-H3 提示词**", "", shot.get("prompt", ""), ""])
    lines.extend([
        "## 确认方式",
        "",
        "明确回复批准的镜头编号（例如：批准 B001、B003），或明确批准全部镜头。批准方案不等同于立即生成；提交前仍需检查 dry-run 负载。",
        "",
    ])
    return "\n".join(lines)


def save_plan(path: Path, plan: dict) -> None:
    path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "review", "approve"):
        item = sub.add_parser(name)
        item.add_argument("plan", type=Path)
        if name == "review":
            item.add_argument("--output", type=Path, required=True)
        if name == "approve":
            item.add_argument("--shots", required=True, help="comma-separated IDs or all")
            item.add_argument("--confirmation", required=True)
    args = parser.parse_args()
    try:
        plan = load_plan(args.plan)
        errors = validate_plan(plan)
        if errors:
            raise ValueError("plan validation failed:\n- " + "\n- ".join(errors))
        if args.command == "validate":
            print(f"VALID: {args.plan}")
            return 0
        if args.command == "review":
            args.output.write_text(review_markdown(plan), encoding="utf-8")
            print(f"REVIEW_WRITTEN: {args.output}")
            return 0
        if args.confirmation != CONFIRMATION:
            raise ValueError(f"approval requires exact confirmation: {CONFIRMATION}")
        all_ids = [s["shot_id"] for s in plan["shots"]]
        selected = all_ids if args.shots.strip().lower() == "all" else [s.strip() for s in args.shots.split(",") if s.strip()]
        unknown = sorted(set(selected) - set(all_ids))
        if unknown:
            raise ValueError("unknown shot IDs: " + ", ".join(unknown))
        if not selected:
            raise ValueError("no shots selected")
        selected_set = set(selected)
        selected_shots = [shot for shot in plan["shots"] if shot["shot_id"] in selected_set]
        blockers = blocking_asset_requests(plan, selected_shots)
        if blockers:
            details = "; ".join(
                f"{item.get('request_id')}: {item.get('description')}（{item.get('delivery_spec')}）"
                for item in blockers
            )
            raise ValueError("approval blocked by missing required assets: " + details)
        for shot in plan["shots"]:
            if shot["shot_id"] in selected_set:
                shot["approval"] = "approved"
        approved_ids = [s["shot_id"] for s in plan["shots"] if s.get("approval") == "approved"]
        plan["approval"].update({
            "status": "approved" if set(approved_ids) == set(all_ids) else "partially_approved",
            "approved_shots": approved_ids,
            "confirmation": CONFIRMATION,
            "approved_at": datetime.now(timezone.utc).isoformat(),
        })
        save_plan(args.plan, plan)
        print("APPROVED: " + ",".join(selected))
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
