# SPDX-License-Identifier: Apache-2.0
'Personal configuration; credentials are never printed or exported.'
from __future__ import annotations

import base64
import ctypes
import json
import os
from pathlib import Path
import re
import secrets

NAME = "eva-foton"
VERSION = "2.0.5"
DEFAULT_RESOLUTION = "1K"
MODEL = "gemini-nano-banana-3"
SIZES = {
    "1:1": ((1024, 1024), (2048, 2048), (4096, 4096), (8192, 8192)),
    "3:2": ((1248, 832), (2496, 1664), (4992, 3328), (9984, 6656)),
    "2:3": ((832, 1248), (1664, 2496), (3328, 4992), (6656, 9984)),
    "16:9": ((1344, 756), (2720, 1530), (5440, 3060), (10880, 6120)),
    "9:16": ((756, 1344), (1530, 2720), (3060, 5440), (6120, 10880)),
}
RESOLUTIONS = ("1K", "2K", "4K", "8K")


def valid_model(model: str) -> str:
    'Only a model identifier, never a URL, endpoint, path, or credential.'
    if not isinstance(model, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", model):
        raise ValueError('Invalid Gemini model identifier.')
    return model


def model_catalog() -> dict:
    'Public editable aliases/capabilities; no account access or model calls.'
    path = Path(__file__).resolve().parents[1] / 'references' / 'gemini-models.json'
    no_links(path)
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(data, dict) or type(data.get('schema_version')) is not int or data['schema_version'] != 1:
        raise ValueError('Unsupported public model catalog.')
    models = data.get('models')
    if not isinstance(models, dict) or not models:
        raise ValueError('Missing public Gemini model catalog.')
    for alias, entry in models.items():
        if (not re.fullmatch(r'nano[a-z0-9][a-z0-9.-]{0,31}', alias) or
                not isinstance(entry, dict)):
            raise ValueError('Invalid Nano Banana alias.')
        valid_model(entry.get('model'))
        resolutions = entry.get('resolutions')
        if (not isinstance(resolutions, list) or not resolutions or
                any(not isinstance(value, str) or value not in RESOLUTIONS for value in resolutions) or
                len(resolutions) != len(set(resolutions))):
            raise ValueError('Invalid model resolution capabilities.')
    if models.get('nano3', {}).get('model') != MODEL:
        raise ValueError('The default nano3 alias must preserve the default model.')
    return models


def resolve_model(value: str | None) -> str:
    if value is None:
        return MODEL
    valid_model(value)
    return model_catalog().get(value, {}).get('model', value)


def validate_model_delivery(model: str, resolution: str, ratio: str) -> None:
    valid_model(model)
    dimensions(resolution, ratio)
    for entry in model_catalog().values():
        if entry['model'] == model and resolution not in entry['resolutions']:
            raise ValueError('Requested resolution is unsupported by the selected Gemini model.')


def config_directory() -> Path:
    return Path.home() / ".config" / NAME


def dimensions(resolution: str, ratio: str) -> tuple[int, int]:
    if resolution not in RESOLUTIONS or ratio not in SIZES:
        raise ValueError('Unsupported resolution or aspect ratio.')
    return SIZES[ratio][RESOLUTIONS.index(resolution)]


def valid_key(key: str) -> str:
    if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9_-]{16,512}", key):
        raise ValueError('Invalid key format; use a Gemini API key.')
    return key


def dpapi(data: bytes, decrypt: bool = False) -> bytes:
    """Windows user-bound credential protection without external dependencies."""
    from ctypes import wintypes

    class Blob(ctypes.Structure):
        _fields_ = [("length", wintypes.DWORD), ("data", ctypes.POINTER(ctypes.c_ubyte))]

    buffer = (ctypes.c_ubyte * len(data)).from_buffer_copy(data)
    incoming = Blob(len(data), buffer)
    outgoing = Blob()
    crypt = ctypes.WinDLL("crypt32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    function = crypt.CryptUnprotectData if decrypt else crypt.CryptProtectData
    function.restype = wintypes.BOOL
    function.argtypes = [ctypes.POINTER(Blob), ctypes.c_void_p, ctypes.POINTER(Blob), ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(Blob)]
    kernel.LocalFree.argtypes = [ctypes.c_void_p]
    kernel.LocalFree.restype = ctypes.c_void_p
    if not function(ctypes.byref(incoming), None, None, None, None, 1, ctypes.byref(outgoing)):
        raise ValueError('Could not access the Windows-protected credential.')
    try:
        return ctypes.string_at(outgoing.data, outgoing.length)
    finally:
        kernel.LocalFree(ctypes.cast(outgoing.data, ctypes.c_void_p))


def no_links(path: Path) -> None:
    for part in (path, *path.parents):
        if part.is_symlink() or getattr(part, "is_junction", lambda: False)():
            raise ValueError('Configuration cannot use links or junctions.')


def atomic_json(path: Path, value: dict, private: bool = False) -> None:
    no_links(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + "." + secrets.token_hex(8) + ".tmp")
    try:
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(value, stream, ensure_ascii=True, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        if private and os.name != "nt":
            path.chmod(0o600)
    finally:
        temporary.unlink(missing_ok=True)


def save(directory: Path, key: str, resolution: str = DEFAULT_RESOLUTION, ratio: str = "3:2") -> None:
    valid_key(key)
    dimensions(resolution, ratio)
    no_links(directory)
    directory.mkdir(parents=True, exist_ok=True)
    if os.name != "nt":
        directory.chmod(0o700)
    if os.name == "nt":
        credential = {"method": "windows-dpapi", "data": base64.b64encode(dpapi(key.encode("ascii"))).decode("ascii")}
    else:
        credential = {"method": "private-file", "data": key}
    atomic_json(directory / "settings.json", {
        "schema": 1, "provider": "gemini", "model": MODEL,
        "resolution": resolution, "aspect_ratio": ratio,
        "timeout_seconds": 600, "credential": credential,
    }, private=True)


def load(directory: Path, credentials: bool = True) -> tuple[dict, str | None]:
    path = directory / "settings.json"
    no_links(path)
    if os.name != "nt" and path.stat().st_mode & 0o077:
        raise ValueError('Restrict settings.json to its owner before using the API.')
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema") != 1 or data.get("provider") != "gemini":
        raise ValueError('Unsupported provider configuration.')
    valid_model(data.get('model'))
    dimensions(data.get("resolution"), data.get("aspect_ratio"))
    timeout = data.get("timeout_seconds", 600)
    if type(timeout) is not int or not 300 <= timeout <= 1800:
        raise ValueError('Timeout must be between 300 and 1800 seconds.')
    public = {k: data[k] for k in ("provider", "model", "resolution", "aspect_ratio")}
    public["timeout_seconds"] = timeout
    public["credential_configured"] = bool(data.get("credential", {}).get("data"))
    if not credentials:
        return public, None
    credential = data.get("credential", {})
    if credential.get("method") == "windows-dpapi" and os.name == "nt":
        key = dpapi(base64.b64decode(credential["data"], validate=True), decrypt=True).decode("ascii")
    elif credential.get("method") == "private-file" and os.name != "nt":
        key = credential["data"]
    else:
        raise ValueError('Credential belongs to another environment; configure it locally again.')
    return public, valid_key(key)
