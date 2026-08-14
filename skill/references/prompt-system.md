# MiniMax-H3 prompt system

## Choose the prompt contract first

- `motion_graphics`: typography is the main subject.
- `hybrid_packaging`: exact typography plus one supporting visual/metaphor share the shot.
- `cinematic_plate`: action/environment is the subject and no readable text appears.

Never write a cinematic-plate prompt for a segment classified as text packaging.

Read [prompt-versions.md](prompt-versions.md), confirm the plan's `prompt_profile`, and load the matching complexity reference before composing prompts. Never combine budgets from different versions.

## Packaging prompt order

Write one compact Chinese paragraph in this order:

1. **Contract** — `一个完整的6秒16:9高级中文信息包装动效镜头，不是写实电影镜头`.
2. **Exact text whitelist** — quote every allowed string and state that no other text may appear.
3. **Template composition** — hierarchy, alignment, safe area, maximum line count, supporting groups.
4. **Typography appearance** — Chinese editorial serif/sans/condensed-number appearance; never promise a local font file.
5. **Spacing/readability** — tracking, line height, contrast, front-facing reading hold.
6. **Materials** — dark archive or editorial paper, real fibers, grain, grid, restrained accents.
7. **Entrance choreography** — follow the selected profile's entrance and text-reveal budget.
8. **Camera/depth** — follow the selected profile's camera budget; text stays on a stable front plane and no large motion occurs during the reading hold.
9. **End state** — stable and fully readable.
10. **Avoid clause** — no invented words, misspellings, duplicated text, logos, watermarks, UI, flicker, jump cuts, clutter.
11. **Audio contract** — name one or more synchronized foley/environment sounds, then forbid background music, melody, beat, singing, speech, dialogue, and voice-over.

Before the avoid clause, describe the profile-specific number of normalized time phases, active motion layers, state change, and transition anchor. Explicitly state that other motion decelerates before the text appears and obey the profile's reading-motion limit.

Exact-text clause pattern:

`画面中只允许出现以下文字，并且必须逐字逐符号一致：“用AI做”“复杂镜头”。不得出现任何其他汉字、英文、数字、字幕、说明、Logo或水印。`

Typography shots require post-generation visual/OCR review. A spelling, glyph, duplication, or invented-copy error is a failed render, not an acceptable style variation.

## Cinematic prompt order

Write the final prompt as one compact paragraph in this order:

1. **Shot contract** — one continuous 16:9 shot and intended duration.
2. **Primary subject** — identity, material, shape, wardrobe, or object properties.
3. **Action** — one primary action plus at most one secondary change.
4. **Environment** — location, spatial organization, background activity.
5. **Composition** — shot size, subject position, negative-space reservation.
6. **Depth** — foreground, midground, background and occlusion behavior.
7. **Camera** — one eased path; up to three compatible instructions.
8. **Light/color/material** — choose one project theme.
9. **Temporal behavior** — calm start, readable hold, controlled end state.
10. **Avoid clause** — prohibit text, logos, watermarks and visual defects.
11. **Audio contract** — allow only restrained diegetic ambience and action-synchronous foley; forbid every form of music and speech.

## Camera vocabulary

Preferred official-style directives:

- `[推进]`, `[拉远]`
- `[左移]`, `[右移]`
- `[左摇]`, `[右摇]`
- `[上升]`, `[下降]`
- `[上摇]`, `[下摇]`
- `[变焦推近]`, `[变焦拉远]`
- `[跟随]`, `[固定]`

Use no more than three in one bracket. Prefer one continuous path over sequential reversals. Do not combine large pan, zoom, and rotation during a readable hold.

## Template-derived prompt patterns

For T11–T21, load [extended-template-library.md](extended-template-library.md) and copy its structural rules into the prompt. Do not compress a multi-scene T12, T18, T19, or T21 sequence into one six-second montage; generate one semantic phase per clip.

### T01 kinetic statement

Near-black painted-paper background with a very low-contrast grid. Large off-white Chinese editorial title, maximum two lines, slightly tight tracking and 0.98–1.08 line height. Reveal semantic phrases with soft mask/blur, then draw exactly one restrained red underline or circle. No ornamental microcopy.

### T02 concept hero

Center one huge exact concept, maximum six Chinese characters, with one supporting object or surreal metaphor slightly low behind/below it. Use a dark archive/research-paper background, subtle grid and grain, off-white text, one muted blue or red accent. Title settles before the reading hold; hero has gentle independent parallax. No auto-generated English eyebrow.

### T03 number impact

