# SPDX-License-Identifier: Apache-2.0
'One reserved raster call without retries; every output requires visual auditing.'
from __future__ import annotations

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import mimetypes
import os
from pathlib import Path
import re
import sys
import time
import urllib.error
import urllib.request

# Resolve only adjacent helpers, including under Python -I.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import configuration as config
from inspect_files import confined, png_dimensions
from evidence import read_json, stable_bytes, validate_evidence
from request_contract import validate_contract

ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def api_call(key: str, payload: dict | None, timeout: int, interaction: str | None = None) -> dict:
    if interaction and not re.fullmatch(r"[A-Za-z0-9_-]+", interaction):
        raise ValueError('Invalid operation identifier.')
    request = urllib.request.Request(
        ENDPOINT + ("/" + interaction if interaction else ""),
        data=json.dumps(payload).encode("utf-8") if payload is not None else None,
        headers={"Content-Type": "application/json", "x-goog-api-key": key, "Api-Revision": "2026-05-20"},
        method="GET" if interaction else "POST",
    )
    try:
        with urllib.request.build_opener(NoRedirect).open(request, timeout=timeout) as response:
            raw = response.read(256 * 1024 * 1024 + 1)
            if len(raw) > 256 * 1024 * 1024:
                raise ValueError('Response exceeds the local limit.')
            result = json.loads(raw)
            if not isinstance(result, dict):
                raise ValueError('Invalid response.')
            return result
    except urllib.error.HTTPError as exc:
        if exc.code in {401, 403}:
            raise ValueError('API refused authentication or model access; reconfigure locally.') from None
        if exc.code == 429:
            raise ValueError('API quota or rate limit reached; no retry was made.') from None
        raise ValueError('API returned HTTP ' + str(exc.code) + '; no retry was made.') from None
    except (OSError, ValueError):
        raise ValueError('API connection or response failure. Outcome may be unknown; do not resend the reservation.') from None


