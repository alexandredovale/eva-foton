# SPDX-License-Identifier: Apache-2.0
"""Inspeção local somente leitura para o EVA Foton (evidencia algoritmica visual). Python 3.11+, sem rede."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import struct
import zlib


PHOTOS = {".jpg", ".jpeg", ".png", ".webp"}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def confined(root: Path, value: str | Path) -> Path:
    """Rejeita escapes e links, inclusive junções quando identificáveis."""
    root = root.resolve(strict=True)
    path = Path(value)
    path = path if path.is_absolute() else root / path
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(root):
        raise ValueError("Caminho fora da raiz autorizada.")
    for part in (path, *path.parents):
        is_junction = getattr(part, "is_junction", lambda: False)
        if part.is_symlink() or is_junction():
            raise ValueError("Links e junções não são fontes autorizadas.")
        if part == root:
            break
    return resolved


def png_dimensions(path: Path) -> tuple[int, int]:
    """Confere chunks e CRC; não certifica decodificação dos pixels."""
    with path.open("rb") as stream:
        if stream.read(8) != PNG_SIGNATURE:
            raise ValueError("Assinatura PNG inválida.")
        dimensions = None
        has_data = False
        while True:
            header = stream.read(8)
            if len(header) != 8:
                raise ValueError("PNG truncado.")
            length, kind = struct.unpack(">I4s", header)
            if length > 128 * 1024 * 1024:
                raise ValueError("Chunk PNG excessivo.")
            if dimensions is None and (kind != b"IHDR" or length != 13):
                raise ValueError("Cabeçalho IHDR inválido.")
            checksum = zlib.crc32(kind)
            data_header = b""
            remaining = length
            while remaining:
                chunk = stream.read(min(remaining, 1024 * 1024))
                if not chunk:
                    raise ValueError("PNG truncado.")
                if kind == b"IHDR":
                    data_header += chunk
                checksum = zlib.crc32(chunk, checksum)
                remaining -= len(chunk)
            stored = stream.read(4)
            if len(stored) != 4 or checksum & 0xFFFFFFFF != struct.unpack(">I", stored)[0]:
                raise ValueError("CRC PNG inválido.")
            if kind == b"IHDR":
                if dimensions is not None:
                    raise ValueError("IHDR duplicado.")
                dimensions = struct.unpack(">II", data_header[:8])
                if min(dimensions) <= 0:
                    raise ValueError("Dimensões PNG inválidas.")
            if kind == b"IDAT" and length:
                has_data = True
            if kind == b"IEND":
                if length or not has_data or stream.read(1):
                    raise ValueError("Encerramento PNG inválido.")
                return dimensions


def inspect(path: Path, relative_to: Path) -> dict:
    before = path.stat()
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    result = {
        "source": path.relative_to(relative_to).as_posix(),
        "sha256": digest.hexdigest(),
        "bytes": before.st_size,
    }
    if path.suffix.lower() == ".png":
        result["width"], result["height"] = png_dimensions(path)
        result["png_chunks_crc_checked"] = True
    after = path.stat()
    if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
        raise ValueError("Arquivo alterado durante a inspeção; repita com a fonte estável.")
    return result


def inventory(root: Path, sku: str | Path) -> dict:
    directory = confined(root, sku)
    if not directory.is_dir():
        raise ValueError("O SKU deve ser um diretório.")
    result = {"sku": directory.name, "photos": []}
    for path in sorted(directory.iterdir(), key=lambda item: (item.name.casefold(), item.name)):
        suffix = path.suffix.lower()
        if suffix not in PHOTOS:
            continue
        candidate = confined(root, path)
        if candidate.is_file():
            result["photos"].append(inspect(candidate, directory))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raiz", required=True, type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sku")
    mode.add_argument("--arquivo")
    args = parser.parse_args()
    try:
        root = args.raiz.resolve(strict=True)
        if not root.is_dir():
            raise ValueError("A raiz deve ser um diretório autorizado.")
        if args.sku is not None:
            result = inventory(root, args.sku)
        else:
            path = confined(root, args.arquivo)
            if not path.is_file() or path.suffix.lower() not in PHOTOS | {".svg"}:
                raise ValueError("Informe uma foto ou arte SVG.")
            result = inspect(path, root)
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0
    except (OSError, ValueError):
        # Não imprimir conteúdo de arquivo, ambiente ou exceções com dados sensíveis.
        print(json.dumps({"error": "Inspeção recusada: confira raiz, caminhos, links, estabilidade da fonte e integridade PNG."}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
