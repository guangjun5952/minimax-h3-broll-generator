# B-roll plan schema

## Top-level object

```json
{
  "schema_version": "1.6",
  "prompt_profile": "v3_balanced",
  "project": {
    "name": "project-name",
    "aspect_ratio": "16:9"
  },
  "production": {
    "aspect_ratio": "16:9",
    "resolution": "2K",
    "duration": 6,
    "language": "zh-CN"
  },
  "api": {
    "base_url": "https://api.minimaxi.com",
    "model": "MiniMax-H3",
    "prompt_optimizer": false,
    "aigc_watermark": false
  },
  "approval": {
    "status": "pending",
    "approved_shots": []
  },
  "source": {
    "input_mode": "transcript",
    "video_path": null,
    "transcript_path": null,
    "transcription_backend": null,
    "timebase": "seconds"
  },
  "audio_policy": {
    "generated_audio": "sfx_only",
    "music": "forbidden",
    "dialogue": "forbidden",
    "preserve_source_speech": true,
    "sfx_gain_db": -18
  },
  "edit": {
    "enabled": false,
    "broll_mode": "fullscreen_replace",
    "transition_sec": 0.12,
    "output_name": "final-cut.mp4"
  },
  "asset_requests": [],
  "segments": [],
  "shots": []
}
```

## Segment object

```json
{
  "segment_id": "S001",
  "order": 1,
  "start_sec": null,
  "end_sec": null,
  "transcript_text": "Exact transcript text",
  "route": "A_ROLL",
  "reason": "Why this route adds or preserves value",
  "template_id": "NONE",
  "visual_intent": "What the viewer should understand",
  "shot_id": null
}
```

Allowed routes: `A_ROLL`, `REAL_EVIDENCE`, `EXISTING_MEDIA`, `HYPERFRAMES`, `MINIMAX_H3_PACKAGING`, `MINIMAX_H3`.

## Asset request object

```json
{
  "request_id": "R001",
  "segment_ids": ["S003"],
  "shot_ids": ["B001"],
  "asset_type": "product_image",
  "description": "Clean product render from front and 3/4 view",
  "reason": "Required to preserve exact product identity",
  "delivery_spec": "Transparent PNG, longest side >= 2000 px",
  "status": "missing",
  "blocks_generation": true,
  "resolved_path": null
}
```

Allowed statuses: `missing`, `provided`, `waived`, `not_needed`.

Use the categories in [asset-intake.md](asset-intake.md). A provided request must have a non-empty `resolved_path`. A selected shot cannot be approved or generated while a linked request has `status: missing` and `blocks_generation: true`.

## Generatable shot object

For `MINIMAX_H3_PACKAGING` or `MINIMAX_H3`, add a corresponding item to `shots` and set the segment's `shot_id`:

```json
{
  "shot_id": "B001",
  "segment_ids": ["S003"],
  "mode": "text_to_video",
  "render_mode": "hybrid_packaging",
  "template_id": "T09_3D_PARALLAX_CHARACTER_STAGE",
  "theme": "dark_archive",
  "on_screen_text": ["输出可以更快", "不等于判断更准"],
  "text_accuracy_required": true,
  "required_asset_ids": ["R001"],
  "complexity_plan": {
    "phase_count": 4,
    "semantic_element_count": 7,
    "active_motion_layers": 4,
    "depth_planes": 5,
    "entrance_families": ["occlusion_reveal", "depth_arrival", "line_draw"],
    "camera_beats": 2,
    "material_layers": ["animated_paper", "hero_asset", "foreground_card"],
    "state_change": "support cards connect and one becomes selected",
    "transition_anchor": "foreground document edge",
    "simultaneous_support_groups": 2,
    "max_simultaneous_motion_layers_during_text": 2,
    "reading_hold_seconds": 1.5,
    "visual_noise_level": "low"
  },
  "prompt": "Final API prompt under 2000 characters",
  "first_frame_image": null,
  "reference_media": [],
  "duration": 6,
  "resolution": "2K",
  "output_name": "B001-concept-hero.mp4",
  "aigc_disclosure_required": false,
  "audio_design": {
    "generated_audio": "sfx_only",
    "music": false,
    "dialogue": false,
    "sfx": ["纸张展开声", "克制的环境底噪"]
  },
  "approval": "pending"
}
```

Allowed modes: `text_to_video`, `image_to_video`, `multimodal_to_video`.

Allowed render modes:

- `motion_graphics` — typography is the primary subject.
- `hybrid_packaging` — exact typography and one supporting visual/metaphor share the shot.
- `cinematic_plate` — no readable text; action/environment is the subject.

Schema 1.3 requires `complexity_plan` for every generatable shot. Packaging shots require 3–5 phases, 5–10 semantic elements, at least three active motion layers, three depth planes, three entrance families, two camera beats, two material layers, a non-empty state change, and a transition anchor. Cinematic plates may use four semantic elements and two entrance families, but retain the other temporal requirements.

Schema 1.4 is the legacy balanced standard. Packaging shots require 3–4 phases, 4–7 semantic elements accumulated over time, 2–4 active motion layers, 3–5 depth planes, 2–3 entrance families, one or two camera beats, 2–3 material layers, no more than two simultaneous support groups, no more than two simultaneous motion layers during text, a reading hold of at least 1.5 seconds, `visual_noise_level: "low"`, a state change, and a transition anchor.

Schema 1.6 is the default for new plans. It retains the schema 1.5 prompt-profile budgets and adds `source`, `audio_policy`, `edit`, timestamp validation for talking-head video, and per-shot `audio_design`. Existing schema 1.3–1.5 plans remain valid as legacy plans. Read [video-input-and-editing.md](video-input-and-editing.md) for the complete video workflow.

Every schema 1.6 prompt must explicitly forbid background music. Each shot must set `audio_design.generated_audio` to `sfx_only`, set `music` and `dialogue` to `false`, and name at least one intended sound effect. The final editor preserves source speech and mixes only approved generated foley/environment sounds.

For `motion_graphics` and `hybrid_packaging`, `on_screen_text` must be a non-empty string array, every string must appear verbatim in `prompt`, and `text_accuracy_required` must be `true`. For `cinematic_plate`, `on_screen_text` must be empty or omitted.

`first_frame_image` may be a public URL, a `data:image/...` URL, or a local JPG/JPEG/PNG/WebP under 20 MB. Local files are encoded to a data URL by the API script.

For秘塔多模态生视频, set `mode` to `multimodal_to_video` and add one or more public reference files:

```json
"reference_media": [
  {
    "type": "video_url",
    "url": "https://example.com/reference.mp4",
    "role": "reference_video"
  },
  {
    "type": "audio_url",
    "url": "https://example.com/reference.mp3",
    "role": "reference_audio"
  }
]
```

Allowed reference types are `video_url`, `audio_url`, and `image_url`. URLs must be public HTTP(S) addresses. When reference media is present, the request ratio defaults to `adaptive` unless the shot provides an explicit `ratio`.

## Approval states

- Plan: `pending`, `approved`, `partially_approved`, `rejected`.
- Shot: `pending`, `approved`, `rejected`.
- Actual generation selects only shots marked `approved` and listed in `approval.approved_shots`.

Do not manually claim approval. Use `scripts/plan_tool.py approve` only after explicit user authorization.
