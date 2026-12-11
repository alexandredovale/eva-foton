# SPDX-License-Identifier: Apache-2.0
"""Configuracao pessoal; credenciais nunca sao impressas ou exportadas."""
from __future__ import annotations

import base64
import ctypes
import json
import os
from pathlib import Path
import re
import secrets

NAME = "eva-foton"
MODEL = "gemini-nano-banana-3"
SIZES = {
    "1:1": ((1024, 1024), (2048, 2048), (4096, 4096), (8192, 8192)),
    "3:2": ((1248, 832), (2496, 1664), (4992, 3328), (9984, 6656)),
    "2:3": ((832, 1248), (1664, 2496), (3328, 4992), (6656, 9984)),
    "16:9": ((1344, 756), (2720, 1530), (5440, 3060), (10880, 6120)),
    "9:16": ((756, 1344), (1530, 2720), (3060, 5440), (6120, 10880)),
}
RESOLUTIONS = ("1K", "2K", "4K", "8K")


def config_directory() -> Path:
    return Path.home() / ".config" / NAME


def dimensions(resolution: str, ratio: str) -> tuple[int, int]:
    if resolution not in RESOLUTIONS or ratio not in SIZES:
        raise ValueError("Resolucao ou proporcao nao suportada.")
    return SIZES[ratio][RESOLUTIONS.index(resolution)]


def valid_key(key: str) -> str:
    if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9_-]{16,512}", key):
        raise ValueError("Formato de chave invalido; use uma chave da API Gemini.")
    return key


def dpapi(data: bytes, decrypt: bool = False) -> bytes:
    """Protecao por usuario do Windows, sem dependencias externas."""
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
        raise ValueError("Nao foi possivel acessar a credencial protegida do Windows.")
    try:
        return ctypes.string_at(outgoing.data, outgoing.length)
    finally:
        kernel.LocalFree(ctypes.cast(outgoing.data, ctypes.c_void_p))


def no_links(path: Path) -> None:
    for part in (path, *path.parents):
        if part.is_symlink() or getattr(part, "is_junction", lambda: False)():
            raise ValueError("Configuracao nao pode usar links ou juncoes.")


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


def save(directory: Path, key: str, resolution: str = "4K", ratio: str = "3:2") -> None:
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
        raise ValueError("Restrinja settings.json ao usuario antes de usar a API.")
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema") != 1 or data.get("provider") != "gemini" or data.get("model") != MODEL:
        raise ValueError("Configuracao de provedor/modelo nao suportada.")
    dimensions(data.get("resolution"), data.get("aspect_ratio"))
    timeout = data.get("timeout_seconds", 600)
    if type(timeout) is not int or not 300 <= timeout <= 1800:
        raise ValueError("Timeout deve ser de 300 a 1800 segundos.")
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
        raise ValueError("Credencial pertence a outro ambiente; reconfigure localmente.")
    return public, valid_key(key)
