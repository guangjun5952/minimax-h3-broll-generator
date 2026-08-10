# Template complexity system v3 — balanced clarity

This file is the default packaging standard. It combines v1's restraint and text clarity with v2's temporal construction, depth, state changes, and eased camera motion. When this file conflicts with `template-complexity-v2.md`, v3 wins.

## Design objective

The viewer should understand one idea immediately, notice spatial richness second, and never need to search for the words. Richness comes from time, material, and causality—not from simultaneous decoration.

## Global balanced contract

Every MiniMax-H3 packaging shot should use:

- one semantic focus;
- 3–4 causal phases;
- 4–7 meaningful visual elements accumulated across the whole shot;
- 2–4 active motion layers across the whole shot, but no more than two simultaneous motion layers while text enters or is being read;
- 3–5 depth planes, with only one plane carrying readable text;
- two or three entrance families; one entrance family must be a calm mask, occlusion, or blur-to-sharp reveal;
- one main camera move plus one settle/reframe at most;
- two or three material families;
- one mid-shot state change;
- one motivated transition anchor;
- a final text reading hold of at least 1.5 seconds with near-locked camera and stable contrast.

## Simultaneous-density limits

- Maximum two supporting groups visible with the hero at once.
- Maximum one primary phrase group and one secondary phrase group. Prefer one phrase group.
- Maximum one accent color in text-critical shots. A muted secondary color may exist only in the background.
- Maximum one annotation gesture: one underline, one circle, or one connector—not all three.
- No particles, animated glyph walls, fake UI, tiny labels, or busy video thumbnails behind readable text.
- Background movement during the reading hold must be slow, low contrast, and under 15% visual salience.
- Do not combine camera rotation, depth arrival, particle assembly, glow pulses, and text morphing in the same phase.

## Text reliability budget

Use MiniMax-H3 typography only when all are true:

- no more than two on-screen text groups;
- each group is preferably 2–8 Chinese characters;
- total visible Chinese text is preferably 12 characters or fewer, excluding one supplied number;
- no paragraph, table, citation, interface, multi-line list, or repeated labels;
- the prompt asks for one text reveal event, not several independent text systems;
- no other glyph-like marks appear in the scene.

If the text exceeds this budget, split the beat, move secondary information into non-text objects, or route to Hyperframes. Brand names, legal wording, evidence, logos, and reusable exact typography remain deterministic.

## Default rhythm for 6–10 seconds

1. **0–22% — establish:** enter through one foreground material or reveal one meaningful environment. No readable text yet, or only the final phrase in a fully hidden mask.
2. **22–45% — build:** introduce the hero object and one supporting relationship. The camera performs its main eased move.
3. **45–72% — state change + text:** the hero changes state; the exact phrase enters once by mask, occlusion, or short depth arrival. All other motion decelerates.
4. **72–100% — resolve:** camera nearly locks; title remains sharp for at least 1.5 seconds; only one low-salience background layer and optional annotation continue.

Do not make the first second empty. Do not place the title over the busiest phase. Do not finish with an unresolved fly-through.

## Typography rules

- Use one type family appearance per shot: modern Chinese bold sans, editorial serif, or condensed numeric sans.
- Prefer a single line. Use two lines only when the approved wording cannot remain legible as one line.
- Tracking: -2% to +2%; line height: 0.98–1.08.
- Maintain generous margins and a simple silhouette around the text.
- Text must become front-facing before the reading hold.
- Directional blur may last only during the entrance and must fully disappear before reading.
- Never request distorted, liquid, extruded, fragmented, glitch, particle-built, or continuously rotating Chinese text.

## Motion rules

- Use AE-style ease-in/ease-out with one clear acceleration and one clear deceleration.
- Camera motion is subordinate to information. During the reading hold: translation under 2% frame width, scale change under 3%, rotation under 0.5 degrees.
- Parallax comes from depth-separated non-text objects; the text plane remains stable.
- One foreground occlusion may bridge the transition. Avoid repeated wipes.
- Supporting objects enter from different depths or masks, but never all from different directions at once.

## Color and material rules

- Choose one base: `dark_archive`, `editorial_paper`, `white_diorama`, or `live_information`.
- Use off-white/black as the primary contrast pair.
- Use one restrained accent: red, muted blue, mint, or amber.
- Grain, grid, fibers, and vignette must remain subtle and must not cross the title at high contrast.
- Avoid neon rainbow gradients, excessive bloom, chrome-everywhere, dense holograms, and multiple emissive surfaces.

## Template-specific balance

### T01 / T02 / T03 — statement, concept, number

- One title or number, one supporting object, one annotation, one foreground/background material.
- Reveal the supporting object first, then the text once. Hold the result.
- Never surround the title with multiple screens, particles, or moving glyphs.

### T04 / T15 / T16 — evidence and archive

- Real evidence stays readable and nearly locked.
- Use one page travel, one highlight, and one linked supplied image/logo at most.
- Source text, citations, names, and portraits must not be synthesized.

### T05 / T07 / T14 / T20 — relation and structure

- Prefer 2–3 nodes in one clip. Reveal sequentially.
- Only the main title or short node labels may be readable; convert secondary labels into shapes, colors, or icons.
- One branch or comparison changes state; the camera settles on the completed relation.

### T06 / T13 — character and reaction

- One character, one action, one short phrase or bubble, and up to two non-text feedback objects.
- Character motion decelerates before the phrase appears.
- Do not add crowds, multiple speech bubbles, or decorative room screens.

### T08 / T10 — A-roll overlay and takeover

- True-alpha output stays deterministic.
- For H3 full-frame composites, use one takeover card or no more than two keyword strips.
- Preserve the speaker's face and reserve a quiet text-safe region.

### T09 / T12 / T17 / T21 — spatial, assembly, mechanism

- Use four or five depth planes, but only three meaningful objects may dominate at one time.
- One continuous camera curve, one occlusion, one state change.
- Keep all readable text on a stable front plane; mechanisms and parallax happen behind or beside it.

### T11 / T18 / T19 — overlap, map, timeline

- One selected condition, location, or generation per clip.
- Supporting fields or nodes may accumulate, but dim after their role is understood.
- Exact places, dates, quantities, and sourced relationships remain deterministic.

## Prompt construction rule

Write a time-coded continuous-shot choreography. For every phase, state what enters, what changes, and which motion decelerates before the title appears. Explicitly declare the text-safe zone, reading hold, simultaneous-motion limit, low-salience background, and one transition anchor.

End packaging prompts with a clarity clause adapted from:

`文字出现前其他运动明显减速；文字稳定、正对镜头、高对比停留至少1.5秒，阅读期间最多保留两层低速运动。只允许白名单文字，不要任何字符状纹理、装饰小字、伪界面、粒子文字、霓虹堆叠、强光穿过文字、持续旋转、闪烁或跳帧。`

## Automatic fallback

Route away from H3 packaging when any of these is required:

- more than two independent text groups;
- more than 12 Chinese characters visible at once;
- exact brand name, logo, legal wording, citation, evidence, date, parameter, or table;
- true alpha, editable text, reusable template output, or frame-accurate typography;
- more than three labeled nodes in one clip.

Use Hyperframes for deterministic typography, or use H3 to generate a clean no-text motion plate and composite exact text afterward.
