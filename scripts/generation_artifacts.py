# SPDX-License-Identifier: Apache-2.0
"""Local PNG provenance and per-attempt Markdown; never calls a generator or reads credentials."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import struct
import sys
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import configuration as config
from inspect_files import confined, PNG_SIGNATURE
from evidence import stable_bytes

IDENTITY = "EVA Foton - Evidence Algorithm"
COPYRIGHT = "Copyright (c) 2026 EVA Foton - Evidence Algorithm; Alexandre do Vale Brostel"
QUALITY_NOTICE = ("For the expected EVA Foton quality, prefer 2K or higher with a configured API key "
                  "and --api. The native Antigravity/Codex default is 1K.")
PRIVATE_FIELD = re.compile(r"(?:api.?key|credential|password|secret|token|authorization|headers)", re.I)
SECRET_VALUE = re.compile(r"AIza[A-Za-z0-9_-]{20,}|\bsk-[A-Za-z0-9_-]{16,}|\bBearer\s+\S+", re.I)
OWNED_KEYS = {b"EVA Foton", b"EVA Foton Copyright"}


def public_value(value):
    """Only generation inputs are supplied; additionally redact credential-shaped fields/values."""
    if isinstance(value, dict):
        return {key: "[REDACTED]" if PRIVATE_FIELD.search(key) else public_value(item)
                for key, item in value.items()}
    if isinstance(value, list):
        return [public_value(item) for item in value]
    if isinstance(value, str):
        return SECRET_VALUE.sub("[REDACTED]", value)
    return value


def generation_configuration(job: dict) -> dict:
    execution = job["execution"]
    command = "$eva-foton " + execution["profile"] + " " + execution["mode"]
    if execution["mode"] != "studio":
        command += " auto" if execution["autonomous_scene"]["enabled"] else " custom"
    if execution["generation_backend"] == "gemini_api":
        command += " --api --model " + execution["generation_model"]
    command += " --res " + job["resolution"] + " --ratio " + job["aspect_ratio"]
    result = {
        "command_equivalent": command,
        "command_description": "Resolved execution configuration below includes all custom direction; "
                               "the command equivalent summarizes routing and delivery, not the original shell text.",
        "execution_request": execution,
        "execution_sha256": job["execution_sha256"],
        "scene_case_id": job["scene_case_id"],
        "custom_scene": None,
    }
    if execution["scene_file"]:
        path = confined(job["sku"], execution["scene_file"])
        data = stable_bytes(path)
        digest = hashlib.sha256(data).hexdigest()
        if job["extra_hashes"].get(path.relative_to(job["sku"]).as_posix()) != digest:
            raise ValueError("Custom scene changed before artifact preparation.")
        result["custom_scene"] = {"file": execution["scene_file"], "sha256": digest,
                                  "configuration": json.loads(data.decode("utf-8-sig"))}
    return public_value(result)


def png_chunks(data: bytes) -> list[tuple[bytes, bytes, bytes]]:
    """Validate the container; retain every original non-EVA chunk byte for byte."""
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("Generated deliverables must use the PNG output contract.")
    chunks, offset, has_data = [], 8, False
    while offset < len(data):
        if offset + 12 > len(data):
            raise ValueError("Truncated PNG chunk.")
        length, kind = struct.unpack_from(">I4s", data, offset)
        end = offset + 12 + length
        if length > 128 * 1024 * 1024 or end > len(data):
            raise ValueError("Invalid PNG chunk size.")
        body = data[offset + 8:end - 4]
        if zlib.crc32(kind + body) & 0xffffffff != struct.unpack_from(">I", data, end - 4)[0]:
            raise ValueError("Invalid PNG CRC.")
        if not chunks and (kind != b"IHDR" or length != 13):
            raise ValueError("Missing PNG dimensions.")
        if kind == b"IHDR" and (chunks or length != 13 or min(struct.unpack(">II", body[:8])) <= 0):
            raise ValueError("Invalid PNG dimensions.")
        chunks.append((kind, body, data[offset:end]))
        has_data |= kind == b"IDAT" and length > 0
        offset = end
        if kind == b"IEND":
            if length or offset != len(data) or not has_data:
                raise ValueError("Invalid PNG ending.")
            return chunks
    raise ValueError("Missing PNG ending.")


def text_chunk(key: str, value: str) -> bytes:
    # Uncompressed UTF-8 iTXt, with empty language and translated keyword.
    body = key.encode("latin-1") + b"\0\0\0\0\0" + value.encode("utf-8")
    return struct.pack(">I", len(body)) + b"iTXt" + body + struct.pack(">I", zlib.crc32(b"iTXt" + body) & 0xffffffff)


def annotate_png(data: bytes, job: dict, info: dict) -> tuple[bytes, dict]:
    chunks = png_chunks(data)
    width, height = struct.unpack(">II", chunks[0][1][:8])
    minimum_width, minimum_height = job["minimum_width"], job["minimum_height"]
    ratio_matches = width * minimum_height == height * minimum_width
    meets = width >= minimum_width and height >= minimum_height and ratio_matches
    metadata = public_value({
        "schema_version": 1, "creator": IDENTITY, "copyright": COPYRIGHT,
        "software": "EVA Foton " + config.VERSION,
        "sku": job["sku"].name, "run": job["run"], "item_id": job["item_id"], "version": job["version"],
        "generation_backend": job["execution"]["generation_backend"],
        "generation_model": info.get("model"), "completed_at": info["completed_at"],
        "image_tool": info.get("image_tool"), "raster_model": info.get("raster_model"),
        "width": width, "height": height, "resolution": job["resolution"],
        "aspect_ratio": job["aspect_ratio"], "matches_requested_aspect_ratio": ratio_matches,
        "meets_requested_resolution": meets,
        "configuration": info["generation_configuration"],
        "parameters_sent": info.get("parameters_sent"),
        "prompt_file": info.get("prompt_file"), "prompt_sha256": info.get("prompt_sha256"),
        "request_sha256": job["request_sha256"], "references": info.get("references", []),
        "local_upscale_applied": False, "native_resolution_verified": False,
    })
    fields = {"EVA Foton": json.dumps(metadata, ensure_ascii=True, separators=(",", ":")),
              "EVA Foton Copyright": COPYRIGHT}
    # Respect provider copyright, EXIF, profiles, provenance, and other existing metadata.
    existing_keys = {body.split(b"\0", 1)[0] for kind, body, _ in chunks
                     if kind in {b"iTXt", b"tEXt", b"zTXt"}}
    for key, value in (("Copyright", COPYRIGHT), ("Software", "EVA Foton " + config.VERSION),
                       ("Author", IDENTITY), ("Creation Time", info["completed_at"]),
                       ("Image Width", str(width)), ("Image Height", str(height)),
                       ("Resolution", job["resolution"]), ("Aspect Ratio", job["aspect_ratio"]),
                       ("Description", IDENTITY + "; generation settings in the EVA Foton iTXt field.")):
        if key.encode("latin-1") not in existing_keys:
            fields[key] = value
    output = bytearray(PNG_SIGNATURE)
    for kind, body, raw in chunks:
        if kind == b"IEND":
            for key, value in fields.items():
                output.extend(text_chunk(key, value))
        if kind in {b"iTXt", b"tEXt", b"zTXt"} and body.split(b"\0", 1)[0] in OWNED_KEYS:
            continue
        output.extend(raw)
    return bytes(output), {"width": width, "height": height,
                           "meets_requested_resolution": meets,
                           "matches_requested_aspect_ratio": ratio_matches,
                           "embedded_metadata": "PNG iTXt; EVA Foton schema 1",
                           "status": "generated_requires_visual_audit" if meets else "rejected_resolution"}


def atomic_bytes(path: Path, data: bytes) -> None:
    config.no_links(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + "." + secrets.token_hex(8) + ".tmp")
    try:
        with temporary.open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def write_audit(job: dict, info: dict) -> str:
    """One deterministic Markdown per reserved attempt; safe to repair without another raster call."""
    safe = public_value(info)
    filename = job["tag"] + ".md"
    path = job["output"].parent / filename
    lines = ["# " + IDENTITY + " - Generation audit", "", COPYRIGHT, "", QUALITY_NOTICE, "",
             "Run: " + job["run"] + "; attempt: " + job["tag"] + ".", "",
             "Technical status: " + safe["status"] + ". Visual approval is recorded separately in sys/RUN/audit.", "",
             "## Generated files", ""]
    if safe.get("image"):
        lines += ["- " + Path(safe["image"]).name,
                  "- Dimensions: " + str(safe["width"]) + " x " + str(safe["height"]) + " pixels",
                  "- Requested resolution: " + safe["resolution"] + "; ratio: " + safe["aspect_ratio"],
                  "- Final SHA-256 (after metadata): " + safe["sha256"]]
    else:
        lines += ["No generated file confirmed; preserve the reservation and reconcile any unknown outcome."]
    lines += ["- " + filename, "", "## Command and complete resolved configuration", "",
              "The command equivalent describes routing/delivery. All direction, auto cases, and custom scene settings "
              "are preserved below; credential-shaped fields are redacted.", ""]
    configuration = json.dumps(safe["generation_configuration"], ensure_ascii=True, indent=2)
    # Indented blocks cannot be closed by arbitrary backticks inside supplied scene strings.
    lines += ["    " + line for line in configuration.splitlines()]
    lines += ["", "## Recorded execution", ""]
    details = {key: value for key, value in safe.items()
               if key not in {"generation_configuration", "artifact_audit_pending"}}
    lines += ["    " + line for line in json.dumps(details, ensure_ascii=True, indent=2).splitlines()]
    lines += ["", "This audit records generation settings and file integrity. Visual fidelity requires both audit passes. "
              "Physical camera settings, DPI and exact reproduction are not inferred.", ""]
    atomic_bytes(path, "\n".join(lines).encode("utf-8"))
    return path.relative_to(job["sku"]).as_posix()


def finalize(root: Path, request: Path) -> dict:
    # Imported only for this CLI, avoiding circular imports in the API adapter.
    from generate_image import resolve_job, verify_ownership
    job = resolve_job(root, request, backend=None)
    verify_ownership(job)
    lock = job["sku"] / "sys" / "raster-api.lock"
    config.no_links(lock)
    lock_data = json.dumps({"owner": job["owner"], "run": job["run"], "stage": "artifacts"}).encode("ascii")
    with lock.open("xb") as stream:
        stream.write(lock_data)
        stream.flush()
        os.fsync(stream.fileno())
        identity = os.fstat(stream.fileno())
    try:
        verify_ownership(job)
        info = json.loads(stable_bytes(confined(job["sku"], job["metadata"])).decode("utf-8-sig"))
        data = stable_bytes(confined(job["sku"], job["output"]))
        if (info.get("prompt_sha256") != job["prompt_sha256"] or
                info.get("execution_sha256") != job["execution_sha256"]):
            raise ValueError("Reservation must bind the unchanged prompt and execution contract.")
        if info.get("embedded_metadata"):
            if info.get("sha256") != hashlib.sha256(data).hexdigest():
                raise ValueError("Finalized output changed; do not rewrite an audited image.")
            # Idempotent report repair, including after interrupted API finalization.
            verify_ownership(job)
            info["generation_audit"] = write_audit(job, info)
            info.pop("artifact_audit_pending", None)
            verify_ownership(job)
            config.atomic_json(job["metadata"], info)
            return info
        if (job["execution"]["generation_backend"] != "native" or
                info.get("status") != "reserved" or info.get("outcome_unknown")):
            raise ValueError("Only a native reservation may finalize a newly received image.")
        if (job["support"] / "audit" / (job["tag"] + ".json")).exists():
            raise ValueError("Finalize metadata before creating a visual audit; never rewrite inspected bytes.")
        frozen = json.loads(stable_bytes(confined(job["sku"], job["support"] / "image_settings.json")).decode("utf-8-sig"))
        if (frozen.get("execution_sha256") != job["execution_sha256"] or
                frozen.get("generation_backend") != "native" or
                frozen.get("resolution") != job["resolution"] or
                frozen.get("aspect_ratio") != job["aspect_ratio"] or
                frozen.get("model") is not None or
                frozen.get("direction_input_hashes") != job["extra_hashes"]):
            raise ValueError("Native finalization must preserve frozen settings and direction.")
        references = []
        for path in job["refs"]:
            relative = path.relative_to(job["sku"]).as_posix()
            digest = hashlib.sha256(stable_bytes(path)).hexdigest()
            if relative in frozen.get("source_hashes", {}) and frozen["source_hashes"][relative] != digest:
                raise ValueError("Original reference changed.")
            references.append({"source": relative, "sha256": digest})
        info.update({"generation_backend": "native", "model": None,
                     "item_id": job["item_id"], "version": job["version"],
                     "resolution": job["resolution"], "aspect_ratio": job["aspect_ratio"],
                     "prompt_file": job["prompt_file"].relative_to(job["sku"]).as_posix(),
                     "request_sha256": job["request_sha256"], "references": references,
                     "completed_at": datetime.now(timezone.utc).isoformat(),
                     "local_upscale_applied": False, "native_resolution_verified": False,
                     "generation_configuration": generation_configuration(job)})
        # parameters_sent may contain the exact native tool arguments saved by the orchestrator.
        # Absence stays null; the requested contract is never presented as proof of tool support.
        info = public_value(info)
        data, measured = annotate_png(data, job, info)
        verify_ownership(job)
        atomic_bytes(job["output"], data)
        info.update(measured, image=job["output"].relative_to(job["sku"]).as_posix(),
                    sha256=hashlib.sha256(data).hexdigest())
        info["generation_audit"] = job["output"].with_suffix(".md").relative_to(job["sku"]).as_posix()
        info["artifact_audit_pending"] = True
        verify_ownership(job)
        config.atomic_json(job["metadata"], info)
        verify_ownership(job)
        write_audit(job, info)
        info.pop("artifact_audit_pending")
        verify_ownership(job)
        config.atomic_json(job["metadata"], info)
        return info
    finally:
        if lock.exists():
            current = lock.stat()
            if (current.st_dev, current.st_ino) == (identity.st_dev, identity.st_ino) and stable_bytes(lock) == lock_data:
                lock.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--request", required=True, type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(public_value(finalize(args.root.resolve(strict=True), args.request)), ensure_ascii=True, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError):
        print(json.dumps({"error": "Artifact finalization refused; check ownership, reservation, frozen settings and PNG. "
                                   "Preserve returned bytes and repair locally; never regenerate to repair an audit."}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
