# SPDX-License-Identifier: Apache-2.0
"""Local PNG/JPEG provenance and per-attempt Markdown; never calls a generator or reads credentials."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import secrets
import struct
import sys
from xml.sax.saxutils import escape
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import configuration as config
from inspect_files import confined, PNG_SIGNATURE
from evidence import stable_bytes

IDENTITY = "EVA Foton - Evidence Algorithm"
COPYRIGHT = "Copyright (c) 2026 EVA Foton - Evidence Algorithm"
QUALITY_NOTICE = ("For the expected EVA Foton quality, prefer 2K or higher with a configured API key "
                  "and --api or --openai. The native Antigravity/Codex default is 1K.")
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
    if execution["generation_backend"] in config.BACKENDS:
        switch = " --openai" if execution["generation_backend"] == "openai_api" else " --api"
        command += switch + " --model " + execution["generation_model"]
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


class Refused(ValueError):
    """A refusal whose fixed message is safe to print."""


def received_png(data: bytes) -> bytes:
    """Native tools may return JPEG or WEBP. Decode once into PNG; the received bytes are kept separately."""
    if data.startswith(PNG_SIGNATURE):
        return data
    try:
        from PIL import Image, ImageOps
    except ImportError:
        raise Refused("The generator returned a JPEG or WEBP and Pillow is not installed. Install Pillow, then run "
                      "this same command again; do not generate again.") from None
    try:
        with Image.open(io.BytesIO(data)) as image:
            if image.format not in {"JPEG", "WEBP"}:
                raise ValueError
            profile = image.info.get("icc_profile") if image.mode in {"RGB", "RGBA"} else None
            image = ImageOps.exif_transpose(image)
            if image.mode not in {"RGB", "RGBA", "L"}:
                image = image.convert("RGB")
            memory = io.BytesIO()
            image.save(memory, "PNG", icc_profile=profile)
    except Exception:
        raise Refused("The received file is not a readable PNG, JPEG or WEBP image.") from None
    return memory.getvalue()


def keep_received(job: dict, data: bytes) -> dict:
    """Preserve a non-PNG return byte for byte, including any provider provenance, before converting it."""
    if data.startswith(PNG_SIGNATURE):
        return {}
    suffix = ".jpg" if data.startswith(b"\xff\xd8") else ".webp" if data[8:12] == b"WEBP" else ".bin"
    path = job["support"] / "returns" / (job["tag"] + suffix)
    if path.exists():
        if stable_bytes(path) != data:
            raise Refused("Another received file is already stored for this version; use the next version.")
    else:
        atomic_bytes(path, data)
    return {"received_file": path.relative_to(job["sku"]).as_posix(),
            "received_sha256": hashlib.sha256(data).hexdigest(), "converted_to_png": True}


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
    return raw_chunk(b"iTXt", body)


def raw_chunk(kind: bytes, body: bytes) -> bytes:
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xffffffff)


def request_summary(settings: dict) -> str:
    """Profile, mode and strategy, such as "standard studio" or "advanced scene custom", without options."""
    words = settings["command_equivalent"].split()
    if words and words[0].startswith(("$", "/")):
        words = words[1:]
    end = next((index for index, word in enumerate(words) if word.startswith("--")), len(words))
    words = words[:end] or ["studio"]
    if words[0] not in {"standard", "advanced"}:
        contract = settings.get("execution_request")
        profile = contract.get("profile") if isinstance(contract, dict) else None
        words.insert(0, profile if profile in {"standard", "advanced"} else
                     "standard" if words[0] == "studio" else "advanced")
    return " ".join(words)


def property_fields(job: dict, info: dict, width: int, height: int) -> dict:
    """Readable values for the file properties shown by Windows and photo applications."""
    execution = job["execution"]
    settings = public_value(info["generation_configuration"])
    generator = info.get("model") or info.get("raster_model") or info.get("image_tool") or "not reported"
    comment = "\n".join((
        IDENTITY, "Command: " + settings["command_equivalent"],
        "Generator: " + execution["generation_backend"] + "; model: " + str(generator),
        "Requested: " + job["resolution"] + ", " + job["aspect_ratio"]
        + "; measured: " + str(width) + " x " + str(height) + " pixels",
        "Run: " + job["run"] + "; attempt: " + job["tag"] + "; generated at: " + info["completed_at"]))
    complete = comment + "\nConfiguration: " + json.dumps(settings, ensure_ascii=False, separators=(",", ":"))
    # One JPEG segment holds 64 KB. Never cut the settings: point to the PNG when they do not fit.
    if len(complete.encode("utf-16-le")) <= 40000:
        comment = complete
    else:
        comment += "\nComplete configuration: EVA Foton field of " + job["tag"] + ".png and " + job["tag"] + ".md"
    return public_value({
        "title": "EVA Foton - " + job["tag"],
        "subject": request_summary(settings), "comment": comment,
        "keywords": ["EVA Algorithm"],
        "software": "EVA Foton " + config.VERSION,
        "taken": datetime.fromisoformat(info["completed_at"]).astimezone()})


def exif_block(fields: dict) -> bytes:
    """Standard-library EXIF with the Windows XP* fields. No camera, lens, exposure or DPI is claimed."""
    def ascii_value(value):
        return 2, value.encode("utf-8") + b"\0"

    def windows_value(value):
        return 1, value.encode("utf-16-le") + b"\0\0"

    taken = fields["taken"]
    offset = taken.strftime("%z")
    stamp = ascii_value(taken.strftime("%Y:%m:%d %H:%M:%S"))
    zone = ascii_value(offset[:3] + ":" + offset[3:5])
    photo = {0x9000: (7, b"0232"), 0x9003: stamp, 0x9004: stamp, 0x9011: zone, 0x9012: zone}
    main = {0x010E: ascii_value(fields["title"]), 0x0131: ascii_value(fields["software"]),
            0x0132: stamp, 0x013B: ascii_value(IDENTITY), 0x8298: ascii_value(COPYRIGHT),
            0x8769: (4, b""), 0x9C9B: windows_value(fields["title"]),
            0x9C9C: windows_value(fields["comment"]), 0x9C9D: windows_value(IDENTITY),
            0x9C9E: windows_value(";".join(fields["keywords"])), 0x9C9F: windows_value(fields["subject"])}

    def directory(entries, start):
        table, extra = bytearray(struct.pack("<H", len(entries))), bytearray()
        place = start + 2 + 12 * len(entries) + 4
        for tag, (kind, value) in sorted(entries.items()):
            count = len(value) // 4 if kind == 4 else len(value)
            table += struct.pack("<HHI", tag, kind, count)
            if len(value) <= 4:
                table += value.ljust(4, b"\0")
            else:
                table += struct.pack("<I", place + len(extra))
                extra += value + b"\0" * (len(value) % 2)
        return bytes(table + b"\0\0\0\0" + extra)

    main[0x8769] = (4, b"\0\0\0\0")
    main[0x8769] = (4, struct.pack("<I", 8 + len(directory(main, 8))))
    first = directory(main, 8)
    return b"II*\0\x08\0\0\0" + first + directory(photo, 8 + len(first))


def xmp_packet(fields: dict) -> bytes:
    def text(value):  # XML 1.0 cannot carry control characters.
        return escape(re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]", " ", value))

    def language(name, value):
        return "<dc:" + name + '><rdf:Alt><rdf:li xml:lang="x-default">' + text(value) + "</rdf:li></rdf:Alt></dc:" + name + ">"

    keywords = "".join("<rdf:li>" + text(word) + "</rdf:li>" for word in fields["keywords"])
    return ('<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/">'
            '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:xmp="http://ns.adobe.com/xap/1.0/">'
            + language("title", fields["title"]) + language("rights", COPYRIGHT)
            + language("description", fields["title"])
            + "<dc:creator><rdf:Seq><rdf:li>" + text(IDENTITY) + "</rdf:li></rdf:Seq></dc:creator>"
            + "<dc:subject><rdf:Bag>" + keywords + "</rdf:Bag></dc:subject>"
            + "<xmp:CreatorTool>" + text(fields["software"]) + "</xmp:CreatorTool>"
            + "<xmp:CreateDate>" + fields["taken"].isoformat(timespec="seconds") + "</xmp:CreateDate>"
            + '</rdf:Description></rdf:RDF></x:xmpmeta><?xpacket end="r"?>').encode("utf-8")


def write_copy(job: dict, data: bytes, info: dict) -> dict:
    """JPEG copy whose metadata Windows shows in Properties. The audited deliverable remains the PNG."""
    path = job["output"].with_suffix(".jpg")
    result = {"file": None, "sha256": None, "reason": None}
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return {**result, "reason": "pillow_unavailable"}
    try:
        fields = property_fields(job, info, info["width"], info["height"])
        with Image.open(io.BytesIO(data)) as image:
            profile = image.info.get("icc_profile") if image.mode in {"RGB", "RGBA", "P"} else None
            image = ImageOps.exif_transpose(image)
            if image.mode in {"RGBA", "LA", "PA"} or "transparency" in image.info:
                image = image.convert("RGBA")
                image = Image.alpha_composite(Image.new("RGBA", image.size, "white"), image)
            memory = io.BytesIO()
            image.convert("RGB").save(memory, "JPEG", quality=95, subsampling=0, icc_profile=profile,
                                      exif=b"Exif\0\0" + exif_block(fields), xmp=xmp_packet(fields))
        copy = memory.getvalue()
        digest = hashlib.sha256(copy).hexdigest()
        recorded = (info.get("metadata_copy") or {}).get("sha256")
        if path.exists() and hashlib.sha256(stable_bytes(path)).hexdigest() not in {digest, recorded}:
            return {**result, "reason": "destination_exists"}
        atomic_bytes(path, copy)
    except Exception:
        # The copy is a convenience; its failure must never block or repeat a received generation.
        return {**result, "reason": "copy_failed"}
    return {"file": path.relative_to(job["sku"]).as_posix(), "sha256": digest, "reason": None}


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
    # EXIF and XMP are also read by photo applications; keep any provider block unchanged.
    properties = property_fields(job, info, width, height)
    readable = b""
    if not any(kind == b"eXIf" for kind, _, _ in chunks):
        readable += raw_chunk(b"eXIf", exif_block(properties))
    if b"XML:com.adobe.xmp" not in existing_keys:
        readable += text_chunk("XML:com.adobe.xmp", xmp_packet(properties).decode("utf-8"))
    for key, value in (("Copyright", COPYRIGHT), ("Software", "EVA Foton " + config.VERSION),
                       ("Author", IDENTITY), ("Creation Time", info["completed_at"]),
                       ("Image Width", str(width)), ("Image Height", str(height)),
                       ("Resolution", job["resolution"]), ("Aspect Ratio", job["aspect_ratio"]),
                       ("Description", IDENTITY + "; generation settings in the EVA Foton iTXt field.")):
        if key.encode("latin-1") not in existing_keys:
            fields[key] = value
    output = bytearray(PNG_SIGNATURE)
    for kind, body, raw in chunks:
        if kind == b"IDAT":  # Before the pixels, never between consecutive IDAT chunks.
            output.extend(readable)
            readable = b""
        if kind == b"IEND":
            for key, value in fields.items():
                output.extend(text_chunk(key, value))
        if kind in {b"iTXt", b"tEXt", b"zTXt"} and body.split(b"\0", 1)[0] in OWNED_KEYS:
            continue
        output.extend(raw)
    return bytes(output), {"width": width, "height": height,
                           "meets_requested_resolution": meets,
                           "matches_requested_aspect_ratio": ratio_matches,
                           "embedded_metadata": "PNG iTXt, eXIf, XMP; EVA Foton schema 1",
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
             *(["Finished directly: the run has no reservation or evidence records for this image.", ""]
               if safe.get("finalization") == "direct" else []),
             "Technical status: " + safe["status"] + ". Visual approval is recorded separately in sys/RUN/audit.", "",
             "## Generated files", ""]
    if safe.get("image"):
        lines += ["- " + Path(safe["image"]).name,
                  "- Dimensions: " + str(safe["width"]) + " x " + str(safe["height"]) + " pixels",
                  "- Requested resolution: " + safe["resolution"] + "; ratio: " + safe["aspect_ratio"],
                  "- Final SHA-256 (after metadata): " + safe["sha256"]]
        copy = safe.get("metadata_copy")
        if copy and copy["file"]:
            lines += ["- " + Path(copy["file"]).name + ": JPEG copy with the metadata shown in the file properties; "
                      "the audited original is the PNG", "- JPEG copy SHA-256: " + copy["sha256"]]
        elif copy:
            lines += ["- JPEG copy not created: " + copy["reason"]]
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


def finalize(root: Path, request: Path, received: Path | None = None) -> dict:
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
        if received is not None and not info.get("embedded_metadata"):
            incoming = received_bytes(received)
            if job["output"].exists() and stable_bytes(job["output"]) != incoming:
                raise Refused("This version already has another image.")
        else:
            incoming = stable_bytes(confined(job["sku"], job["output"]))
        data = incoming
        if (info.get("prompt_sha256") != job["prompt_sha256"] or
                info.get("execution_sha256") != job["execution_sha256"]):
            raise ValueError("Reservation must bind the unchanged prompt and execution contract.")
        if info.get("embedded_metadata"):
            if info.get("sha256") != hashlib.sha256(data).hexdigest():
                raise ValueError("Finalized output changed; do not rewrite an audited image.")
            # Idempotent report repair, including after interrupted API finalization.
            verify_ownership(job)
            info["metadata_copy"] = write_copy(job, data, info)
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
        info.update(keep_received(job, data))
        data = received_png(data)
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
        info["metadata_copy"] = write_copy(job, data, info)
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


def received_bytes(path: Path) -> bytes:
    config.no_links(path.absolute())
    if not path.is_file() or path.stat().st_size > 256 * 1024 * 1024:
        raise Refused("The received image was not found or is too large.")
    return stable_bytes(path)


def deliver(sku: Path, run: str, item: str, version: int, received: Path, command: str) -> dict:
    """Finish one native image when the run has no raster request. Never claims evidence or visual approval."""
    config.no_links(sku.absolute())
    sku = sku.resolve(strict=True)
    if not sku.is_dir() or any(not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", name) for name in (run, item)):
        raise Refused("Provide an existing --sku folder and simple --run and --item names, such as run_001 and scene_001.")
    if not 0 <= version <= 3:
        raise Refused("Version outside 0-3.")
    support, tag = sku / "sys" / run, item + "_v" + f"{version:02d}"
    if (support / "requests" / (tag + ".json")).exists():
        raise Refused("This attempt has a raster request: use --root and --request, with --received.")
    for path in (sku / "img" / run, support / "returns", support / "attempts"):
        config.no_links(path)
    received = received.absolute()
    if received.resolve().parent == sku:
        raise Refused("An original photograph cannot be delivered as a generated image.")
    # The local folder names the Windows user; it does not belong in a file that will be shared.
    command = re.sub(r"\s*--root(?:\s+|=)(?:\"[^\"]*\"|'[^']*'|\S+)", "", command).strip()
    if re.search(r"(?:^|\s)--(?:api|openai)(?:\s|$)", command):
        raise Refused("API generations are finished by scripts/generate_image.py.")
    contract = {}
    for name in ("execution_request.json", "request_contract.json"):
        if (support / name).is_file():
            contract = json.loads(stable_bytes(confined(sku, support / name)).decode("utf-8-sig"))
            break
    if not isinstance(contract, dict):
        contract = {}
    delivery = contract.get("delivery") if isinstance(contract.get("delivery"), dict) else {}
    modes = ("studio", "scene", "ugc", "lifestyle")
    mode = next((word for word in command.split() if word in modes), contract.get("mode"))
    mode = mode if mode in modes else "studio"
    option = lambda names: next(iter(re.findall(r"--(?:" + names + r")(?:\s+|=)(\S+)", command)), None)
    resolution = option("resolution|res") or delivery.get("resolution") or config.DEFAULT_RESOLUTION
    ratio = option("aspect-ratio|ratio") or delivery.get("aspect_ratio") or "3:2"
    width, height = config.dimensions(resolution, ratio)
    if not command:
        command = " ".join(str(word) for word in (contract.get("profile"), mode) if word)
        if mode != "studio" and isinstance(contract.get("autonomous_scene"), dict):
            command += " auto" if contract["autonomous_scene"].get("enabled") else " custom"
        command += " --res " + resolution + " --ratio " + ratio
    if not command.startswith(("$", "/")):
        command = "$eva-foton " + command
    job = {"sku": sku, "support": support, "run": run, "item_id": item, "version": version, "tag": tag,
           "output": sku / "img" / run / (tag + ".png"), "metadata": support / "attempts" / (tag + ".json"),
           "execution": {"mode": mode, "generation_backend": "native"}, "resolution": resolution,
           "aspect_ratio": ratio, "minimum_width": width, "minimum_height": height, "request_sha256": None}
    if job["metadata"].exists():
        info = json.loads(stable_bytes(job["metadata"]).decode("utf-8-sig"))
        if (info.get("finalization") != "direct" or not job["output"].is_file()
                or hashlib.sha256(stable_bytes(job["output"])).hexdigest() != info.get("sha256")
                or received.resolve() != job["output"].resolve()
                and hashlib.sha256(received_bytes(received)).hexdigest() != info.get("source_sha256")):
            raise Refused("This version already has a record; use the next --version.")
        data = stable_bytes(job["output"])  # Same image again: only recreate a missing copy or report.
    else:
        incoming = received_bytes(received)
        digest = hashlib.sha256(incoming).hexdigest()
        if job["output"].exists() and stable_bytes(job["output"]) != incoming:
            raise Refused("This version already has another image; use the next --version.")
        converted = received_png(incoming)
        info = {"finalization": "direct", "generation_backend": "native", "model": None, "item_id": item,
                "version": version, "resolution": resolution, "aspect_ratio": ratio, "source_sha256": digest,
                "completed_at": datetime.now(timezone.utc).isoformat(), "evidence_validation": "not_recorded",
                "local_upscale_applied": False, "native_resolution_verified": False,
                "generation_configuration": public_value({
                    "command_equivalent": command,
                    "command_description": "Equivalent command, without the local folder.",
                    "execution_request": contract or None, "custom_scene": None}),
                # The raw file may already sit under the name of the copy; its bytes are kept in sys/RUN/returns.
                "metadata_copy": {"file": None, "sha256": digest, "reason": None}}
        info.update(keep_received(job, incoming))
        data, measured = annotate_png(converted, job, info)
        atomic_bytes(job["output"], data)
        info.update(measured, image=job["output"].relative_to(sku).as_posix(),
                    sha256=hashlib.sha256(data).hexdigest())
    info["metadata_copy"] = write_copy(job, data, info)
    info["generation_audit"] = write_audit(job, info)
    config.atomic_json(job["metadata"], info)
    return info


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--received", type=Path, help="image file returned by the native tool: PNG, JPEG or WEBP")
    parser.add_argument("--root", type=Path)
    parser.add_argument("--request", type=Path)
    parser.add_argument("--sku", type=Path, help="folder with the original photographs")
    parser.add_argument("--run")
    parser.add_argument("--item")
    parser.add_argument("--version", type=int, default=0)
    parser.add_argument("--command", default="")
    args = parser.parse_args()
    if args.request:
        if not args.root or args.sku or args.run or args.item:
            parser.error("--request needs --root and does not accept --sku, --run or --item")
    elif not (args.received and args.sku and args.run and args.item):
        parser.error("provide --received, --sku, --run and --item, or --root and --request")
    try:
        if args.request:
            result = finalize(args.root.resolve(strict=True), args.request, args.received)
        else:
            result = deliver(args.sku, args.run, args.item, args.version, args.received, args.command)
        print(json.dumps(public_value(result), ensure_ascii=True, indent=2))
        return 0
    except Refused as exc:
        print(json.dumps({"error": str(exc)}))
        return 1
    except (OSError, ValueError, KeyError, TypeError):
        print(json.dumps({"error": "Artifact finalization refused; check ownership, reservation, frozen settings and PNG. "
                                   "Preserve returned bytes and repair locally; never regenerate to repair an audit."}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
