# Prompt versions

All three profiles share the same audio rule: generate no music, melody, beat, singing, dialogue, narration, or other voice. Request only named action-synchronous foley and restrained environmental sound, and record `audio_design.generated_audio: sfx_only` in schema 1.6 plans.

The skill supports three prompt profiles. The assistant must ask the user to choose one before transcript segmentation, template routing, prompt writing, or plan creation unless the user already named a profile in the same request.

## Choice prompt

Ask one concise question:

`这次使用哪一种提示词版本：v1 简洁清晰、v2 丰富动效，还是 v3 平衡清晰（推荐）？`

Do not silently default. Do not create three parallel plans unless the user explicitly requests a comparison.

## `v1_simple` — v1 简洁清晰

Choose when text accuracy, calm pacing, sparse composition, or low regeneration risk matters most.

- One text group, preferably 2–8 Chinese characters; hard limit 12 visible characters.
- Three phases.
- Three to five meaningful elements across the shot.
- Two or three motion layers, with one low-speed layer during text reading.
- Three or four depth planes.
- One camera beat.
- One supporting group visible with the hero.
- At least 1.8 seconds stable reading hold.
- Low visual noise, one contrast pair, one accent, no particle-built text.

Read [template-complexity-v1-simple.md](template-complexity-v1-simple.md).

## `v2_rich` — v2 丰富动效

Choose when the user explicitly prioritizes spatial spectacle, higher information density, layered motion, and model capability display, and accepts higher typography QA/regeneration risk.

- Up to three text groups; hard limit 28 visible characters.
- Three to five phases.
- Five to ten meaningful elements across the shot.
- Three to eight active motion layers; at most three during text.
- Three to six depth planes and two to four camera beats.
- Up to three supporting groups visible with the hero.
- At least 1.2 seconds stable reading hold.
- Medium visual noise; complexity unfolds over time.

Read [template-complexity-v2.md](template-complexity-v2.md).

## `v3_balanced` — v3 平衡清晰（推荐）

Choose when the user wants richer motion than v1 without v2's frequent clutter and text failures.

- Prefer one text group, maximum two; hard limit 18 visible characters.
- Three or four phases.
- Four to seven meaningful elements across the shot.
- Two to four active motion layers; at most two during text.
- Three to five depth planes and one or two camera beats.
- Up to two supporting groups visible with the hero.
- At least 1.5 seconds stable reading hold.
- Low visual noise and one restrained accent.

Read [template-complexity-v3-balanced.md](template-complexity-v3-balanced.md).

## Plan recording

Record the selected value at top level:

```json
"prompt_profile": "v3_balanced"
```

Allowed values are exactly `v1_simple`, `v2_rich`, and `v3_balanced`. Use schema `1.6` for new plans; schema `1.5` remains supported for legacy plans. The validator enforces each profile's complexity and text budget.

## Switching versions

Changing the profile after prompts exist invalidates those prompts and their approval. Rewrite the affected prompts, update every `complexity_plan`, reset plan and shot approvals to `pending`, regenerate the review, and run dry-run again.
