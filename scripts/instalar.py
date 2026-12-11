# SPDX-License-Identifier: Apache-2.0
"""Instalador local interativo; nao chama APIs nem recebe chave por argumento."""
from __future__ import annotations

import argparse
import getpass
import hashlib
import os
from pathlib import Path
import shutil
import sys
import uuid
import warnings

sys.path.insert(0, str(Path(__file__).resolve().parent))
import configuracao as config


FILES = (
    "SKILL.md", "README.md", "LICENSE", "NOTICE", "COMO_USAR.md", "INSTALAR.cmd", "agents/openai.yaml",
    "references/fidelidade-json.md", "references/direcao-arte.md",
    "references/contrato-saidas.md", "references/api-gemini.md",
    "scripts/configuracao.py", "scripts/instalar.py",
    "scripts/gerar_imagem.py", "scripts/inspecionar_arquivos.py",
)


def ask_key() -> str:
    if not sys.stdin.isatty():
        raise ValueError("Abra o instalador em um terminal interativo para informar a chave com entrada oculta.")
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        return config.valid_key(getpass.getpass("Chave da API Gemini / Nano Banana (entrada oculta): ").strip())


def install(source: Path, destination: Path, directory: Path, *, configure_only: bool = False,
            resolution: str = "4K", ratio: str = "3:2", key_reader=ask_key) -> None:
    config.dimensions(resolution, ratio)
    config.no_links(destination)
    if configure_only:
        if not (destination / "SKILL.md").is_file():
            raise ValueError("Skill nao encontrada no destino para reconfiguracao.")
    elif destination.exists():
        raise ValueError("Destino ja existe; use --configurar para atualizar somente a credencial.")
    content = {}
    for name in FILES:
        path = source / name
        config.no_links(path)
        content[name] = path.read_bytes()
    # Toda a verificacao de destino/fontes ocorre antes da entrada da chave.
    key = config.valid_key(key_reader())
    destination.parent.mkdir(parents=True, exist_ok=True)
    lock = destination.parent / ("." + destination.name + ".install.lock")
    with lock.open("x", encoding="ascii") as stream:
        stream.write(str(os.getpid()))
    staging = None
    try:
        if not configure_only:
            if destination.exists():
                raise ValueError("Outra instalacao criou o destino; nenhum arquivo foi substituido.")
            staging = destination.parent / ("." + destination.name + "-" + uuid.uuid4().hex)
            staging.mkdir(exist_ok=False)
            for name, data in content.items():
                target = staging / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                if hashlib.sha256(target.read_bytes()).digest() != hashlib.sha256(data).digest():
                    raise ValueError("Falha ao conferir a copia da skill.")
        config.save(directory, key, resolution, ratio)
        if staging is not None:
            staging.rename(destination)
    finally:
        key = None
        lock.unlink(missing_ok=True)
    # Estagios de uma instalacao interrompida nao sao removidos recursivamente.


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    codex_root = Path(os.environ.get("CODEX_HOME") or (Path.home() / ".codex"))
    parser.add_argument("--destino", type=Path, default=codex_root / "skills" / config.NAME)
    parser.add_argument("--config-dir", type=Path, default=config.config_directory())
    parser.add_argument("--resolucao", choices=config.RESOLUTIONS, default="4K")
    parser.add_argument("--proporcao", choices=tuple(config.SIZES), default="3:2")
    parser.add_argument("--configurar", action="store_true", help="Solicitar chave novamente sem substituir a skill")
    args = parser.parse_args()
    try:
        source = Path(__file__).resolve().parents[1]
        destination = args.destino.absolute()
        configure_only = args.configurar or source == destination.resolve()
        print("Instalacao do EVA Foton (evidencia algoritmica para imagens). Nenhuma imagem sera gerada nesta etapa.")
        if os.name == "nt":
            print("A chave sera protegida pelo usuario do Windows (DPAPI), fora da pasta da skill.")
        else:
            print("A chave sera armazenada em arquivo pessoal com permissao 0600; nao ha criptografia nesse modo.")
        install(source, destination, args.config_dir.absolute(), configure_only=configure_only,
                resolution=args.resolucao, ratio=args.proporcao)
        print("Skill instalada/configurada: " + str(destination))
        print("Padrao: " + args.resolucao + ", proporcao " + args.proporcao + ". Credencial nao testada por chamada paga.")
        print("No Codex, utilize $eva-foton na proxima mensagem.")
        return 0
    except (OSError, ValueError, getpass.GetPassWarning, EOFError):
        print("Instalacao nao concluida. Confira o destino, a configuracao e use um terminal interativo; nenhum segredo foi exibido.")
        return 1
    except KeyboardInterrupt:
        print("\nInstalacao cancelada.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
