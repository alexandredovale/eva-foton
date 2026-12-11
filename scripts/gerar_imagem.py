# SPDX-License-Identifier: Apache-2.0
"""Uma chamada raster reservada, sem retries; toda saida requer auditoria visual."""
from __future__ import annotations

import argparse
import base64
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

# Resolver somente os auxiliares ao lado deste script, inclusive com Python -I.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import configuracao as config
from inspecionar_arquivos import confined, png_dimensions

ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def api_call(key: str, payload: dict | None, timeout: int, interaction: str | None = None) -> dict:
    if interaction and not re.fullmatch(r"[A-Za-z0-9_-]+", interaction):
        raise ValueError("Identificador de operacao invalido.")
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
                raise ValueError("Resposta excede o limite local.")
            result = json.loads(raw)
            if not isinstance(result, dict):
                raise ValueError("Resposta invalida.")
            return result
    except urllib.error.HTTPError as exc:
        if exc.code in {401, 403}:
            raise ValueError("API recusou autenticacao ou acesso ao modelo; reconfigure localmente.") from None
        if exc.code == 429:
            raise ValueError("API atingiu cota ou limite; nao houve reenvio.") from None
        raise ValueError("API respondeu HTTP " + str(exc.code) + "; nao houve reenvio.") from None
    except (OSError, ValueError):
        raise ValueError("Falha de conexao ou resposta da API. Resultado pode ser incerto; nao reenviar a reserva.") from None