One supplied number dominates the frame in condensed sans typography. Unit and one short conclusion are smaller. Reveal by clean count/particle convergence, then hold completely sharp. Never invent a number or source.

### T05 process plate

Show two to four visually distinct nodes in one clear reading direction. For packaging mode, include only the exact short node labels and simple meaningful arrows; for cinematic mode, omit all text and reserve label zones.

### T06 character scene

Show one hero cutout/collage performing one concrete action, plus two or three exact short feedback labels. Highlight only one. Do not fabricate testimonials or comments.

### T08 fullscreen takeover

Generate only the full-screen takeover state unless a source talking-head frame/video is explicitly supplied for a full-frame composite. H3 must not be promised as a true-alpha overlay renderer.

### T09 parallax stage

Specify foreground occluder, midground support cards, hero, background phrase/texture, and exact core statement. Use continuous eased lateral movement or micro-dolly. Perspective blur/rotation lasts only 12–16 frames; the core statement becomes near-front-facing and sharp for at least 45 frames.

### T10 keyword strips

Keep as Hyperframes for a transparent deliverable. If the user explicitly accepts a full-frame composite, supply the talking-head image/video and allow only 2–3 exact paper-strip phrases, never more than four simultaneously.

### T11–T21 prompt anchors

- T11: centered subject, sequential translucent overlaps, paper condition tabs, dark spotlight.
- T12: high-key white 3D diorama, one spatial sub-scene, mint operational accents, eased exhibition camera.
- T13: one low-poly speaker, one exact comic bubble, readable screen-space hold.
- T14: mirrored two-sided nodes, supplied central logo, dashed branches, factual outcome only.
- T15: supplied source page as evidence layer, one highlight, supplied logos/photos, file-desk parallax.
- T16: supplied portrait archive card, exact identity labels, one mint scan, blueprint takeover.
- T17: referenced component-to-product assembly, meaningful stagger, dark studio, smooth pull-back.
- T18: supplied dossier/map data, sequential beacons, supplied information cards, restrained map drift.
- T19: supplied names/dates/images, one timeline generation or transition per clip, current node emphasized.
- T20: one/two image nodes, semantic relation word, four-to-six supplied branches, nearly locked camera.
- T21: supplied product plus one causal mechanism phase, engineering-paper waveform or dark cutaway topology, exact sourced variables, continuous direction and stable final measurement.

## Cinematic avoid clause

Append and adapt:

`画面中不要出现任何可读文字、字幕、数字、Logo、水印、网页界面或品牌标识；不要多余肢体、畸形手指、重复主体、突变镜头、闪烁、跳帧、快速剪辑或无意义装饰。`

Append this audio clause to every generated shot:

`声音只允许与画面动作同步的拟音和克制的现场环境声；不要背景音乐、旋律、节拍、歌曲、歌声、对白、旁白或任何人声。`

## Packaging avoid clauses

- v1: `标题正对镜头、高对比停留至少1.8秒，阅读期间仅保留一层低速背景运动。只允许白名单文字；不要字符状纹理、粒子文字、伪界面、霓虹、强光穿字、持续旋转、闪烁或跳帧。`
- v2: `核心文字正对镜头、高对比停留至少1.2秒，阅读期间最多保留三层低速运动。只允许白名单文字；复杂度按时间错峰展开，不要乱码、重复文字、持续扭曲、强光穿字、闪烁或跳帧。`
- v3: `文字出现前其他运动明显减速；文字稳定、正对镜头、高对比停留至少1.5秒，阅读期间最多保留两层低速运动。只允许白名单文字；不要字符状纹理、粒子文字、霓虹堆叠、强光穿字、持续旋转、闪烁或跳帧。`

## Prompt checks

- Maximum 2000 characters.
- One shot, not a montage or storyboard.
- One primary subject.
- The plan records exactly one valid `prompt_profile` and all shots obey its budgets.
- The phase, element, motion, entrance, depth, material, camera, supporting-group, text-group, character, noise, and reading-hold values validate under schema `1.6` for new plans.
- At least one state change after the initial reveal.
- Packaging prompt has a non-empty exact-text whitelist and forbids every other word.
- Do not claim the model can load an exact local font; describe the font appearance and enforce visual QA.
- No evidence fabrication.
- Every required external asset is provided, linked, or explicitly waived with a metaphorical fallback.
- No contradictory lighting or camera instructions.
- Describe the end state so the clip does not collapse into random motion.
- The prompt contains the no-music audio clause and the shot records an `sfx_only` audio design.
