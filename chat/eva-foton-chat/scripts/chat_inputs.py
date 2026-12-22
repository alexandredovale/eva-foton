# SPDX-License-Identifier: Apache-2.0
"""Stage explicitly supplied chat attachments; no network or image generation."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import io
import json
import os
from pathlib import Path
import re
import secrets
import sys
from datetime import datetime, timezone
import zipfile
import stat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import configuration as config
from evidence import read_json, stable_bytes
from inspect_files import confined, inventory

VERSION = "2.0.3"
EDITION = "chat"
DISTRIBUTION_REVISION = 2
LEGACY_EDITION = "2.0.3-online.1"


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def exclusive(path: Path, data: bytes) -> None:
    config.no_links(path)
    with path.open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def json_bytes(value: dict) -> bytes:
    return (json.dumps(value, ensure_ascii=True, indent=2) + '\n').encode('utf-8')


def photo_info(data: bytes) -> tuple[str, int, int]:
    from PIL import Image
    with Image.open(io.BytesIO(data)) as image:
        kind = image.format
        width, height = image.size
        if kind not in {'PNG', 'JPEG', 'WEBP'} or getattr(image, 'n_frames', 1) != 1:
            raise ValueError('Unsupported or animated image.')
        image.load()
    return {'PNG': '.png', 'JPEG': '.jpg', 'WEBP': '.webp'}[kind], width, height


def owner_check(sku: Path, run: str, owner: str) -> Path:
    if not re.fullmatch(r'[A-Za-z0-9_-]+', run) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', owner):
        raise ValueError('Invalid run/owner.')
    lock = read_json(confined(sku, 'sys/eva-foton.skill.lock'))
    if lock.get('run') != run or lock.get('owner') != owner:
        raise ValueError('Ownership mismatch.')
    return confined(sku, sku / 'sys' / run)


@contextmanager
def run_mutation(sku: Path, run: str, owner: str):
    owner_check(sku, run, owner)
    lock = sku / 'sys/native-record.lock'
    config.no_links(lock)
    data = json_bytes({'owner': owner, 'run': run, 'pid': os.getpid()})
    with lock.open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
        identity = os.fstat(stream.fileno())
    try:
        yield
    finally:
        if lock.exists():
            current = lock.stat()
            if (current.st_dev, current.st_ino) == (identity.st_dev, identity.st_ino) and stable_bytes(lock) == data:
                lock.unlink()


def stage(workspace: Path, request: dict, attachment_roots: list[Path]) -> dict:
    if sys.version_info < (3, 11):
        raise ValueError('Python 3.11 or newer is required.')
    workspace = workspace.resolve(strict=True)
    config.no_links(workspace)
    if not workspace.is_dir() or not attachment_roots:
        raise ValueError('An internal workspace and host attachment roots are required.')
    roots = []
    for root in attachment_roots:
        config.no_links(root)
        resolved = root.resolve(strict=True)
        if not resolved.is_dir():
            raise ValueError('Invalid attachment root.')
        roots.append(resolved)
    if set(request) != {'user_text', 'attachments'} or not isinstance(request['user_text'], str):
        raise ValueError('Invalid intake request.')
    attachments = request['attachments']
    if not isinstance(attachments, list) or not attachments:
        raise ValueError('No attachments.')
    prepared, ids, digests, counts = [], set(), set(), {}
    for entry in attachments:
        if not isinstance(entry, dict) or set(entry) != {'id', 'path', 'name', 'role'}:
            raise ValueError('Invalid attachment fields.')
        if any(not isinstance(entry[k], str) or not entry[k].strip() for k in entry):
            raise ValueError('Invalid attachment metadata.')
        identifier, role = entry['id'], entry['role']
        if identifier in ids or role not in {'photo', 'scene', 'config', 'artwork', 'documentation'}:
            raise ValueError('Duplicate attachment ID or unsupported role.')
        ids.add(identifier)
        path = Path(entry['path'])
        if not path.is_absolute():
            raise ValueError('Use the actual absolute host attachment path.')
        allowed = next((root for root in roots if path.resolve(strict=True).is_relative_to(root)), None)
        if allowed is None:
            raise ValueError('Attachment is outside the supplied host roots.')
        source = confined(allowed, path)
        if not source.is_file():
            raise ValueError('Attachment is not a regular file.')
        data = stable_bytes(source)
        digest = hashlib.sha256(data).hexdigest()
        if digest in digests:
            raise ValueError('Repeated attachment bytes; resolve duplicate input selection first.')
        digests.add(digest)
        counts[role] = counts.get(role, 0) + 1
        width = height = None
        if role == 'photo':
            extension, width, height = photo_info(data)
            relative = f'original_{counts[role]:03d}' + extension
        else:
            extension = source.suffix.lower()
            if role in {'scene', 'config'}:
                if extension != '.json' or not isinstance(json.loads(data.decode('utf-8-sig')), dict):
                    raise ValueError('Scene/config attachments must be JSON objects.')
            elif role == 'artwork':
                if extension != '.svg':
                    photo_info(data)
                if extension not in {'.svg', '.png', '.jpg', '.jpeg', '.webp'}:
                    raise ValueError('Unsupported artwork file.')
            elif extension not in {'.pdf', '.txt', '.md', '.json'}:
                raise ValueError('Unsupported supporting document.')
            relative = f'sys/run_001/inputs/{role}_{counts[role]:03d}' + extension
        prepared.append((data, {'attachment_id': identifier, 'original_name': entry['name'],
                               'role': role, 'file': relative, 'sha256': digest, 'bytes': len(data),
                               'width': width, 'height': height}))
    if not counts.get('photo'):
        raise ValueError('At least one original photo is required.')
    # Validate every attachment before creating anything. Never reuse a SKU name.
    sku = workspace / ('chat_' + secrets.token_hex(8))
    sku.mkdir(exist_ok=False)
    sys_dir = sku / 'sys'
    sys_dir.mkdir()
    owner, run = secrets.token_hex(16), 'run_001'
    exclusive(sys_dir / 'eva-foton.skill.lock', json_bytes({'owner': owner, 'run': run, 'time': now()}))
    support = sys_dir / run
    for folder in ('inputs', 'json', 'prompts', 'requests', 'attempts', 'audit', 'returns'):
        (support / folder).mkdir(parents=True, exist_ok=True)
    (sku / 'img' / run).mkdir(parents=True)
    for data, record in prepared:
        exclusive(sku / record['file'], data)
        if hashlib.sha256(stable_bytes(sku / record['file'])).hexdigest() != record['sha256']:
            raise ValueError('Staged attachment integrity failure; preserve the partial workspace.')
    records = [entry for _, entry in prepared]
    config.atomic_json(support / 'chat_attachments.json', {
        'schema': 1, 'edition': EDITION, 'version': VERSION,
        'distribution_revision': DISTRIBUTION_REVISION, 'sku': sku.name, 'run': run,
        'byte_scope': 'Exact bytes exposed by the chat host, not an assertion about pre-upload originals.',
        'attachments': records,
    })
    sources = inventory(workspace, sku.name)
    sources['run'] = run
    config.atomic_json(support / 'inventory.json', sources)
    exclusive(support / 'user_input.txt', request['user_text'].encode('utf-8'))
    config.atomic_json(support / 'progress.json', {'evidence_version': 1, 'descriptions_conform': False,
        'stage': 'attachments_staged', 'sku': sku.name, 'run': run, 'edition': EDITION, 'version': VERSION})
    return {'sku': sku.name, 'run': run, 'owner': owner, 'originals': len(sources['photos']),
            'support': support.relative_to(workspace).as_posix(), 'generation_called': False}


def verify(sku: Path, run: str, owner: str) -> dict:
    support = owner_check(sku, run, owner)
    attachment_file = confined(sku, support / 'chat_attachments.json')
    mapping = read_json(attachment_file)
    if mapping.get('sku') != sku.name or mapping.get('run') != run:
        raise ValueError('Attachment mapping belongs to another run.')
    photos = {}
    for entry in mapping['attachments']:
        path = confined(sku, entry['file'])
        data = stable_bytes(path)
        if len(data) != entry['bytes'] or hashlib.sha256(data).hexdigest() != entry['sha256']:
            raise ValueError('An attachment changed; do not replace or rebaseline it.')
        if entry['role'] == 'photo':
            photos[entry['file']] = entry['sha256']
    actual = inventory(sku.parent, sku.name)
    saved = read_json(confined(sku, support / 'inventory.json'))
    if (actual['photos'] != saved['photos'] or photos != {p['source']: p['sha256'] for p in actual['photos']}):
        raise ValueError('Original inventory changed.')
    return {'intact': True, 'originals': len(photos), 'run': run}


def export(sku: Path, run: str, owner: str, destination: Path) -> dict:
    with run_mutation(sku, run, owner):
        return _export(sku, run, owner, destination)


def _export(sku: Path, run: str, owner: str, destination: Path) -> dict:
    verify(sku, run, owner)
    owner_check(sku, run, owner)
    # Archive outside the SKU, inside the internal workspace; never include itself.
    config.no_links(destination)
    if destination.parent.resolve(strict=True) != sku.parent or destination.suffix.lower() != '.zip':
        raise ValueError('Checkpoint must be a new ZIP at the internal workspace root.')
    paths = []
    for path in sorted(sku.rglob('*')):
        config.no_links(path)
        if path.is_file() and not path.name.endswith(('.lock', '.tmp')):
            paths.append(confined(sku, path))
    hashes = {}
    try:
        with destination.open('xb') as stream:
            with zipfile.ZipFile(stream, 'w', zipfile.ZIP_DEFLATED) as archive:
                for path in paths:
                    data = stable_bytes(path)
                    name = path.relative_to(sku).as_posix()
                    hashes[name] = hashlib.sha256(data).hexdigest()
                    archive.writestr(sku.name + '/' + name, data)
                for name, digest in hashes.items():
                    if hashlib.sha256(stable_bytes(confined(sku, name))).hexdigest() != digest:
                        raise ValueError('Workspace changed while exporting; archive is incomplete.')
                after = {p.relative_to(sku).as_posix() for p in sku.rglob('*')
                         if p.is_file() and not p.name.endswith(('.lock', '.tmp'))}
                if after != set(hashes):
                    raise ValueError('Workspace file membership changed while exporting.')
                owner_check(sku, run, owner)
                archive.writestr('CHECKPOINT.json', json_bytes({'schema': 1, 'edition': EDITION, 'version': VERSION,
                    'distribution_revision': DISTRIBUTION_REVISION,
                    'sku': sku.name, 'run': run, 'created_at': now(), 'files': hashes,
                    'resume': 'Reconcile all pending calls before establishing new ownership. No live locks are restored.'}))
            stream.flush()
            os.fsync(stream.fileno())
    except Exception:
        # A partial archive is retained as evidence, never advertised as valid.
        raise ValueError('Checkpoint incomplete; keep workspace and do not use this archive for resume.') from None
    return {'checkpoint': destination.name, 'sha256': hashlib.sha256(stable_bytes(destination)).hexdigest(),
            'files': len(hashes), 'visual_approval_granted': False}


def restore(workspace: Path, checkpoint: Path, attachment_root: Path,
            maximum_bytes: int = 1024 * 1024 * 1024) -> dict:
    workspace = workspace.resolve(strict=True)
    config.no_links(workspace)
    if not workspace.is_dir() or type(maximum_bytes) is not int or maximum_bytes < 1:
        raise ValueError('Invalid internal workspace or archive size limit.')
    config.no_links(attachment_root)
    checkpoint = confined(attachment_root.resolve(strict=True), checkpoint)
    with zipfile.ZipFile(checkpoint) as archive:
        infos = archive.infolist()
        names = [info.filename for info in infos]
        if not 2 <= len(infos) <= 10000 or len(set(names)) != len(names):
            raise ValueError('Invalid or duplicate checkpoint members.')
        if sum(info.file_size for info in infos) > maximum_bytes:
            raise ValueError('Checkpoint exceeds the allowed expansion size.')
        for info in infos:
            parts = info.filename.split('/')
            if (info.is_dir() or any(p in {'', '.', '..'} for p in parts) or
                    any(c in info.filename for c in ('\\', ':', '\x00')) or
                    info.filename.startswith('/') or info.flag_bits & 1 or
                    stat.S_IFMT(info.external_attr >> 16) not in {0, stat.S_IFREG} or
                    info.compress_type not in {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED} or
                    info.file_size > max(1, info.compress_size) * 1000):
                raise ValueError('Unsupported or unsafe checkpoint member.')
        metadata_info = archive.getinfo('CHECKPOINT.json')
        if metadata_info.file_size > 4 * 1024 * 1024:
            raise ValueError('Checkpoint metadata exceeds the allowed size.')
        metadata = json.loads(archive.read(metadata_info).decode('utf-8'))
        sku_name, run = metadata['sku'], metadata['run']
        hashes = metadata['files']
        compatible_edition = (metadata.get('edition') == EDITION and metadata.get('version') == VERSION
                              or metadata.get('edition') == LEGACY_EDITION)
        if (metadata.get('schema') != 1 or not compatible_edition or
                not isinstance(sku_name, str) or not re.fullmatch(r'chat_[0-9a-f]{16}', sku_name) or
                not isinstance(run, str) or not re.fullmatch(r'[A-Za-z0-9_-]+', run) or
                not isinstance(hashes, dict) or not hashes):
            raise ValueError('Invalid checkpoint metadata.')
        expected = {'CHECKPOINT.json'} | {sku_name + '/' + name for name in hashes}
        if expected != set(names):
            raise ValueError('Unlisted or missing checkpoint files.')
        # All hashes are checked before any extraction, then checked again on write.
        for name, digest in hashes.items():
            if (name.endswith(('.lock', '.tmp')) or
                    not isinstance(digest, str) or not re.fullmatch(r'[a-f0-9]{64}', digest) or
                    hashlib.sha256(archive.read(sku_name + '/' + name)).hexdigest() != digest):
                raise ValueError('Checkpoint integrity failure.')
        target = workspace / sku_name
        target.mkdir(exist_ok=False)
        for name, digest in hashes.items():
            path = target / name
            config.no_links(path)
            if not path.resolve().is_relative_to(target):
                raise ValueError('Checkpoint path escape.')
            data = archive.read(sku_name + '/' + name)
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError('Checkpoint changed during restoration.')
            path.parent.mkdir(parents=True, exist_ok=True)
            exclusive(path, data)
    return {'restored': True, 'sku': sku_name, 'run': run, 'files': len(hashes),
            'ownership_acquired': False, 'generation_called': False,
            'next': 'Reconcile prior ownership and pending operations before exclusively creating a new orchestration lock.'}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('probe')
    intake = commands.add_parser('stage')
    intake.add_argument('--workspace', type=Path, required=True)
    intake.add_argument('--request', type=Path, required=True)
    intake.add_argument('--attachment-root', type=Path, action='append', required=True)
    recovery = commands.add_parser('restore')
    recovery.add_argument('--workspace', type=Path, required=True)
    recovery.add_argument('--checkpoint', type=Path, required=True)
    recovery.add_argument('--attachment-root', type=Path, required=True)
    recovery.add_argument('--maximum-bytes', type=int, default=1024 * 1024 * 1024)
    for name in ('verify', 'export'):
        command = commands.add_parser(name)
        command.add_argument('--sku', type=Path, required=True)
        command.add_argument('--run', required=True)
        command.add_argument('--owner', required=True)
        if name == 'export':
            command.add_argument('--destination', type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == 'probe':
            try:
                from PIL import __version__ as pillow
            except ImportError:
                pillow = None
            result = {'python': sys.version.split()[0], 'python_supported': sys.version_info >= (3, 11),
                      'pillow': pillow, 'image_generation_tested': False, 'vision_tested': False,
                      'network_required': False}
        elif args.command == 'stage':
            result = stage(args.workspace, read_json(args.request), args.attachment_root)
        elif args.command == 'verify':
            result = verify(args.sku.resolve(strict=True), args.run, args.owner)
        elif args.command == 'restore':
            result = restore(args.workspace, args.checkpoint, args.attachment_root, args.maximum_bytes)
        else:
            result = export(args.sku.resolve(strict=True), args.run, args.owner, args.destination.absolute())
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0
    except (ImportError, OSError, ValueError, KeyError, TypeError, AttributeError, zipfile.BadZipFile, RuntimeError):
        print(json.dumps({'error': 'Chat intake refused. Check runtime, explicit attachment roots, bytes, ownership, and preserved history. No generation was called.'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