def resolve_job(root: Path, request_path: Path, defaults: dict) -> dict:
    request_path = confined(root, request_path)
    request = json.loads(request_path.read_text(encoding="utf-8"))
    sku = confined(root, request["sku_dir"])
    if not sku.is_dir():
        raise ValueError("SKU invalido.")
    run, item, version = request["run"], request["item_id"], request["version"]
    if not isinstance(run, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", run):
        raise ValueError("RUN invalido.")
    if not isinstance(item, str) or not re.fullmatch(r"studio_[0-9]{3,}", item):
        raise ValueError("Item invalido.")
    if type(version) is not int or not 0 <= version <= 3:
        raise ValueError("Versao fora de v00-v03.")
    support = confined(root, sku / "sys" / run)
    if not request_path.is_relative_to(support / "pedidos"):
        raise ValueError("Pedido deve estar no suporte/pedidos do lote.")
    for path in (sku / "img", sku / "img" / run, support / "tentativas", sku / "sys"):
        config.no_links(path)
        if not path.resolve().is_relative_to(sku):
            raise ValueError("Saida fora do SKU.")
    prompt_file = confined(root, request["prompt_file"])
    if not prompt_file.is_relative_to(support / "prompts"):
        raise ValueError("Prompt fora do suporte/prompts.")
    prompt = prompt_file.read_text(encoding="utf-8")
    if not prompt.strip():
        raise ValueError("Prompt vazio.")
    refs = [confined(root, path) for path in request["references"]]
    if not 1 <= len(refs) <= 5:
        raise ValueError("Forneca de uma a cinco referencias.")
    for path in refs:
        if not path.is_file() or not path.is_relative_to(sku) or path.is_relative_to(sku / "img"):
            raise ValueError("Referencia deve pertencer ao SKU e nao pode ser uma geracao anterior.")
        if path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
            raise ValueError("Referencia deve ser PNG, JPEG ou WEBP.")
    if sum(path.stat().st_size for path in refs) > 20 * 1024 * 1024:
        raise ValueError("Referencias excedem 20 MB.")
    # Pedido explicito por lote prevalece sobre o padrao pessoal da instalacao.
    resolution = request.get("resolution", defaults["resolution"])
    ratio = request.get("aspect_ratio", defaults["aspect_ratio"])
    width, height = config.dimensions(resolution, ratio)
    tag = item + "_v" + f"{version:02d}"
    return {
        "sku": sku, "support": support, "run": run, "item_id": item,
        "version": version, "tag": tag, "prompt": prompt, "prompt_file": prompt_file,
        "refs": refs, "resolution": resolution, "aspect_ratio": ratio,
        "minimum_width": width, "minimum_height": height,
        "output": sku / "img" / run / (tag + ".png"),
        "metadata": support / "tentativas" / (tag + ".json"),
    }


def verify_history(job: dict, model: str) -> None:
    support, item = job["support"], job["item_id"]
    progress_path = confined(job["sku"], support / "progress.json")
    progress = json.loads(progress_path.read_text(encoding="utf-8-sig"))
    if progress.get("descritivos_conformes") is not True:
        raise ValueError("Geracao bloqueada: consolide e audite os descritivos antes de gerar.")
    inventory = json.loads((support / "inventory.json").read_text(encoding="utf-8-sig"))
    if inventory.get("sku") != job["sku"].name or not inventory.get("photos"):
        raise ValueError("Inventario ausente ou divergente do SKU.")
    job["input_hashes"] = {}
    for entry in inventory.get("photos", []):
        source = confined(job["sku"], entry["source"])
        if source.parent != job["sku"] or hashlib.sha256(source.read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError("Fonte original alterada desde o inventario.")
        job["input_hashes"][entry["source"]] = entry["sha256"]
    originals = {entry["source"] for entry in inventory["photos"]}
    if not any(path.relative_to(job["sku"]).as_posix() in originals for path in job["refs"]):
        raise ValueError("Inclua ao menos uma foto original inventariada nas referencias.")
    manifest = json.loads((support / "manifesto.json").read_text(encoding="utf-8-sig"))
    if manifest.get("sku") != job["sku"].name:
        raise ValueError("Manifesto nao corresponde ao SKU.")
    matches = [entry for entry in manifest.get("items", []) if entry.get("id") == item and entry.get("type") == "studio"]
    if len(matches) != 1 or matches[0].get("selected"):
        raise ValueError("Item nao planejado, duplicado ou ja aprovado.")
    attempts = matches[0].get("attempts", [])
    versions = {entry["version"] for entry in attempts}
    pattern = re.compile(re.escape(item) + r"_v([0-9]{2})\.(png|json)")
    for folder in (job["output"].parent, support / "tentativas", support / "auditoria"):
        if folder.is_dir():
            config.no_links(folder)
            for path in folder.iterdir():
                match = pattern.fullmatch(path.name)
                if match:
                    versions.add(int(match[1]))
                    if folder == support / "tentativas" and path.suffix == ".json":
                        attempt_path = confined(job["sku"], path)
                        attempt = json.loads(attempt_path.read_text(encoding="utf-8-sig"))
                        if attempt.get("status") == "reserved" or attempt.get("outcome_unknown"):
                            raise ValueError("Reconcilie a tentativa pendente antes de iniciar outra versao.")
    if versions != set(range(job["version"])):
        raise ValueError("Versao nao corresponde ao historico cumulativo; reconcilie reservas e arquivos.")
    frozen = {"resolution": job["resolution"], "aspect_ratio": job["aspect_ratio"], "model": model}
    path = support / "image_settings.json"
    if path.exists():
        previous = json.loads(path.read_text(encoding="utf-8-sig"))
        if any(previous.get(key) != value for key, value in frozen.items()):
            raise ValueError("Retomada deve manter modelo, resolucao e proporcao do lote.")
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
    raise ValueError("API nao retornou arquivo de imagem.")


def generate(root: Path, request_path: Path, directory: Path, call=api_call) -> dict:
    public, key = config.load(directory)
    job = resolve_job(root, request_path, public)
    lock = job["sku"] / "sys" / "raster-api.lock"
    config.no_links(lock)
    with lock.open("x", encoding="ascii") as stream:
        stream.write(json.dumps({"pid": os.getpid(), "run": job["run"]}))
    info, reserved = {}, False
    try:
        verify_history(job, public["model"])
        if job["output"].exists() or job["metadata"].exists():
            raise ValueError("Tentativa ja existe; nenhum reenvio permitido.")
        # Leitura consistente das referencias antes da reserva e da chamada.
        references, payload_images = [], []
        for path in job["refs"]:
            before = path.stat()
            data = path.read_bytes()
            after = path.stat()
            if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                raise ValueError("Referencia alterada durante a leitura.")
            source = path.relative_to(job["sku"]).as_posix()
            digest = hashlib.sha256(data).hexdigest()
            if source in job["input_hashes"] and digest != job["input_hashes"][source]:
                raise ValueError("Referencia mudou depois da verificacao do inventario.")
            references.append({"source": source, "sha256": digest})
            payload_images.append({"type": "image", "mime_type": mimetypes.guess_type(path.name)[0], "data": base64.b64encode(data).decode("ascii")})
        info = {
            "provider": "gemini", "model": public["model"], "version": job["version"],
            "item_id": job["item_id"], "resolution": job["resolution"], "aspect_ratio": job["aspect_ratio"],
            "minimum_width": job["minimum_width"], "minimum_height": job["minimum_height"],
            "prompt_file": job["prompt_file"].relative_to(job["sku"]).as_posix(),
            "references": references, "status": "reserved", "interaction_id": None,
            "local_upscale_applied": False, "native_resolution_verified": False,
        }
        job["metadata"].parent.mkdir(parents=True, exist_ok=True)
        with job["metadata"].open("x", encoding="utf-8") as stream:
            json.dump(info, stream, ensure_ascii=True, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        reserved = True
        payload = {
            "model": public["model"],
            "input": [{"type": "text", "text": job["prompt"]}] + payload_images,
            "response_format": {"type": "image", "mime_type": "image/png", "image_size": job["resolution"], "aspect_ratio": job["aspect_ratio"]},
        }
        deadline = time.monotonic() + public["timeout_seconds"]
        result = call(key, payload, public["timeout_seconds"])
        while True:
            if result.get("id"):
                if not re.fullmatch(r"[A-Za-z0-9_-]+", result["id"]):
                    raise ValueError("API retornou identificador invalido.")
                info["interaction_id"] = result["id"]
                config.atomic_json(job["metadata"], info)
            status = result.get("status")
            if status not in {"in_progress", "requires_action"}:
                break
            if status == "requires_action" or not info["interaction_id"] or time.monotonic() >= deadline:
                raise ValueError("Operacao nao concluida; preserve o ID e reconcilie antes de continuar.")
            time.sleep(2)
            if time.monotonic() >= deadline:
                raise ValueError("Tempo limite atingido; reconcilie o ID salvo sem novo POST.")
            remaining = max(1, int(deadline - time.monotonic()))
            result = call(key, None, remaining, info["interaction_id"])
        part = image_part(result)
        data = base64.b64decode(part["data"], validate=True)
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            mismatch = job["support"] / "retornos" / (job["tag"] + ".bin")
            config.no_links(mismatch)
            mismatch.parent.mkdir(parents=True, exist_ok=True)
            with mismatch.open("xb") as stream:
                stream.write(data)
            raise ValueError("API retornou outro formato; bytes preservados no suporte, sem renomear como PNG.")
        job["output"].parent.mkdir(parents=True, exist_ok=True)
        with job["output"].open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        width, height = png_dimensions(job["output"])
        meets = width >= job["minimum_width"] and height >= job["minimum_height"]
        info.update({
            "image": job["output"].relative_to(job["sku"]).as_posix(),
            "width": width, "height": height, "sha256": hashlib.sha256(data).hexdigest(),
            "meets_requested_resolution": meets,
            "status": "generated_requires_visual_audit" if meets else "rejected_resolution",
        })
        config.atomic_json(job["metadata"], info)
        return info
    except Exception:
        if reserved:
            # Corpos HTTP, texto do provedor e excecoes arbitrarias podem conter segredos.
            info.update(status="error", error="Tentativa consumida. Confira autenticacao, cota, arquivos e ID da operacao; nao reenviar automaticamente.", outcome_unknown=True)
            config.atomic_json(job["metadata"], info)
        raise ValueError("Geracao interrompida. Confira configuracao, historico, trava, caminhos e metadados; nenhum reenvio foi feito.") from None
    finally:
        key = None
        lock.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--request", type=Path)
    parser.add_argument("--raiz", type=Path)
    parser.add_argument("--config-dir", type=Path, default=config.config_directory())
    args = parser.parse_args()
    try:
        if args.check:
            public, _ = config.load(args.config_dir, credentials=False)
            print(json.dumps(public, ensure_ascii=True, indent=2))
        else:
            if not args.raiz:
                raise ValueError("Informe --raiz para gerar.")
            result = generate(args.raiz.resolve(strict=True), args.request, args.config_dir)
            print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError):
        print(json.dumps({"error": "Operacao recusada; confira configuracao pessoal, pedido, permissoes e metadados. Nao houve repeticao automatica."}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