def resolve_job(root: Path, request_path: Path) -> dict:
    request_path = confined(root, request_path)
    request_data = stable_bytes(request_path)
    request = json.loads(request_data.decode("utf-8-sig"))
    if "seed" in request:
        raise ValueError('This adapter does not support seed; do not record a parameter that will not be sent.')
    sku = confined(root, request["sku_dir"])
    if not sku.is_dir():
        raise ValueError('Invalid SKU.')
    run, item, version = request["run"], request["item_id"], request["version"]
    if not isinstance(run, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", run):
        raise ValueError('Invalid RUN.')
    if not isinstance(item, str) or not re.fullmatch(r"(?:studio|scene|ugc|lifestyle)_[0-9]{3,}", item):
        raise ValueError('Invalid item.')
    if type(version) is not int or not 0 <= version <= 3:
        raise ValueError('Version outside v00-v03.')
    support = confined(root, sku / "sys" / run)
    mode = item.split("_", 1)[0]
    execution, execution_hash, extra_hashes = None, None, {}
    if request.get("execution_request"):
        execution_path = confined(root, request["execution_request"])
        if not execution_path.is_relative_to(support):
            raise ValueError("Execution contract must belong to this run.")
        execution_data = stable_bytes(execution_path)
        execution = validate_contract(json.loads(execution_data.decode("utf-8-sig")), require_ready=True)
        if execution["generation_backend"] != "gemini_api":
            raise ValueError("This request selects the native generator. Use --api to select the Gemini API.")
        if execution["mode"] != mode:
            raise ValueError("Item mode does not match the execution contract.")
        execution_hash = hashlib.sha256(execution_data).hexdigest()
        extra_hashes[execution_path.relative_to(sku).as_posix()] = execution_hash
        if execution["scene_file"]:
            scene_path = confined(sku, execution["scene_file"])
            if scene_path.is_relative_to(sku / "img"):
                raise ValueError("Scene direction cannot be loaded from generated outputs.")
            scene_data = stable_bytes(scene_path)
            if not isinstance(json.loads(scene_data.decode("utf-8-sig")), dict):
                raise ValueError("Scene direction must be a JSON object.")
            extra_hashes[scene_path.relative_to(sku).as_posix()] = hashlib.sha256(scene_data).hexdigest()
    else:
        raise ValueError("Generation requires a ready English execution contract.")
    if not request_path.is_relative_to(support / 'requests'):
        raise ValueError('Request must be inside the run support requests directory.')
    for path in (sku / "img", sku / "img" / run, support / 'attempts', sku / "sys"):
        config.no_links(path)
        if not path.resolve().is_relative_to(sku):
            raise ValueError('Output outside the SKU.')
    prompt_file = confined(root, request["prompt_file"])
    if not prompt_file.is_relative_to(support / "prompts"):
        raise ValueError('Prompt outside the support prompts directory.')
    prompt_data = stable_bytes(prompt_file)
    prompt = prompt_data.decode("utf-8")
    if not prompt.strip():
        raise ValueError('Empty prompt.')
    refs = [confined(root, path) for path in request["references"]]
    if not 1 <= len(refs) <= 5:
        raise ValueError('Provide one to five references.')
    for path in refs:
        if not path.is_file() or not path.is_relative_to(sku) or path.is_relative_to(sku / "img"):
            raise ValueError('A reference must belong to the SKU and cannot be a previous generation.')
        if path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
            raise ValueError('A reference must be PNG, JPEG, or WEBP.')
    if sum(path.stat().st_size for path in refs) > 20 * 1024 * 1024:
        raise ValueError('References exceed 20 MB.')
    # Explicit run parameters override personal installation defaults.
    delivery = execution["delivery"]
    resolution = request.get("resolution", delivery["resolution"])
    ratio = request.get("aspect_ratio", delivery["aspect_ratio"])
    if execution and (resolution != delivery["resolution"] or ratio != delivery["aspect_ratio"]):
        raise ValueError("Raster parameters conflict with the execution contract.")
    width, height = config.dimensions(resolution, ratio)
    tag = item + "_v" + f"{version:02d}"
    return {
        "sku": sku, "support": support, "run": run, "item_id": item, "mode": mode,
        "execution": execution, "execution_sha256": execution_hash,
        "extra_hashes": extra_hashes, "scene_case_id": request.get("scene_case_id"),
        "version": version, "tag": tag, "prompt": prompt, "prompt_file": prompt_file,
        "prompt_sha256": hashlib.sha256(prompt_data).hexdigest(),
        "request_sha256": hashlib.sha256(request_data).hexdigest(),
        "refs": refs, "resolution": resolution, "aspect_ratio": ratio,
        "minimum_width": width, "minimum_height": height,
        "output": sku / "img" / run / (tag + ".png"),
        "metadata": support / 'attempts' / (tag + ".json"),
    }


def verify_history(job: dict, model: str) -> None:
    support, item = job["support"], job["item_id"]
    progress_path = confined(job["sku"], support / "progress.json")
    progress_data = stable_bytes(progress_path)
    progress = json.loads(progress_data.decode("utf-8-sig"))
    if progress.get('descriptions_conform') is not True:
        raise ValueError('Generation blocked: consolidate and audit descriptions first.')
    truth_path = confined(job["sku"], support / 'product_truth.json')
    truth = read_json(truth_path)
    versions = (progress.get('evidence_version'), truth.get('evidence_version'))
    if any(type(version) is not int or version != 1 for version in versions):
        raise ValueError('Unsupported evidence version.')
    evidence_result = validate_evidence(job["sku"], support)
    if not evidence_result['conformant']:
        raise ValueError('Description traceability is nonconformant; no call was made.')
    job["evidence_hashes"] = {**evidence_result["document_hashes"], **job["extra_hashes"]}
    job["evidence_hashes"][progress_path.relative_to(job["sku"]).as_posix()] = hashlib.sha256(progress_data).hexdigest()
    audit_path = confined(job["sku"], support / 'description_audit.json')
    audit_data = stable_bytes(audit_path)
    audit = json.loads(audit_data.decode("utf-8-sig"))
    if audit.get('descriptions_conform') is not True:
        raise ValueError('Description audit is incomplete.')
    job["evidence_hashes"][audit_path.relative_to(job["sku"]).as_posix()] = hashlib.sha256(audit_data).hexdigest()
    job["evidence_validation"] = "schema_1_validated"
    if job["execution"] and job["execution"]["autonomous_scene"]["enabled"]:
        plan = job["execution"]["autonomous_scene"]["plan"]
        cases = [case for case in plan if case["id"] == job["scene_case_id"]]
        confirmed = {attribute["id"] for attribute in truth["traceable_attributes"]
                     if attribute["status"] == "confirmed"}
        if len(cases) != 1 or not set(cases[0]["evidence_attribute_ids"]).issubset(confirmed):
            raise ValueError("Scene case is missing or references unconfirmed product evidence.")
    job["truth_sha256"] = hashlib.sha256(stable_bytes(truth_path)).hexdigest()
    inventory = json.loads((support / "inventory.json").read_text(encoding="utf-8-sig"))
    if inventory.get("sku") != job["sku"].name or not inventory.get("photos"):
        raise ValueError('Inventory is missing or does not match the SKU.')
    job["input_hashes"] = {}
    for entry in inventory.get("photos", []):
        source = confined(job["sku"], entry["source"])
        if source.parent != job["sku"] or hashlib.sha256(source.read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError('Original source changed since inventory.')
        job["input_hashes"][entry["source"]] = entry["sha256"]
    originals = {entry["source"] for entry in inventory["photos"]}
    if not any(path.relative_to(job["sku"]).as_posix() in originals for path in job["refs"]):
        raise ValueError('Include at least one inventoried original photograph in the references.')
    manifest = json.loads((support / 'manifest.json').read_text(encoding="utf-8-sig"))
    if manifest.get("sku") != job["sku"].name:
        raise ValueError('Manifest does not match the SKU.')
    matches = [entry for entry in manifest.get("items", []) if entry.get("id") == item and entry.get("type") == job["mode"]]
    if len(matches) != 1 or matches[0].get("selected"):
        raise ValueError('Item is unplanned, duplicated, or already approved.')
    if job["execution"] and job["execution"]["autonomous_scene"]["enabled"]:
        planned = [entry for entry in manifest["items"] if entry.get("type") == job["mode"]]
        expected_ids = {case["id"] for case in job["execution"]["autonomous_scene"]["plan"]}
        if (len(planned) != len(expected_ids) or
                {entry.get("scene_case_id") for entry in planned} != expected_ids or
                matches[0].get("scene_case_id") != job["scene_case_id"]):
            raise ValueError("Raster items must match the requested autonomous scene plan exactly.")
    attempts = matches[0].get("attempts", [])
    versions = {entry["version"] for entry in attempts}
    pattern = re.compile(re.escape(item) + r"_v([0-9]{2})\.(png|json)")
    for folder in (job["output"].parent, support / 'attempts', support / 'audit'):
        if folder.is_dir():
            config.no_links(folder)
            for path in folder.iterdir():
                match = pattern.fullmatch(path.name)
                if match:
                    versions.add(int(match[1]))
                    if folder == support / 'attempts' and path.suffix == ".json":
                        attempt_path = confined(job["sku"], path)
                        attempt = json.loads(attempt_path.read_text(encoding="utf-8-sig"))
                        if attempt.get("status") == "reserved" or attempt.get("outcome_unknown"):
                            raise ValueError('Reconcile the pending attempt before starting another version.')
    if versions != set(range(job["version"])):
        raise ValueError('Version does not match cumulative history; reconcile reservations and files.')
    frozen = {"resolution": job["resolution"], "aspect_ratio": job["aspect_ratio"], "model": model,
              "generation_backend": job["execution"]["generation_backend"],
              "execution_sha256": job["execution_sha256"],
              "direction_input_hashes": job["extra_hashes"]}
    path = support / "image_settings.json"
    if path.exists():
        previous = json.loads(path.read_text(encoding="utf-8-sig"))
        if any(previous.get(key) != value for key, value in frozen.items()):
            raise ValueError('Resume must preserve the run model, resolution, and aspect ratio.')
    else:
        config.atomic_json(path, frozen)


def image_part(result: dict) -> dict:
    if isinstance(result.get("output_image"), dict) and result["output_image"].get("data"):
        return result["output_image"]
    parts = [part for step in result.get("steps", []) for part in step.get("content", []) if isinstance(part, dict)]
    parts += [part for part in result.get("outputs", []) if isinstance(part, dict)]
    for part in reversed(parts):
        if part.get("type") == "image" and part.get("data"):
            return part
    raise ValueError('API returned no image file.')


def generate(root: Path, request_path: Path, directory: Path, call=api_call) -> dict:
    # Resolve backend intent before reading configuration or decrypting a credential.
    job = resolve_job(root, request_path)
    public, _ = config.load(directory, credentials=False)
    key = None
    lock = job["sku"] / "sys" / "raster-api.lock"
    config.no_links(lock)
    with lock.open("x", encoding="ascii") as stream:
        stream.write(json.dumps({"pid": os.getpid(), "run": job["run"]}))
    info, reserved = {}, False
    try:
        verify_history(job, public["model"])
        if job["output"].exists() or job["metadata"].exists():
            raise ValueError('Attempt already exists; resending is not allowed.')
        # Read references consistently before reservation and invocation.
        references, payload_images = [], []
        for path in job["refs"]:
            before = path.stat()
            data = path.read_bytes()
            after = path.stat()
            if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                raise ValueError('Reference changed during reading.')
            source = path.relative_to(job["sku"]).as_posix()
            digest = hashlib.sha256(data).hexdigest()
            if source in job["input_hashes"] and digest != job["input_hashes"][source]:
                raise ValueError('Reference changed after inventory verification.')
            references.append({"source": source, "sha256": digest})
            payload_images.append({"type": "image", "mime_type": mimetypes.guess_type(path.name)[0], "data": base64.b64encode(data).decode("ascii")})
        for source, digest in job["evidence_hashes"].items():
            if hashlib.sha256(stable_bytes(confined(job["sku"], source))).hexdigest() != digest:
                raise ValueError('Documentary evidence changed before reservation.')
        authenticated_settings, key = config.load(directory)
        if authenticated_settings != public:
            raise ValueError("API configuration changed during preparation; no call was reserved.")
        payload = {
            "model": public["model"],
            "input": [{"type": "text", "text": job["prompt"]}] + payload_images,
            "response_format": {"type": "image", "mime_type": "image/png", "image_size": job["resolution"], "aspect_ratio": job["aspect_ratio"]},
        }
        info = {
            "provider": "gemini", "model": public["model"], "version": job["version"],
            "generation_backend": job["execution"]["generation_backend"],
            "item_id": job["item_id"], "resolution": job["resolution"], "aspect_ratio": job["aspect_ratio"],
            "minimum_width": job["minimum_width"], "minimum_height": job["minimum_height"],
            "prompt_file": job["prompt_file"].relative_to(job["sku"]).as_posix(),
            "references": references, "status": "reserved", "interaction_id": None,
            "local_upscale_applied": False, "native_resolution_verified": False,
            "reserved_at": datetime.now(timezone.utc).isoformat(),
            "prompt_sha256": job["prompt_sha256"], "request_sha256": job["request_sha256"],
            "truth_sha256": job["truth_sha256"], "evidence_validation": job["evidence_validation"],
            "execution_sha256": job["execution_sha256"], "mode": job["mode"],
            "scene_case_id": job["scene_case_id"],
            "evidence_document_hashes": job["evidence_hashes"],
            "parameters_sent": {"model": payload["model"], "response_format": payload["response_format"],
                                "api_revision": "2026-05-20"},
            "payload_sha256": hashlib.sha256(json.dumps(payload).encode("utf-8")).hexdigest(),
            "seed": None, "seed_supported_by_adapter": False, "exact_reproduction_guaranteed": False,
        }
        job["metadata"].parent.mkdir(parents=True, exist_ok=True)
        with job["metadata"].open("x", encoding="utf-8") as stream:
            json.dump(info, stream, ensure_ascii=True, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        reserved = True
        deadline = time.monotonic() + public["timeout_seconds"]
        result = call(key, payload, public["timeout_seconds"])
        while True:
            if result.get("id"):
                if not re.fullmatch(r"[A-Za-z0-9_-]+", result["id"]):
                    raise ValueError('API returned an invalid identifier.')
                info["interaction_id"] = result["id"]
                config.atomic_json(job["metadata"], info)
            status = result.get("status")
            if status not in {"in_progress", "requires_action"}:
                break
            if status == "requires_action" or not info["interaction_id"] or time.monotonic() >= deadline:
                raise ValueError('Operation incomplete; preserve its ID and reconcile before continuing.')
            time.sleep(2)
            if time.monotonic() >= deadline:
                raise ValueError('Timeout reached; reconcile the saved ID without a new POST.')
            remaining = max(1, int(deadline - time.monotonic()))
            result = call(key, None, remaining, info["interaction_id"])
        part = image_part(result)
        data = base64.b64decode(part["data"], validate=True)
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            mismatch = job["support"] / 'returns' / (job["tag"] + ".bin")
            config.no_links(mismatch)
            mismatch.parent.mkdir(parents=True, exist_ok=True)
            with mismatch.open("xb") as stream:
                stream.write(data)
            raise ValueError('API returned another format; bytes were preserved in support without renaming them to PNG.')
        job["output"].parent.mkdir(parents=True, exist_ok=True)
        with job["output"].open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        width, height = png_dimensions(job["output"])
        ratio_matches = width * job["minimum_height"] == height * job["minimum_width"]
        meets = width >= job["minimum_width"] and height >= job["minimum_height"] and ratio_matches
        info.update({
            "image": job["output"].relative_to(job["sku"]).as_posix(),
            "width": width, "height": height, "sha256": hashlib.sha256(data).hexdigest(),
            "meets_requested_resolution": meets,
            "matches_requested_aspect_ratio": ratio_matches,
            "status": "generated_requires_visual_audit" if meets else "rejected_resolution",
            "completed_at": datetime.now(timezone.utc).isoformat(),
        })
        config.atomic_json(job["metadata"], info)
        return info
    except Exception:
        if reserved:
            # HTTP bodies, provider text, and arbitrary exceptions may contain secrets.
            info.update(status="error", error='Attempt consumed. Check authentication, quota, files, and operation ID; do not retry automatically.', outcome_unknown=True)
            config.atomic_json(job["metadata"], info)
        raise ValueError('Generation interrupted. Check configuration, history, lock, paths, and metadata; no retry was made.') from None
    finally:
        key = None
        lock.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--request", type=Path)
    parser.add_argument('--root', type=Path)
    parser.add_argument("--config-dir", type=Path, default=config.config_directory())
    args = parser.parse_args()
    try:
        if args.check:
            public, _ = config.load(args.config_dir, credentials=False)
            print(json.dumps(public, ensure_ascii=True, indent=2))
        else:
            if not args.root:
                raise ValueError('Provide --root to generate.')
            result = generate(args.root.resolve(strict=True), args.request, args.config_dir)
            print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError):
        print(json.dumps({"error": 'Operation refused; check personal configuration, request, permissions, and metadata. No automatic retry was made.'}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
