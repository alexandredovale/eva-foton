# SPDX-License-Identifier: Apache-2.0
"""Normalize execution parameters locally; never translate, generate, or call an API."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from configuration import (BACKENDS, DEFAULT_RESOLUTION, dimensions, model_catalog, provider_of, resolve_model,
                           validate_model_delivery, RESOLUTIONS, SIZES)
from inspect_files import confined

MODES = ("studio", "scene", "ugc", "lifestyle")
DEFAULT_DIRECTION = {
    "scene": {"type": None, "description": None},
    "photographic_style": None,
    "camera": {"position": None, "reference_frame": "object_functional_front",
               "height": None, "angle": None, "framing": None},
    "lighting": None, "people": None, "action": None, "visual_restrictions": [],
}


class ConsistentOption(argparse.Action):
    """Reject contradictory repeated aliases without affecting JSON overrides."""
    def __call__(self, parser, namespace, values, option_string=None):
        previous = getattr(namespace, self.dest, None)
        if previous is not None and previous != values:
            raise ValueError("Conflicting repeated execution options.")
        setattr(namespace, self.dest, values)


def default_contract(defaults: dict | None = None) -> dict:
    defaults = defaults or {}
    return {
        "contract_version": 1, "profile": "standard", "mode": "studio",
        "generation_backend": "native",
        "generation_model": None,
        "delivery": {"resolution": defaults.get("resolution", DEFAULT_RESOLUTION),
                     "aspect_ratio": defaults.get("aspect_ratio", "3:2")},
        "direction": copy.deepcopy(DEFAULT_DIRECTION), "scene_file": None,
        "autonomous_scene": {"enabled": False, "case_count": 1,
                             "quality": "premium_advertising", "plan": []},
        "user_input": {"original_text": "", "original_language": None,
                       "english_text": "", "translation_status": "not_required",
                       "protected_literals": []},
        "semantic_review_required": False,
    }


def merge_contract(base: dict, override: dict, path: str = "request") -> dict:
    if not isinstance(override, dict):
        raise ValueError(f"{path} must be an object.")
    result = copy.deepcopy(base)
    for key, value in override.items():
        if key not in base:
            raise ValueError(f"Unknown field at {path}.")
        if isinstance(base[key], dict):
            result[key] = merge_contract(base[key], value, path + "." + key)
        else:
            result[key] = copy.deepcopy(value)
    return result


def validate_direction(direction: dict) -> None:
    if not isinstance(direction, dict) or set(direction) != set(DEFAULT_DIRECTION):
        raise ValueError("Invalid direction fields.")
    for group in ("scene", "camera"):
        if not isinstance(direction[group], dict) or set(direction[group]) != set(DEFAULT_DIRECTION[group]):
            raise ValueError("Invalid direction group.")
        if any(value is not None and (not isinstance(value, str) or not value.strip())
               for value in direction[group].values()):
            raise ValueError("Direction values must be nonempty strings or null.")
    for key in ("photographic_style", "lighting", "people", "action"):
        value = direction[key]
        if value is not None and (not isinstance(value, str) or not value.strip()):
            raise ValueError("Direction values must be nonempty strings or null.")
    restrictions = direction["visual_restrictions"]
    if not isinstance(restrictions, list) or any(not isinstance(item, str) or not item.strip() for item in restrictions):
        raise ValueError("Visual restrictions must be nonempty strings.")


def validate_contract(contract: dict, *, require_ready: bool = False) -> dict:
    result = merge_contract(default_contract(), contract)
    if type(result["contract_version"]) is not int or result["contract_version"] != 1:
        raise ValueError("Unsupported execution contract version.")
    if result["profile"] not in {"standard", "advanced"} or result["mode"] not in MODES:
        raise ValueError("Invalid profile or mode.")
    if result["generation_backend"] not in {"native", *BACKENDS}:
        raise ValueError("Invalid generation backend.")
    delivery = result["delivery"]
    provider = provider_of(result["generation_backend"])
    dimensions(delivery["resolution"], delivery["aspect_ratio"], provider)
    if result['generation_backend'] in BACKENDS:
        result['generation_model'] = resolve_model(result['generation_model'], provider)
        validate_model_delivery(result['generation_model'], delivery['resolution'], delivery['aspect_ratio'], provider)
    elif result['generation_model'] is not None:
        raise ValueError('Model selection requires an API backend.')
    validate_direction(result["direction"])
    if result["scene_file"] is not None and (not isinstance(result["scene_file"], str) or not result["scene_file"].strip()):
        raise ValueError("Scene file must be a nonempty path or null.")
    autonomous = result["autonomous_scene"]
    if type(autonomous["enabled"]) is not bool or type(autonomous["case_count"]) is not int or autonomous["case_count"] < 1:
        raise ValueError("Invalid autonomous scene settings.")
    if autonomous["quality"] != "premium_advertising" or not isinstance(autonomous["plan"], list):
        raise ValueError("Autonomous scenes require premium advertising quality and a plan list.")
    if autonomous["enabled"] and (result["mode"] == "studio" or result["scene_file"] is not None):
        raise ValueError("Autonomous planning requires a scene-based mode without a manual scene file.")
    if not autonomous["enabled"] and (autonomous["case_count"] != 1 or autonomous["plan"]):
        raise ValueError("Scene case settings require autonomous scene planning.")
    if result["profile"] == "standard" and (
            result["mode"] != "studio" or result["direction"] != DEFAULT_DIRECTION or
            result["scene_file"] is not None or autonomous["enabled"]):
        raise ValueError("Creative parameters require the advanced profile.")
    if result["mode"] == "studio" and (result["direction"]["scene"] != DEFAULT_DIRECTION["scene"] or result["scene_file"]):
        raise ValueError("Use a scene-based mode for environmental scene instructions.")
    user = result["user_input"]
    if not isinstance(user["original_text"], str) or not isinstance(user["english_text"], str):
        raise ValueError("User text must be a string.")
    if user["original_language"] is not None and (not isinstance(user["original_language"], str) or not user["original_language"].strip()):
        raise ValueError("Original language must be a language identifier or null.")
    if user["translation_status"] not in {"not_required", "pending", "reviewed"}:
        raise ValueError("Invalid translation status.")
    protected = user["protected_literals"]
    if (not isinstance(protected, list) or any(not isinstance(item, str) or not item for item in protected)
            or len(protected) != len(set(protected))):
        raise ValueError("Protected literals must be unique nonempty strings.")
    if type(result["semantic_review_required"]) is not bool:
        raise ValueError("Semantic review flag must be boolean.")
    if user["original_text"]:
        if user["translation_status"] == "not_required" and (
                not (user["original_language"] or "").lower().startswith("en") or
                user["english_text"] != user["original_text"]):
            raise ValueError("Only unchanged, declared English input can bypass translation review.")
        for literal in protected:
            if literal not in user["original_text"]:
                raise ValueError("A protected user literal is missing from the original input.")
        if user["translation_status"] == "reviewed":
            if not user["english_text"].strip() or any(literal not in user["english_text"] for literal in protected):
                raise ValueError("Reviewed English instructions must preserve protected literals.")
    elif user["english_text"] or protected or user["translation_status"] != "not_required":
        raise ValueError("English instructions require their original user input.")
    identifiers = set()
    for case in autonomous["plan"]:
        if not isinstance(case, dict) or set(case) != {"id", "direction", "evidence_attribute_ids", "usage_basis"}:
            raise ValueError("Invalid autonomous scene case fields.")
        identifier = case["id"]
        if not isinstance(identifier, str) or not identifier.strip() or identifier in identifiers:
            raise ValueError("Scene case IDs must be unique nonempty strings.")
        identifiers.add(identifier)
        validate_direction(case["direction"])
        if not case["direction"]["scene"]["description"]:
            raise ValueError("An autonomous case requires an authored scene description.")
        if (not isinstance(case["usage_basis"], str) or not case["usage_basis"].strip() or
                not isinstance(case["evidence_attribute_ids"], list) or not case["evidence_attribute_ids"] or
                any(not isinstance(item, str) or not item.strip() for item in case["evidence_attribute_ids"])):
            raise ValueError("Scene cases require explicit product evidence and a supported usage basis.")
    if autonomous["plan"] and len(autonomous["plan"]) != autonomous["case_count"]:
        raise ValueError("Scene plan count does not match the requested count.")
    if require_ready:
        if result["semantic_review_required"] or user["translation_status"] == "pending":
            raise ValueError("Resolve and review English operational instructions before generation.")
        if autonomous["enabled"] and len(autonomous["plan"]) != autonomous["case_count"]:
            raise ValueError("Author and audit the requested scene plan before generation.")
        if result["mode"] != "studio" and not autonomous["enabled"] and not (
                result["scene_file"] or result["direction"]["scene"]["description"]):
            raise ValueError("Scene-based generation requires an authored scene brief.")
    return result


def parse_request(argv: list[str] | None = None) -> dict:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("profile_or_mode", nargs="?", choices=("standard", "advanced", *MODES))
    parser.add_argument("mode_or_strategy", nargs="?", choices=(*MODES, "auto", "custom"))
    parser.add_argument("strategy", nargs="?", choices=("auto", "custom"))
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--config")
    backends = parser.add_mutually_exclusive_group()
    backends.add_argument("--api", action="store_true", help="Select the configured Gemini API for this request")
    backends.add_argument("--openai", action="store_true", help="Select the configured OpenAI Image API for this request")
    models = parser.add_mutually_exclusive_group()
    models.add_argument('--model', dest='generation_model', action=ConsistentOption,
                        help='API model ID or public catalog alias; requires --api or --openai')
    for provider, switch in (("gemini", "--api"), ("openai", "--openai")):
        for alias, entry in model_catalog(provider).items():
            models.add_argument('--' + alias, dest='generation_model', action='store_const',
                                const=entry['model'], help='Select ' + entry['model'] + '; requires ' + switch)
    parser.add_argument("--resolution", "--res", choices=RESOLUTIONS, action=ConsistentOption)
    parser.add_argument("--aspect-ratio", "--ratio", choices=tuple(SIZES), action=ConsistentOption)
    parser.add_argument("--scene")
    parser.add_argument("--scene-type")
    parser.add_argument("--scene-description")
    parser.add_argument("--style")
    parser.add_argument("--camera-position")
    parser.add_argument("--camera-height")
    parser.add_argument("--camera-angle")
    parser.add_argument("--framing")
    parser.add_argument("--lighting")
    parser.add_argument("--people")
    parser.add_argument("--action")
    parser.add_argument("--auto-scene", action="store_true")
    parser.add_argument("--cases", type=int)
    parser.add_argument("--instructions")
    parser.add_argument("--language")
    parser.add_argument("--english-instructions")
    args = parser.parse_args(argv)
    contract = default_contract()
    if args.config:
        content = json.loads(confined(args.root, args.config).read_text(encoding="utf-8-sig"))
        contract = merge_contract(contract, content)
        contract["profile"] = "advanced"
    # Only the current invocation flag selects a paid API, never a saved config.
    paid = args.api or args.openai
    contract["generation_backend"] = "gemini_api" if args.api else "openai_api" if args.openai else "native"
    if args.generation_model is not None and not paid:
        raise ValueError('Model options require --api or --openai in the current invocation.')
    contract['generation_model'] = (args.generation_model if args.generation_model is not None
                                    else contract['generation_model']) if paid else None
    selection = args.profile_or_mode
    strategy = None
    if selection in {"standard", "advanced"}:
        contract["profile"] = selection
        if args.mode_or_strategy:
            if args.mode_or_strategy not in MODES:
                raise ValueError("A profile must be followed by a mode before its strategy.")
            contract["mode"] = args.mode_or_strategy
        strategy = args.strategy
    elif selection:
        if args.strategy or args.mode_or_strategy in MODES:
            raise ValueError("Provide one mode, optionally preceded by a profile.")
        strategy = args.mode_or_strategy
        contract["mode"] = selection
        if selection != "studio":
            contract["profile"] = "advanced"
    if strategy and contract["mode"] == "studio":
        raise ValueError("Auto and custom strategies apply only to scene-based modes.")
    if strategy == "custom" and (args.auto_scene or contract["autonomous_scene"]["enabled"]):
        raise ValueError("Custom strategy conflicts with autonomous scene planning.")
    if args.resolution:
        contract["delivery"]["resolution"] = args.resolution
    if args.aspect_ratio:
        contract["delivery"]["aspect_ratio"] = args.aspect_ratio
    if args.scene:
        contract["scene_file"] = args.scene
    values = {"scene.type": args.scene_type, "scene.description": args.scene_description,
              "photographic_style": args.style, "camera.position": args.camera_position,
              "camera.height": args.camera_height, "camera.angle": args.camera_angle,
              "camera.framing": args.framing, "lighting": args.lighting,
              "people": args.people, "action": args.action}
    for key, value in values.items():
        if value is not None:
            parts = key.split(".")
            target = contract["direction"]
            if len(parts) == 2:
                target = target[parts[0]]
            target[parts[-1]] = value
    if args.auto_scene or strategy == "auto":
        contract["autonomous_scene"]["enabled"] = True
    if args.cases is not None:
        if not contract["autonomous_scene"]["enabled"]:
            raise ValueError("The cases option requires autonomous scene planning.")
        contract["autonomous_scene"]["case_count"] = args.cases
    if args.instructions is not None:
        language = args.language
        english = args.english_instructions
        is_english = (language or "").lower().startswith("en") and english is None
        contract["user_input"] = {"original_text": args.instructions, "original_language": language,
            "english_text": args.instructions if is_english else (english or ""),
            "translation_status": "not_required" if is_english else "pending", "protected_literals": []}
        contract["semantic_review_required"] = bool(args.instructions)
    elif args.language or args.english_instructions is not None:
        raise ValueError("Language and English instructions require original instructions.")
    has_advanced = (args.scene is not None or any(value is not None for value in values.values()) or
                    args.auto_scene or args.cases is not None)
    if has_advanced and selection != "standard":
        contract["profile"] = "advanced"
    contract = validate_contract(contract)
    # Resolve the final value regardless of whether it came from CLI or JSON.
    if contract["scene_file"] is not None:
        scene = confined(args.root, contract["scene_file"])
        if not isinstance(json.loads(scene.read_text(encoding="utf-8-sig")), dict):
            raise ValueError("Scene file must contain a JSON object.")
        contract["scene_file"] = scene.relative_to(args.root.resolve()).as_posix()
    return contract


def main() -> int:
    try:
        print(json.dumps(parse_request(), ensure_ascii=True, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        print(json.dumps({"error": "Request refused: check the English contract, options, paths, and conflicting settings."}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
