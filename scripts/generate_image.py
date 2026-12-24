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
from evidence import (
    audit_complete, audit_ready, read_json, stable_bytes, validate_evidence, validate_prompt_prior_guard,
)
from request_contract import validate_contract
from generation_artifacts import annotate_png, generation_configuration, received_png, write_audit, write_copy

ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"
OPENAI_ENDPOINT = "https://api.openai.com/v1/images/edits"
API_BACKENDS = tuple(config.BACKENDS)
OPENAI_PROMPT_LIMIT = 32000
OPENAI_IMAGE_URL_LIMIT = 20971520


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


def openai_call(key: str, payload: dict, timeout: int) -> dict:
    'One synchronous OpenAI Image API edit with reference images; no polling and no second request.'
    request = urllib.request.Request(
        OPENAI_ENDPOINT, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + key}, method="POST")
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
            raise ValueError('API refused authentication, organization verification, or model access; reconfigure locally.') from None
        if exc.code == 429:
            raise ValueError('API quota or rate limit reached; no retry was made.') from None
        raise ValueError('API returned HTTP ' + str(exc.code) + '; no retry was made.') from None
    except (OSError, ValueError):
        raise ValueError('API connection or response failure. Outcome may be unknown; do not resend the reservation.') from None


def resolve_job(root: Path, request_path: Path, *, backend: tuple | None = API_BACKENDS) -> dict:
    request_path = confined(root, request_path)
    request_data = stable_bytes(request_path)
    request = json.loads(request_data.decode("utf-8-sig"))
    if "seed" in request:
        raise ValueError('This adapter does not support seed; do not record a parameter that will not be sent.')
    sku = confined(root, request["sku_dir"])
    if not sku.is_dir():
        raise ValueError('Invalid SKU.')
    run, item, version = request["run"], request["item_id"], request["version"]
    owner = request.get("owner")
    if not isinstance(owner, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", owner):
        raise ValueError('Provide the owner/session ID of the SKU orchestration lock.')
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
        if backend is not None and execution["generation_backend"] not in backend:
            raise ValueError("This request selects the native generator. Use --api or --openai to select an image API.")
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
    if request.get('model', execution['generation_model']) != execution['generation_model']:
        raise ValueError('Raster model conflicts with the resolved execution contract.')
    width, height = config.dimensions(resolution, ratio, config.provider_of(execution["generation_backend"]))
    tag = item + "_v" + f"{version:02d}"
    return {
        "sku": sku, "support": support, "run": run, "owner": owner,
        "item_id": item, "mode": mode,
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


def verify_ownership(job: dict) -> None:
    'The adapter borrows orchestration ownership; it never creates or releases it.'
    path = confined(job["sku"], job["sku"] / "sys" / "eva-foton.skill.lock")
    data = stable_bytes(path)
    owner = json.loads(data.decode("utf-8-sig"))
    if (not isinstance(owner, dict) or owner.get("owner") != job["owner"] or
            owner.get("run") != job["run"]):
        raise ValueError('The SKU orchestration lock belongs to another owner or run.')
    digest = hashlib.sha256(data).hexdigest()
    if job.get("ownership_sha256", digest) != digest:
        raise ValueError('SKU ownership changed during generation preparation.')
    job["ownership_sha256"] = digest


def verify_prior_audits(job: dict, manifest: dict) -> tuple[set[int], bool]:
    'Reconcile every existing output in this run before spending another attempt.'
    support, sku = job["support"], job["sku"]
    known = {entry["id"]: entry for entry in manifest["items"]}
    versions = {identifier: set() for identifier in known}
    records, files = {}, {}
    pattern = re.compile(r"((?:studio|scene|ugc|lifestyle)_[0-9]{3,})_v([0-9]{2})\.(png|json)")
    for folder in (job["output"].parent, support / 'attempts', support / 'audit'):
        if not folder.is_dir():
            continue
        config.no_links(folder)
        for path in folder.iterdir():
            match = pattern.fullmatch(path.name)
            if not match:
                continue
            identifier, version = match[1], int(match[2])
            if identifier not in known or version > 3:
                raise ValueError('Unplanned item or version in run history; reconcile it first.')
            versions[identifier].add(version)
            files[path] = hashlib.sha256(stable_bytes(confined(sku, path))).hexdigest()
            if folder == support / 'attempts':
                records[(identifier, version)] = read_json(path)
    for identifier, item in known.items():
        attempts = item.get("attempts", [])
        if not isinstance(attempts, list):
            raise ValueError('Invalid manifest attempt history.')
        listed = {}
        for attempt in attempts:
            version = attempt.get("version")
            if type(version) is not int or not 0 <= version <= 3 or version in listed:
                raise ValueError('Invalid or duplicate attempt version.')
            listed[version] = attempt
            versions[identifier].add(version)
        for version in versions[identifier]:
            tag = identifier + '_v' + f'{version:02d}'
            metadata = records.get((identifier, version), {})
            entry = listed.get(version, {})
            for record in (metadata, entry):
                if record.get('status') == 'reserved' or record.get('outcome_unknown'):
                    raise ValueError('Reconcile the pending attempt before another generation.')
            image = job["output"].parent / (tag + '.png')
            audit_path = support / 'audit' / (tag + '.json')
            if not image.exists():
                if (metadata.get('image') or entry.get('image') or audit_path.exists() or
                        not (metadata or entry) or
                        any(record and record.get('status') != 'error' for record in (metadata, entry))):
                    raise ValueError('Missing generated image or unresolved attempt history.')
                continue
            image = confined(sku, image)
            digest = files[image]
            relative = image.relative_to(sku).as_posix()
            if not metadata and not entry:
                raise ValueError('Reconcile the output with its attempt record first.')
            if metadata.get('embedded_metadata'):
                report = image.with_suffix('.md')
                if metadata.get('artifact_audit_pending') or not report.is_file():
                    raise ValueError('Repair the generation Markdown locally before another raster call.')
            for record in (metadata, entry):
                if record and (record.get('image') != relative or record.get('sha256') != digest):
                    raise ValueError('Generated image differs from its recorded attempt.')
            audit = read_json(confined(sku, audit_path))
            descriptor = read_json(confined(sku, item['source_json']))
            required = {criterion['id'] for criterion in descriptor['critical_features']}
            if (audit.get('image') != relative or audit.get('sha256') != digest or
                    audit.get('status') not in {'approved', 'rejected', 'rejected_at_limit'} or
                    not audit_complete(audit, required)):
                raise ValueError('Complete both visual audit passes for every existing image first.')
            if audit['status'] == 'approved':
                if (not audit_ready(audit, required) or item.get('selected') != relative or
                        entry.get('status') != 'approved' or metadata.get('status') == 'rejected_resolution'):
                    raise ValueError('Reconcile approved audit, delivery, and manifest selection first.')
            elif item.get('selected') == relative or entry.get('status') == 'approved':
                raise ValueError('Rejected audit conflicts with the manifest selection.')
    job['evidence_hashes'].update({path.relative_to(sku).as_posix(): digest
                                   for path, digest in files.items()})
    return versions[job['item_id']], any(versions.values())


def verify_history(job: dict, model: str) -> None:
    verify_ownership(job)
    if model != job['execution']['generation_model']:
        raise ValueError('Generation must use the resolved execution model.')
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
    has_scoped_marks = any(
        isinstance(attr, dict) and attr.get('status') == 'confirmed' and attr.get('surface_scoped_mark') is True
        for attr in truth.get('traceable_attributes', [])
    )
    if has_scoped_marks and validate_prompt_prior_guard(job["prompt"], truth):
        raise ValueError('Prompt violates surface-scoped mark preservation or anti-prior isolation rules.')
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
    # Also recheck originals not attached to this particular raster operation.
    job['evidence_hashes'].update(job['input_hashes'])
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
    versions, has_history = verify_prior_audits(job, manifest)
    if versions != set(range(job["version"])):
        raise ValueError('Version does not match cumulative history; reconcile reservations and files.')
    frozen = {"resolution": job["resolution"], "aspect_ratio": job["aspect_ratio"], "model": model,
              "generation_backend": job["execution"]["generation_backend"],
              "execution_sha256": job["execution_sha256"],
              "direction_input_hashes": job["extra_hashes"],
              "source_hashes": job["input_hashes"],
              "evidence_document_hashes": {
                  path: digest for path, digest in evidence_result["document_hashes"].items()
                  if path != (support / 'manifest.json').relative_to(job['sku']).as_posix()},
              "description_audit_sha256": hashlib.sha256(audit_data).hexdigest(),
              "planned_items": [{key: entry.get(key) for key in
                                 ('id', 'type', 'source', 'source_json', 'scene_case_id')}
                                for entry in manifest['items']]}
    path = support / "image_settings.json"
    if path.exists():
        previous = json.loads(path.read_text(encoding="utf-8-sig"))
        if any(previous.get(key) != value for key, value in frozen.items()):
            raise ValueError('Resume must preserve frozen settings, original sources, evidence, and planned items.')
    else:
        if has_history:
            raise ValueError('Existing attempts require their original frozen evidence baseline; do not recreate it.')
        config.atomic_json(path, frozen)
    job['evidence_hashes'][path.relative_to(job['sku']).as_posix()] = hashlib.sha256(stable_bytes(path)).hexdigest()


def save_attempt(job: dict, info: dict) -> None:
    verify_ownership(job)
    config.atomic_json(job['metadata'], info)


def openai_image(result: dict) -> dict:
    'The Image API returns base64 in data[0].b64_json for GPT Image models.'
    images = result.get("data")
    if isinstance(images, list) and images and isinstance(images[0], dict) and images[0].get("b64_json"):
        return {"data": images[0]["b64_json"]}
    raise ValueError('API returned no image file.')


def image_part(result: dict) -> dict:
    if isinstance(result.get("output_image"), dict) and result["output_image"].get("data"):
        return result["output_image"]
    parts = [part for step in result.get("steps", []) for part in step.get("content", []) if isinstance(part, dict)]
    parts += [part for part in result.get("outputs", []) if isinstance(part, dict)]
    for part in reversed(parts):
        if part.get("type") == "image" and part.get("data"):
            return part
    raise ValueError('API returned no image file.')


def generate(root: Path, request_path: Path, directory: Path, call=None) -> dict:
    # Resolve backend intent before reading configuration or decrypting a credential.
    job = resolve_job(root, request_path)
    verify_ownership(job)
    provider = config.provider_of(job['execution']['generation_backend'])
    call = call or (openai_call if provider == "openai" else api_call)
    if provider == "openai" and len(job["prompt"]) > OPENAI_PROMPT_LIMIT:
        raise ValueError('Prompt exceeds the OpenAI Image API limit of 32,000 characters; no call was reserved.')
    public, _ = config.load(directory, credentials=False, provider=provider)
    model = job['execution']['generation_model']
    key = None
    lock = job["sku"] / "sys" / "raster-api.lock"
    config.no_links(lock)
    lock_data = json.dumps({"pid": os.getpid(), "run": job["run"], "owner": job['owner']}).encode('ascii')
    with lock.open("xb") as stream:
        stream.write(lock_data)
        stream.flush()
        os.fsync(stream.fileno())
        lock_identity = os.fstat(stream.fileno())
    info, reserved = {}, False
    try:
        verify_history(job, model)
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
            encoded = base64.b64encode(data).decode("ascii")
            if provider == "openai":
                url = "data:" + mimetypes.guess_type(path.name)[0] + ";base64," + encoded
                if len(url) > OPENAI_IMAGE_URL_LIMIT:
                    raise ValueError('A reference is too large for the OpenAI Image API; no call was reserved.')
                payload_images.append({"image_url": url})
            else:
                payload_images.append({"type": "image", "mime_type": mimetypes.guess_type(path.name)[0], "data": encoded})
        for source, digest in job["evidence_hashes"].items():
            if hashlib.sha256(stable_bytes(confined(job["sku"], source))).hexdigest() != digest:
                raise ValueError('Documentary evidence changed before reservation.')
        authenticated_settings, key = config.load(directory, provider=provider)
        if authenticated_settings != public:
            raise ValueError("API configuration changed during preparation; no call was reserved.")
        verify_ownership(job)
        if provider == "openai":
            # Explicit pixel size from the adapter table; quality stays at the provider default (auto).
            size = str(job["minimum_width"]) + "x" + str(job["minimum_height"])
            payload = {"model": model, "prompt": job["prompt"], "images": payload_images,
                       "size": size, "output_format": "png", "n": 1}
            sent = {"model": model, "size": size, "output_format": "png", "n": 1,
                    "endpoint": "images/edits", "input_ordering": "reference_images_field"}
        else:
            payload = {
                "model": model,
                "input": payload_images + [{"type": "text", "text": job["prompt"]}],
                "response_format": {"type": "image", "mime_type": "image/png", "image_size": job["resolution"], "aspect_ratio": job["aspect_ratio"]},
            }
            sent = {"model": payload["model"], "response_format": payload["response_format"],
                    "api_revision": "2026-05-20", "input_ordering": "references_before_prompt"}
        info = {
            "provider": provider, "model": model, "version": job["version"],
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
            "parameters_sent": sent,
            "payload_sha256": hashlib.sha256(json.dumps(payload).encode("utf-8")).hexdigest(),
            "seed": None, "seed_supported_by_adapter": False, "exact_reproduction_guaranteed": False,
            "generation_configuration": generation_configuration(job),
        }
        job["metadata"].parent.mkdir(parents=True, exist_ok=True)
        with job["metadata"].open("x", encoding="utf-8") as stream:
            json.dump(info, stream, ensure_ascii=True, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        reserved = True
        verify_ownership(job)
        deadline = time.monotonic() + public["timeout_seconds"]
        result = call(key, payload, public["timeout_seconds"])
        while True:
            if result.get("id"):
                if not re.fullmatch(r"[A-Za-z0-9_-]+", result["id"]):
                    raise ValueError('API returned an invalid identifier.')
                info["interaction_id"] = result["id"]
                save_attempt(job, info)
            status = result.get("status")
            if status not in {"in_progress", "requires_action"}:
                break
            if status == "requires_action" or not info["interaction_id"] or time.monotonic() >= deadline:
                raise ValueError('Operation incomplete; preserve its ID and reconcile before continuing.')
            time.sleep(2)
            if time.monotonic() >= deadline:
                raise ValueError('Timeout reached; reconcile the saved ID without a new POST.')
            remaining = max(1, int(deadline - time.monotonic()))
            verify_ownership(job)
            result = call(key, None, remaining, info["interaction_id"])
        verify_ownership(job)
        part = openai_image(result) if provider == "openai" else image_part(result)
        data = base64.b64decode(part["data"], validate=True)
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            mismatch = job["support"] / 'returns' / (job["tag"] + ".bin")
            config.no_links(mismatch)
            mismatch.parent.mkdir(parents=True, exist_ok=True)
            with mismatch.open("xb") as stream:
                stream.write(data)
            # The paid result is converted when possible; the received bytes stay in support.
            info.update(received_file=mismatch.relative_to(job["sku"]).as_posix(),
                        received_sha256=hashlib.sha256(data).hexdigest())
            save_attempt(job, info)
            data = received_png(data)
            info["converted_to_png"] = True
        info["completed_at"] = datetime.now(timezone.utc).isoformat()
        # Add provenance without decoding/re-encoding pixels, before the final hash/audit binding.
        try:
            data, measured = annotate_png(data, job, info)
        except Exception:
            # Metadata/CRC failure must not discard an already received raster result.
            verify_ownership(job)
            returned = job["support"] / "returns" / (job["tag"] + ".png")
            config.no_links(returned)
            returned.parent.mkdir(parents=True, exist_ok=True)
            with returned.open("xb") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            info["returned_file"] = returned.relative_to(job["sku"]).as_posix()
            info["returned_sha256"] = hashlib.sha256(data).hexdigest()
            save_attempt(job, info)
            raise
        job["output"].parent.mkdir(parents=True, exist_ok=True)
        with job["output"].open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        png_dimensions(job["output"])
        info.update({
            "image": job["output"].relative_to(job["sku"]).as_posix(),
            **measured, "sha256": hashlib.sha256(data).hexdigest(),
            "generation_audit": job["output"].with_suffix(".md").relative_to(job["sku"]).as_posix(),
            "artifact_audit_pending": True,
        })
        save_attempt(job, info)
        verify_ownership(job)
        info["metadata_copy"] = write_copy(job, data, info)
        write_audit(job, info)
        info.pop("artifact_audit_pending")
        save_attempt(job, info)
        return info
    except Exception:
        if reserved:
            # HTTP bodies, provider text, and arbitrary exceptions may contain secrets.
            if not info.get("image"):
                info.update(status="error", error='Attempt consumed. Check authentication, quota, files, and operation ID; do not retry automatically.', outcome_unknown=True)
            # If ownership was lost, leave the exclusive reservation untouched.
            # It remains pending and must be reconciled rather than resent.
            save_attempt(job, info)
            # Preserve a readable audit of failures too. A report-write failure must not hide the reservation.
            try:
                verify_ownership(job)
                info["generation_audit"] = write_audit(job, info)
                info.pop("artifact_audit_pending", None)
                save_attempt(job, info)
            except (OSError, ValueError, KeyError, TypeError):
                pass
        raise ValueError('Generation interrupted. Check configuration, history, lock, paths, and metadata; no retry was made.') from None
    finally:
        key = None
        # Never remove a lock replaced by a different executor.
        if lock.exists():
            current = lock.stat()
            if (current.st_dev, current.st_ino) == (lock_identity.st_dev, lock_identity.st_ino) and stable_bytes(lock) == lock_data:
                lock.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--request", type=Path)
    parser.add_argument('--root', type=Path)
    parser.add_argument("--provider", choices=config.PROVIDERS, default="gemini",
                        help="personal settings read by --check")
    parser.add_argument("--config-dir", type=Path, default=config.config_directory())
    args = parser.parse_args()
    try:
        if args.check:
            public, _ = config.load(args.config_dir, credentials=False, provider=args.provider)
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
