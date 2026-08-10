# T01–T21 routing for AIGC B-roll

## Core rule

Route by the shot's primary information carrier, not by the fact that it is called B-roll:

- `TEXT_PACKAGING`: words, numbers, or a compact relationship are the main idea → `MINIMAX_H3_PACKAGING` when generative typography is acceptable, otherwise `HYPERFRAMES`.
- `CINEMATIC_PLATE`: action, place, object, atmosphere, or spatial behavior carries the idea → `MINIMAX_H3`.
- `REAL_EVIDENCE`: source accuracy carries the idea → real capture or existing media.
- `A_ROLL`: face, credibility, direct address, or emotion carries the idea → keep the speaker.

| Template | Use from transcript | MiniMax-H3 packaging role | Keep deterministic |
|---|---|---|---|
| T01 Kinetic Statement | conclusion, reversal, memorable sentence | complete dark-archive kinetic typography, one red underline/circle, phrase-by-phrase reveal | brand/legal wording or reusable editable text |
| T02 Concept Hero | first introduction of one concept | complete centered concept hero: huge exact concept + one supporting object/metaphor | brand-critical concept names |
| T03 Number Impact | verified number, percentage, ranking | complete big-number animation when the value is supplied and short | charts, long units, sourced statistics requiring perfect accuracy |
| T04 Evidence Excerpt | paper, article, source, product proof | do not synthesize evidence; at most generate a neutral background | quotations, sources, study pages, screenshots, evidence |
| T05 Relation Flow | 2–4-step process, contrast, cause/effect | complete simple flow packaging with exact short node labels | complex diagrams, dense arrows, probabilities, exact topology |
| T06 Character Feedback | role, user, case, reaction | hybrid collage with one hero and 2–3 exact short labels | fabricated testimonials/comments or identifiable people without permission |
| T07 Chapter Sequence | 3–5 distinct stages | overview or one chapter card per clip; short exact labels only | long instructional bodies and multi-screen exact continuity |
| T08 Overlay → Fullscreen | talking head followed by structural expansion | full-screen takeover state may be generated; direct full-frame composite only if speaker plate is supplied | transparent overlay, source-media continuity, true alpha, dense list text |
| T09 3D Parallax Stage | personified concept, hero subject, ability/limit | complete hybrid packaging with depth-separated hero, exact statement and perspective text entrance | more than three support cards or text that must stay exact across cuts |
| T10 Keyword Strips | 0–5 essential phrases over A-roll | no true-alpha H3 output; optionally generate a full-frame composite only with user approval | transparent paper-strip asset and editable exact words |
| T11 Audience Overlap | conditions/audiences that must overlap | complete dark spotlight + translucent overlap packaging | exact branded icons |
| T12 White Diorama System | organizations, projects, allocation, multi-part systems | one white-diorama sub-scene per H3 clip | real UI, company structure, exact role data |
| T13 Low-poly Dialogue | reported conversation, reply, refusal, debate | low-poly reenactment plus a short exact bubble | fabricated quotes, real-person impersonation |
| T14 Split Comparison | open/closed, old/new, two camps | simple two-sided relationship packaging | logos, product identity, factual outcome |
| T15 Evidence Desk | article/source plus logos or product proof | background/file-room motion only when needed | all source text, logos, proof screenshots |
| T16 Biography Blueprint | person profile leading to legacy/system | blueprint expansion or non-factual atmosphere | portraits, names, titles, historical evidence |
| T17 3D Product Assembly | components assembling into a product | primary use case for I2V/T2V physical assembly | exact industrial geometry without references |
| T18 Geospatial Network | locations, suppliers, origin, global network | map atmosphere and card movement | exact places, logos, relationships, evidence |
| T19 Tech Evolution | generations, dates, competing paths | one generation/transition per clip | chronology, product images, dates, outcomes |
| T20 Branching Taxonomy | core-to-capabilities, stack, category tree | simple 2–6 branch packaging | dense or exact topology |
| T21 Technical Mechanism | product principle, energy/signal flow, protocol, sensing and measured output | one mechanism phase per clip; product-led technical packaging | real product/UI, technical values, cutaway, exact topology and sourced curves |

Read [extended-template-library.md](extended-template-library.md) for full composition, typography, motion, texture, transition, and asset rules for T11–T21.

## Route priority

Use the first adequate source:

1. Real evidence/product capture.
2. User-owned existing media.
3. Required-asset audit and user request.
4. MiniMax-H3 packaging when the template is generatively safe and the user accepts text QA.
5. Hyperframes packaging when exactness, editability, true alpha, or evidence is mandatory.
6. MiniMax-H3 cinematic generation.

## A-roll criteria

Keep A-roll when the line is primarily:

- personal judgment or lived experience;
- a qualification, limitation, or disclosure;
- direct audience address or a rhetorical question;
- emotionally dependent on face, voice, or timing;
- already visually supported by a nearby B-roll beat.

## MiniMax-H3 packaging criteria

Prefer `MINIMAX_H3_PACKAGING` when at least one is true:

- a hook or central concept needs to appear as the dominant words;
- a memorable conclusion is stronger as kinetic typography than as literal footage;
- a supplied number or a two-to-four-node relation can be shown with very little text;
- a collage or parallax hero needs visible semantic labels;
- removing the words would remove the informational value of the shot.

Do not use generative typography for logos, product names that must be exact, citations, source excerpts, legal wording, long paragraphs, dense UI, or true-alpha overlays.

## MiniMax-H3 cinematic criteria

Generate when at least one is true:

- a physical process is easier to understand visually;
- the viewer needs context for a place, profession, object, or scale;
- an abstract concept benefits from one clear metaphor;
- a clean cinematic bridge is needed between evidence-heavy sections;
- T09 needs a moving hero or depth-separated scene unavailable in the library.

Reject generation when it would fabricate proof, misrepresent a real product, create unreadable interface text, or add only decoration.

## Style DNA

- `dark_archive`: near-black material texture, subtle grid, restrained off-white, one red accent, optional muted blue light.
- `editorial_paper`: off-white paper, real fibers, black ink, torn edges, sparse red annotation.
- `live_information`: real environment with controlled dark scrim and safe negative space.
- One focus, maximum three supporting groups, maximum two accents.
- No generic SaaS cards, neon gradients, glassmorphism, random English, fake data, or meaningless labels.
