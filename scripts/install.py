# SPDX-License-Identifier: Apache-2.0
'Interactive local installer; makes no API calls and accepts no key argument.'
from __future__ import annotations

import argparse
import getpass
import hashlib
import os
from pathlib import Path
import sys
import uuid
import warnings

sys.path.insert(0, str(Path(__file__).resolve().parent))
import configuration as config


FILES = (
    "SKILL.md", "README.md", "README.pt-BR.md", "LICENSE", "NOTICE", "HOW_TO_USE.md",
    "HOW_TO_USE.pt-BR.md", "INSTALL.cmd", "agents/openai.yaml",
    "CITATION.cff", "CHANGELOG.md",
    "references/fidelity-json.md", "references/art-direction.md",
    "references/output-contract.md", "references/gemini-api.md",
    "scripts/configuration.py", "scripts/install.py",
    "scripts/generate_image.py", "scripts/inspect_files.py",
    "scripts/evidence.py", "scripts/audit_regions.py", "scripts/benchmark.py",
    "scripts/request_contract.py", "references/execution-contract.md",
    "scripts/generation_artifacts.py",
    "references/verifiable-audit.md", "references/cross-view-consistency.md",
    "references/scene-modes.md", "examples/advanced-studio.json",
    "examples/advanced-ugc.json", "examples/autonomous-ugc.json", "examples/advanced-lifestyle.json",
    "references/gemini-models.json", "references/gemini-model-selection.md",
    "references/openai-api.md", "references/openai-models.json",
)

# Explicitly include the authorized documentation snapshot; no directory discovery.
FILES += (
    'docs/showcase/case-001/CHECKSUMS.json',
    'docs/showcase/case-001/DEMO_001/img/run_002/scene_001_v00.jpg',
    'docs/showcase/case-001/DEMO_001/img/run_002/scene_002_v00.jpg',
    'docs/showcase/case-001/DEMO_001/original_001.jpeg',
    'docs/showcase/case-001/DEMO_001/original_002.jpeg',
    'docs/showcase/case-001/DEMO_001/original_003.jpeg',
    'docs/showcase/case-001/DEMO_001/original_004.jpeg',
    'docs/showcase/case-001/DEMO_001/original_005.jpeg',
    'docs/showcase/case-001/DEMO_001/scene.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/REPORT.md',
    'docs/showcase/case-001/DEMO_001/sys/run_002/attempts/scene_001_v00.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/attempts/scene_002_v00.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/audit/scene_001_v00.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/audit/scene_002_v00.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/description_audit.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/execution_request.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/image_settings.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/inventory.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/json/original_001.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/json/original_002.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/json/original_003.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/json/original_004.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/json/original_005.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/manifest.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/product_truth.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/progress.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/prompts/scene_001_v00.txt',
    'docs/showcase/case-001/DEMO_001/sys/run_002/prompts/scene_002_v00.txt',
    'docs/showcase/case-001/DEMO_001/sys/run_002/references.md',
    'docs/showcase/case-001/DEMO_001/sys/run_002/requests/scene_001_v00.json',
    'docs/showcase/case-001/DEMO_001/sys/run_002/requests/scene_002_v00.json',
    'docs/showcase/case-001/README.md',
    'docs/showcase/case-001/README.pt-BR.md',
    'docs/showcase/case-001/artifact-provenance.json',
    'docs/showcase/case-001/verification.json',
)


LABELS = {"gemini": "Gemini / Nano Banana API key", "openai": "OpenAI API key"}


def ask_key(provider: str = "gemini") -> str:
    if not sys.stdin.isatty():
        raise ValueError('Open the installer in an interactive terminal to enter the key privately.')
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        return config.valid_key(getpass.getpass(LABELS[provider] + ' (hidden input): ').strip(), provider)


def install(source: Path, destination: Path, directory: Path, *, configure_only: bool = False,
            resolution: str = config.DEFAULT_RESOLUTION, ratio: str = "3:2", key_reader=ask_key,
            provider: str = "gemini") -> None:
    config.dimensions(resolution, ratio, provider)
    config.no_links(destination)
    if configure_only:
        if not (destination / "SKILL.md").is_file():
            raise ValueError('Skill not found at the configuration destination.')
    elif destination.exists():
        raise ValueError('Destination already exists; use --configure to update only the credential.')
    content = {}
    for name in FILES:
        path = source / name
        config.no_links(path)
        content[name] = path.read_bytes()
    # Validate destination and sources before reading the key.
    key = config.valid_key(key_reader(provider), provider)
    destination.parent.mkdir(parents=True, exist_ok=True)
    lock = destination.parent / ("." + destination.name + ".install.lock")
    with lock.open("x", encoding="ascii") as stream:
        stream.write(str(os.getpid()))
    staging = None
    try:
        if not configure_only:
            if destination.exists():
                raise ValueError('Another installation created the destination; no files were replaced.')
            staging = destination.parent / ("." + destination.name + "-" + uuid.uuid4().hex)
            staging.mkdir(exist_ok=False)
            for name, data in content.items():
                target = staging / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                if hashlib.sha256(target.read_bytes()).digest() != hashlib.sha256(data).digest():
                    raise ValueError('Skill copy integrity check failed.')
        config.save(directory, key, resolution, ratio, provider)
        if staging is not None:
            staging.rename(destination)
    finally:
        key = None
        lock.unlink(missing_ok=True)
    # Interrupted installation staging directories are not recursively removed.


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    codex_root = Path(os.environ.get("CODEX_HOME") or (Path.home() / ".codex"))
    parser.add_argument('--destination', type=Path, default=codex_root / "skills" / config.NAME)
    parser.add_argument("--config-dir", type=Path, default=config.config_directory())
    parser.add_argument('--resolution', choices=config.RESOLUTIONS, default=config.DEFAULT_RESOLUTION)
    parser.add_argument('--aspect-ratio', choices=tuple(config.SIZES), default="3:2")
    parser.add_argument('--configure', action="store_true", help='Request the key again without replacing the skill')
    parser.add_argument('--provider', choices=config.PROVIDERS, default="gemini",
                        help='Image API whose key is entered: gemini (default) or openai')
    args = parser.parse_args()
    try:
        source = Path(__file__).resolve().parents[1]
        destination = args.destination.absolute()
        configure_only = args.configure or source == destination.resolve()
        print(f'EVA Foton {config.VERSION} installation. This step does not generate images.')
        if os.name == "nt":
            print('The key will be protected with Windows user DPAPI outside the skill directory.')
        else:
            print('The key will be stored in a personal file with mode 0600; this mode is not encrypted.')
        install(source, destination, args.config_dir.absolute(), configure_only=configure_only,
                resolution=args.resolution, ratio=args.aspect_ratio, provider=args.provider)
        print('Skill installed/configured: ' + str(destination))
        print('Default: ' + args.resolution + ', aspect ratio ' + args.aspect_ratio + '. Credential not tested with a paid call.')
        print('In your assistant or IDE, use $eva-foton studio --api --res 4K --ratio 3:2 for Gemini API generation,')
        print('or $eva-foton studio --openai --res 4K --ratio 3:2 for OpenAI Image API generation.')
        print('Without --api or --openai, the skill uses the native image generator.')
        print('For the expected EVA Foton quality, prefer 2K or higher with a configured API key.')
        return 0
    except (OSError, ValueError, getpass.GetPassWarning, EOFError):
        print('Installation incomplete. Check the destination and configuration and use an interactive terminal; no secret was displayed.')
        return 1
    except KeyboardInterrupt:
        print('\nInstallation cancelled.')
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
