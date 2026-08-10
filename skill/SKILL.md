---
name: minimax-broll-generator
description: Analyze spoken-word transcripts, identify semantic beats that need B-roll, distinguish text-led motion graphics from cinematic footage and factual evidence, match Guangjun T01–T21 packaging templates, apply balanced v3 clarity limits for reliable typography and restrained motion, audit required logos, product media, UI recordings, proof documents, and reference assets, write MiniMax-H3 prompts, create an approval plan, and only after explicit approval generate videos. Use when the user asks to拆解口播、规划B-roll、匹配包装模板、提高文字准确率、平衡简洁与丰富、索取配画面素材、生成带文字包装动画、调用MiniMax-H3，或批量生成口播配画面。
---

# MiniMax-H3 B-roll Generator

Turn a transcript into an approval-gated B-roll production plan. Preserve the visual grammar of Guangjun's T01–T21 templates, identify every external asset needed for truthful production, and let MiniMax-H3 generate either a complete text-led packaging shot or a cinematic moving-image plate.

## Non-negotiable gate

- Never submit a paid API request before the user has reviewed the shot list and explicitly approved specific shot IDs.
- Never interpret “continue”, “looks good”, silence, or approval of the workflow as approval to generate videos.
- Require all three conditions for a real API call:
  1. The current conversation contains explicit approval for named shot IDs or “all shots”.
  2. `plan.approval.status` and each selected shot's approval status are `approved`.
  3. `scripts/minimax_h3.py` is invoked with `--approved`.
- Never approve or submit a shot while a linked required asset is still marked `missing`.
- API keys must come only from `MINIMAX_API_KEY`. Never store a key in a plan file, prompt, review, manifest, or source code.

## Required references

- Read [template-routing.md](references/template-routing.md) before classifying or styling shots.
- Read [extended-template-library.md](references/extended-template-library.md) whenever T11–T21 may apply.
- Read [template-complexity-v3-balanced.md](references/template-complexity-v3-balanced.md) before writing any MiniMax-H3 packaging shot. It combines v1 clarity with v2 temporal depth and overrides the v2 density targets. Read v2 only when auditing or repairing an older v2 plan.
- Read [asset-intake.md](references/asset-intake.md) before asking for, recording, or validating external assets.
- Read [prompt-system.md](references/prompt-system.md) before writing prompts.
- Read [plan-schema.md](references/plan-schema.md) before creating or editing a plan.
- Read [minimax-api.md](references/minimax-api.md) before any API operation or troubleshooting.

## Workflow

### 1. Segment the transcript

- Split by semantic beat, not punctuation alone.
- Prefer 3–10 second beats. Keep a longer sentence intact when splitting would destroy meaning.
- Preserve the exact transcript text for every segment.
- If timestamps are absent, use ordered segment IDs and leave times `null`; do not invent precise timestamps.

### 2. Decide whether a visual is needed

Assign every segment one route:

1. `A_ROLL` — personal judgment, emotional turn, caveat, direct address, or a line whose credibility depends on the speaker.
2. `REAL_EVIDENCE` — product UI, article, paper, source, chart, quotation, logo, or factual proof. Never fabricate these with AIGC.
3. `EXISTING_MEDIA` — a real product/person/place/process already present in the user's library.
4. `HYPERFRAMES` — deterministic typography/evidence/compositing that must be exact, editable, transparent, or tied to real UI.
5. `MINIMAX_H3_PACKAGING` — the beat is best communicated by a complete T01–T21-style text-led editorial motion-graphics shot, with exact approved on-screen words and supporting visual material.
6. `MINIMAX_H3` — physical action, atmosphere, conceptual metaphor, environment, role scene, transition plate, or a clean moving hero subject where text is not the primary information carrier.

Do not force B-roll onto every sentence. A segment needs B-roll only when the visual adds information, clarifies a process, provides proof, establishes context, or creates a necessary pacing reset.

### 3. Route through T01–T21

- Choose one `template_id` or `NONE` for each non-A-roll segment.
- Respect the fallback rules in [template-routing.md](references/template-routing.md).
- First decide the primary information carrier: `TEXT_PACKAGING`, `CINEMATIC_PLATE`, `REAL_EVIDENCE`, or `A_ROLL`.
- Prefer `MINIMAX_H3_PACKAGING` for a hook, central concept, short conclusion, verified number, simple relation, chapter overview, or parallax statement whose meaning would be lost without visible words.
- Use `MINIMAX_H3` only when action, place, object, atmosphere, or spatial behavior carries the meaning without typography.
- Keep brand marks, quotations, citations, product UI, long evidence, exact charts, and true-alpha overlays in Hyperframes or real capture.

### 4. Audit and request assets

- Inspect all user-supplied files and known library paths before asking for anything.
- For every non-A-roll segment, identify whether it needs a talking-head plate, product video/image, UI recording, logo, evidence document, reference image, portrait, map data, timeline data, diagram topology, technical specifications, font, brand guide, or background plate.
- Add every needed item to top-level `asset_requests` using [plan-schema.md](references/plan-schema.md).
- Group missing requests into required blockers and optional fidelity improvements. Ask once, concisely, with the affected segment/shot, reason, and acceptable format.
- Never use MiniMax-H3 to fabricate a missing proof source, real product result, UI, logo, historical portrait, location claim, chronology, or technical relationship.
- If the user explicitly waives a required asset, change the concept to an obvious metaphor and require AIGC disclosure.

