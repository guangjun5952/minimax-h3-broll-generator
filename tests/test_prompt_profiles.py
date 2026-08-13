#!/usr/bin/env python3
"""Regression checks for schema 1.5 prompt profiles."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skill" / "scripts"))

from plan_tool import validate_plan  # noqa: E402


base = json.loads((ROOT / "skill" / "references" / "example-plan.json").read_text(encoding="utf-8"))


def plan_for(profile: str, complexity: dict) -> dict:
    plan = copy.deepcopy(base)
    plan["schema_version"] = "1.5"
    plan["prompt_profile"] = profile
    plan["shots"][0]["complexity_plan"] = complexity
    return plan


profiles = {
    "v1_simple": {
        "phase_count": 3,
        "semantic_element_count": 5,
        "active_motion_layers": 3,
        "depth_planes": 4,
        "entrance_families": ["occlusion_reveal", "blur_to_sharp"],
        "camera_beats": 1,
        "material_layers": ["dark_archive", "modular_product"],
        "state_change": "modules dock into the core",
        "transition_anchor": "foreground component",
        "simultaneous_support_groups": 1,
        "max_simultaneous_motion_layers_during_text": 1,
        "reading_hold_seconds": 1.8,
        "visual_noise_level": "low",
    },
    "v2_rich": {
        "phase_count": 5,
        "semantic_element_count": 8,
        "active_motion_layers": 6,
        "depth_planes": 5,
        "entrance_families": ["occlusion_reveal", "depth_arrival", "particle_assembly", "line_draw"],
        "camera_beats": 3,
        "material_layers": ["dark_archive", "modular_product", "foreground_component"],
        "state_change": "modules align, dock, and activate",
        "transition_anchor": "foreground component",
        "simultaneous_support_groups": 3,
        "max_simultaneous_motion_layers_during_text": 3,
        "reading_hold_seconds": 1.2,
        "visual_noise_level": "medium",
    },
    "v3_balanced": base["shots"][0]["complexity_plan"],
}

for profile, complexity in profiles.items():
    errors = validate_plan(plan_for(profile, complexity))
    if errors:
        raise SystemExit(f"{profile} should validate:\n- " + "\n- ".join(errors))

missing = copy.deepcopy(base)
missing.pop("prompt_profile", None)
if not any("requires prompt_profile" in item for item in validate_plan(missing)):
    raise SystemExit("schema 1.5 must reject a missing prompt_profile")

mixed = plan_for("v1_simple", profiles["v2_rich"])
if not validate_plan(mixed):
    raise SystemExit("v1_simple must reject v2_rich complexity")

print("Prompt profile tests passed")

