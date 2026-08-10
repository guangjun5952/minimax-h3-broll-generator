# Asset intake and proactive request protocol

Run an asset audit after routing the transcript and before finalizing prompts.

## Asset categories

- talking_head: clean A-roll video used by T08/T10 or full-frame composites.
- product_video: real product/demo/result footage.
- product_image: clean product photo, render, cutout, or multiple angles.
- ui_recording: real software/product workflow recording.
- logo: original vector or transparent PNG; never redraw or recolor unless authorized.
- evidence_document: article, paper, report, screenshot, chart, quotation, PDF page.
- reference_image: composition, character, environment, style, or first-frame reference.
- person_image: licensed portrait or historical photo.
- map_data: exact places, coordinates/regions, relationship table, or route data.
- timeline_data: exact dates, names, generations, features, and sources.
- diagram_data: nodes, labels, edges, direction, hierarchy, and status semantics.
- technical_spec: exact mechanism stages, protocols, input/output values, units, component relations, cutaway or teardown references, and source attribution.
- font: font file or exact family name when deterministic rendering is required.
- brand_guide: approved colors, logo rules, typography, and forbidden treatments.
- background_plate: live-action or graphic background that must remain real.
- other: any required input not covered above.

## Audit procedure

1. Inspect every file and library path supplied by the user before asking for anything.
2. For every non-A-roll segment, list the visual claims and entities that must be shown.
3. Separate assets into provided, missing_required, missing_optional, and not_needed.
4. Create one asset_requests item per distinct deliverable. Reuse one request across multiple segments when appropriate.
5. Ask the user in one concise grouped message. State the shot/segment, why it is needed, and acceptable file format.
6. Do not ask for assets that can be safely omitted without changing the user's message.

## Blocking rules

The following always block the affected shot until supplied or explicitly waived:

- product UI or workflow presented as real;
- exact logo/brand/product appearance;
- article, quotation, chart, statistic, or proof;
- real before/after comparison or claimed generation result;
- historical person presented as evidence;
- exact geographic claim;
- exact chronology or technical genealogy;
- topology with more than four factual nodes;
- product mechanism, electrical values, protocol behavior, internal topology, or performance curve presented as factual;
- a T08/T10 composite requiring the user's talking-head source.

If the user waives a required asset, change the concept so it is clearly metaphorical and set aigc_disclosure_required to true; never silently fabricate the evidence.

## Request specifications

- Logo: SVG preferred; otherwise transparent PNG, longest side at least 1600 px.
- Product cutout: transparent PNG/WebP, longest side at least 2000 px; for 3D assembly request front, side, and 3/4 views.
- UI: MP4/MOV at source resolution, cursor visible when the workflow matters, no burned-in captions if possible.
- Evidence: original PDF or full-resolution screenshot plus the exact passage to highlight and source attribution.
- A-roll: original MP4/MOV, no reframing or burned-in effects when used for T08/T10.
- Map: region/country list plus any exact location or relation data in text/table form.
- Timeline: date, exact name, image, source, and one-line significance for every node.
- Technical mechanism: product/adapter source media, exact stage and protocol names, values with units and source, cutaway/teardown reference, node-edge relation table, and raw/sourced curve data.
- Font: OTF/TTF/TTC or an installed family name.

## User-facing request pattern

Group requests by priority:

1. **Required before generation** — list only blockers.
2. **Optional for higher fidelity** — list fallback and tradeoff.
3. **Already found** — confirm important assets discovered in the user's library.

Do not continue to paid generation while any selected shot references an asset_request with status missing and blocks_generation true.