### 5. Write the generation prompt

- Write one continuous shot per generated clip; do not describe a montage.
- A continuous packaging shot should contain 3–4 causal phases, a mid-shot state change, and a resolved end state. Do not reduce it to a static poster reveal or inflate it into simultaneous spectacle.
- Describe subject, action, environment, composition, depth, camera path, lighting, materials, color, timing, and end state.
- Use at most three compatible camera instructions.
- For `cinematic_plate`, create clean negative space and explicitly forbid readable text.
- For `motion_graphics` or `hybrid_packaging`, declare the exact `on_screen_text`, hierarchy, position, font appearance, tracking, line height, colors, material layers, one text entrance, a reading hold of at least 1.5 seconds, a subordinate camera curve, and the end state. Explicitly forbid every other word and every glyph-like background texture.
- Keep H3 typography within the v3 text budget: preferably one text group, no more than two groups, and preferably no more than 12 Chinese characters visible at once. Otherwise split the shot, generate a no-text plate, or route to Hyperframes.
- Never ask H3 to invent supporting copy. All visible wording must come from the transcript or user-approved structured data.
- When a supplied image is essential to composition or identity, prefer `image_to_video` and link its asset request; do not substitute a text-only approximation.
- When public reference video, audio, or image URLs are essential, use `multimodal_to_video` with `reference_media`; keep identity-critical real assets out of text-only approximation.
- Keep the final API prompt under 2000 characters.
- For `MiniMax-H3` v2, default to 16:9, 2K, 6 seconds unless the user changes the production settings. V2 accepts only 768P or 2K.

### 6. Create the approval artifacts

Create both:

- `broll-plan.json` following [plan-schema.md](references/plan-schema.md).
- `broll-review.md` generated by the review tool.

Validate and render the review:

```bash
python3 scripts/plan_tool.py validate broll-plan.json
python3 scripts/plan_tool.py review broll-plan.json --output broll-review.md
```

Show the user the recommended route, reason, prompt, mode, duration, resolution, and estimated number of paid generations. Stop and wait for approval.

### 7. Record explicit approval

Only after the user explicitly approves named shots, run:

```bash
python3 scripts/plan_tool.py approve broll-plan.json \
  --shots B001,B003 \
  --confirmation CONFIRM_MINIMAX_H3_COST
```

Use `--shots all` only when the user explicitly approves all generatable shots. Re-run `review` and show the approved subset before submission when approval wording is ambiguous.

### 8. Dry-run before spending

Always inspect the exact outgoing payloads first:

```bash
python3 scripts/minimax_h3.py broll-plan.json \
  --output-dir generated-broll \
  --dry-run
```

Dry-run does not require an API key and never accesses the network.

### 9. Generate approved videos

After the dry-run is correct and the approval remains valid:

```bash
python3 scripts/minimax_h3.py broll-plan.json \
  --output-dir generated-broll \
  --approved
```

The script submits sequentially, polls task status, downloads results, and writes `generation-manifest.json`. `MiniMax-H3` uses v2; non-H3 legacy models retain the v1 path. Report failures without silently retrying a different model or changing prompts.

## Quality rules

- One primary semantic focus per shot, with 4–7 meaningful visual elements accumulated across time; no more than two supporting groups visible simultaneously.
- Use 2–4 active motion layers, 3–5 depth planes, 2–3 entrance families, one main camera move plus an optional settle/reframe, 2–3 material layers, and one motivated transition anchor.
- During text entrance and reading, allow at most two simultaneous low-speed motion layers. Camera rotation, large zoom, particles, bright pulses, and extra card entrances stop before the text hold.
- Prefer one base material family, one contrast pair, and one restrained accent color. Avoid neon stacks, multiple emissive surfaces, glyph walls, fake UI, and animated thumbnail grids behind text.
- High-density templates should use a deliberately composed image-to-video first frame or supplied real media whenever identity, evidence, or layout matters.
- Favor editorial paper, dark archive, real material texture, controlled red annotation, and restrained blue accents.
- Keep the reading zone stable. Avoid constant rotation, elastic camera motion, and linear robotic pans.
- Use continuous eased camera movement and layered depth for T09-derived shots.
- Do not add decorative English, fake parameters, fake research, fake product screens, or meaningless microcopy.
- A text-led shot must contain at least one exact on-screen phrase and keep it sharp, near-front-facing, high contrast, and still enough to read for at least 1.2 seconds.
- MiniMax-H3 cannot guarantee exact local font files or error-free Chinese glyphs. Mark typography shots for text QA; reject and regenerate misspelled, duplicated, or invented words. Use Hyperframes when exact text is legally, factually, or brand-critical.
- Do not generate identifiable people without appropriate permission.
- Flag any shot that could be mistaken for documentary evidence as `aigc_disclosure_required: true`.

## Failure handling

- If `MiniMax-H3` is rejected by the endpoint, stop and show the exact API response. Do not automatically substitute another model.
- If H3 rejects a TokenPlan/Credit key, require a pay-as-you-go interface key with H3 access before retrying.
- Override only when the user supplies a valid replacement: `MINIMAX_VIDEO_MODEL` or plan-level `api.model`.
- If a task fails moderation, preserve the failed task record and ask the user before materially changing the concept.
- If the download URL expires, retrieve the file metadata again using the existing `file_id`; do not regenerate the video.
