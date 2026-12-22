# SPDX-License-Identifier: Apache-2.0
"""Reserve/record native chat generation using the 2.0.3 history and evidence gates.

This helper never invokes a model, makes a network request, or grants visual approval.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import configuration as config
from chat_inputs import exclusive, json_bytes, photo_info, run_mutation, verify
from evidence import read_json, stable_bytes, validate_evidence
from generate_image import resolve_job, verify_history, verify_ownership
from inspect_files import confined, png_dimensions


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def mutation_lock(job: dict):
    verify_ownership(job)
    return run_mutation(job['sku'], job['run'], job['owner'])


def binding(job: dict, tool: str, model: str | None) -> dict:
    if not isinstance(tool, str) or not tool.strip() or len(tool) > 200:
        raise ValueError('Identify the actual native tool.')
    if model is not None and (not model.strip() or len(model) > 200):
        raise ValueError('Invalid native model metadata.')
    support, sku = job['support'], job['sku']
    verify(sku, job['run'], job['owner'])
    attachments = read_json(confined(sku, support / 'chat_attachments.json'))
    documents = [support / 'chat_attachments.json', support / 'user_input.txt']
    documents += [sku / entry['file'] for entry in attachments['attachments']]
    return {'schema': 1, 'generation_backend': 'native', 'tool': tool, 'model': model,
            'input_hashes': {p.relative_to(sku).as_posix(): hashlib.sha256(stable_bytes(confined(sku, p))).hexdigest()
                             for p in documents}}


def verify_binding(job: dict, expected: dict) -> None:
    path = job['support'] / 'native_generator.json'
    if path.exists() and read_json(confined(job['sku'], path)) != expected:
        raise ValueError('Native generator or chat inputs differ from the frozen run.')
    if not path.exists():
        if any((job['support'] / 'attempts').iterdir()):
            raise ValueError('Existing attempts lack their original native binding; do not recreate it.')
        config.atomic_json(path, expected)


def reserve(root: Path, request: Path, tool: str, model: str | None = None) -> dict:
    job = resolve_job(root, request, native=True)
    with mutation_lock(job):
        expected = binding(job, tool, model)
        # Reuse the complete 2.0.3 gate: evidence, prior audits, pending outcomes,
        # contiguous versions, approved-item refusal, direction and source freeze.
        verify_history(job, None)
        verify_binding(job, expected)
        if job['metadata'].exists() or job['output'].exists():
            raise ValueError('Attempt already exists.')
        references = []
        for path in job['refs']:
            name = path.relative_to(job['sku']).as_posix()
            digest = hashlib.sha256(stable_bytes(path)).hexdigest()
            if name in job['input_hashes'] and digest != job['input_hashes'][name]:
                raise ValueError('Reference changed.')
            references.append({'source': name, 'sha256': digest})
        for name, digest in job['evidence_hashes'].items():
            if hashlib.sha256(stable_bytes(confined(job['sku'], name))).hexdigest() != digest:
                raise ValueError('Evidence changed before reservation.')
        verify_ownership(job)
        metadata = {'generation_backend': 'native', 'provider': None,
            'native_tool': tool, 'model': model, 'native_binding': expected,
            'item_id': job['item_id'], 'version': job['version'], 'status': 'reserved',
            'outcome_unknown': True, 'reserved_at': now(), 'interaction_id': None,
            'prompt_file': job['prompt_file'].relative_to(job['sku']).as_posix(),
            'prompt_sha256': job['prompt_sha256'], 'request_sha256': job['request_sha256'],
            'execution_sha256': job['execution_sha256'], 'truth_sha256': job['truth_sha256'],
            'evidence_document_hashes': job['evidence_hashes'], 'references': references,
            'resolution': job['resolution'], 'aspect_ratio': job['aspect_ratio'],
            'minimum_width': job['minimum_width'], 'minimum_height': job['minimum_height'],
            'parameters_sent': None, 'native_resolution_verified': False,
            'local_upscale_applied': False, 'visual_approval_granted': False}
        exclusive(job['metadata'], json_bytes(metadata))
        return {'reserved': True, 'item_id': job['item_id'], 'version': job['version'],
                'attempt': job['metadata'].relative_to(job['sku']).as_posix(),
                'next': 'Invoke the recorded native tool exactly once with the saved prompt and actual references.'}


def preserve(path: Path, data: bytes) -> None:
    if path.exists():
        if stable_bytes(confined(path.parent, path)) != data:
            raise ValueError('Different bytes already occupy this attempt; preserve and reconcile.')
    else:
        exclusive(path, data)


def record(root: Path, request: Path, returned_root: Path, returned_file: Path,
           tool_record_path: Path) -> dict:
    job = resolve_job(root, request, native=True)
    lock = read_json(confined(job['sku'], job['sku'] / 'sys/eva-foton.skill.lock'))
    if lock.get('owner') != job['owner']:
        transfer = read_json(confined(job['sku'], job['support'] / 'ownership_transfer.json'))
        if (transfer.get('previous_owner') != job['owner'] or transfer.get('owner') != lock.get('owner') or
                transfer.get('run') != job['run'] or lock.get('run') != job['run'] or
                transfer.get('previous_executor_inactive') is not True or
                transfer.get('no_active_generation') is not True or
                not isinstance(transfer.get('evidence'), str) or not transfer['evidence'].strip()):
            raise ValueError('Unreconciled ownership transfer; original request remains immutable.')
        job['owner'] = transfer['owner']
    with mutation_lock(job):
        metadata = read_json(confined(job['sku'], job['metadata']))
        if (metadata.get('status') not in {'reserved', 'generated_requires_visual_audit', 'rejected_resolution'} or
                metadata.get('request_sha256') != job['request_sha256'] or
                metadata.get('prompt_sha256') != job['prompt_sha256'] or
                metadata.get('execution_sha256') != job['execution_sha256']):
            raise ValueError('The returned image does not match this reserved request.')
        expected = binding(job, metadata['native_tool'], metadata['model'])
        if expected != metadata['native_binding']:
            raise ValueError('Input binding changed while generation was active.')
        if read_json(confined(job['sku'], job['support'] / 'native_generator.json')) != expected:
            raise ValueError('Frozen native generator changed.')
        mutable = {(job['support'] / filename).relative_to(job['sku']).as_posix()
                   for filename in ('progress.json', 'manifest.json')}
        for name, digest in metadata['evidence_document_hashes'].items():
            if name in mutable:
                continue
            if hashlib.sha256(stable_bytes(confined(job['sku'], name))).hexdigest() != digest:
                raise ValueError('Frozen evidence changed during generation.')
        progress = read_json(confined(job['sku'], job['support'] / 'progress.json'))
        if progress.get('descriptions_conform') is not True or progress.get('evidence_version') != 1:
            raise ValueError('Description approval changed while generation was active.')
        evidence_result = validate_evidence(job['sku'], job['support'])
        if not evidence_result['conformant']:
            raise ValueError('Evidence is no longer conformant.')
        manifest = read_json(confined(job['sku'], job['support'] / 'manifest.json'))
        frozen = read_json(confined(job['sku'], job['support'] / 'image_settings.json'))
        plan = [{key: item.get(key) for key in ('id', 'type', 'source', 'source_json', 'scene_case_id')}
                for item in manifest['items']]
        if plan != frozen['planned_items']:
            raise ValueError('The planned output links changed during generation.')
        for entry in metadata['references']:
            if hashlib.sha256(stable_bytes(confined(job['sku'], entry['source']))).hexdigest() != entry['sha256']:
                raise ValueError('An attached reference changed.')
        tool_record = read_json(confined(job['sku'], tool_record_path))
        if not confined(job['sku'], tool_record_path).is_relative_to(job['support'] / 'requests'):
            raise ValueError('Tool metadata must belong to the run requests directory.')
        if set(tool_record) != {'tool', 'operation_id', 'parameters_sent'} or tool_record['tool'] != metadata['native_tool']:
            raise ValueError('Invalid factual tool return record.')
        if (tool_record['operation_id'] is not None and not isinstance(tool_record['operation_id'], str)) or not isinstance(tool_record['parameters_sent'], dict):
            raise ValueError('Record only available tool metadata; unknown ID is null.')
        # The agent supplies only non-secret structured parameters, never raw provider output.
        config.no_links(returned_root)
        source = confined(returned_root.resolve(strict=True), returned_file)
        data = stable_bytes(source)
        extension, _, _ = photo_info(data)
        raw = job['support'] / 'returns' / (job['tag'] + extension)
        if any(p.stem == job['tag'] and p != raw for p in raw.parent.iterdir()):
            raise ValueError('Another return format already exists for this attempt.')
        preserve(raw, data)
        from PIL import Image, ImageOps
        # Never redraw/upscale. Keep exact native bytes in returns; PNG is the
        # existing core's audit/history carrier, with lossless decoded pixels.
        canonical = data
        converted = extension != '.png'
        if converted:
            with Image.open(io.BytesIO(data)) as image:
                image = ImageOps.exif_transpose(image)
                if image.mode not in {'RGB', 'RGBA', 'L'}:
                    raise ValueError('Unsupported native output mode; raw bytes were retained.')
                buffer = io.BytesIO()
                options = {'icc_profile': image.info['icc_profile']} if image.info.get('icc_profile') else {}
                image.save(buffer, format='PNG', **options)
                canonical = buffer.getvalue()
        if (hashlib.sha256(data).hexdigest() in expected['input_hashes'].values() or
                hashlib.sha256(canonical).hexdigest() in expected['input_hashes'].values()):
            raise ValueError('A source copy cannot substitute for a newly generated photograph.')
        preserve(job['output'], canonical)
        width, height = png_dimensions(job['output'])
        ratio = width * job['minimum_height'] == height * job['minimum_width']
        meets = ratio and width >= job['minimum_width'] and height >= job['minimum_height']
        updates = {'image': job['output'].relative_to(job['sku']).as_posix(),
            'sha256': hashlib.sha256(canonical).hexdigest(), 'width': width, 'height': height,
            'native_return': raw.relative_to(job['sku']).as_posix(),
            'native_return_sha256': hashlib.sha256(data).hexdigest(),
            'canonical_png_from_decoded_pixels': converted,
            'parameters_sent': tool_record['parameters_sent'], 'interaction_id': tool_record['operation_id'],
            'meets_requested_resolution': meets, 'matches_requested_aspect_ratio': ratio,
            'status': 'generated_requires_visual_audit' if meets else 'rejected_resolution',
            'outcome_unknown': False}
        if metadata['status'] != 'reserved':
            if any(metadata.get(key) != value for key, value in updates.items()):
                raise ValueError('Recorded return is immutable; reconcile rather than overwrite.')
            return metadata
        verify_ownership(job)
        metadata.update(updates, completed_at=now())
        config.atomic_json(job['metadata'], metadata)
        return metadata


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('reserve', 'record'):
        command = sub.add_parser(name)
        command.add_argument('--root', type=Path, required=True)
        command.add_argument('--request', type=Path, required=True)
        if name == 'reserve':
            command.add_argument('--tool', required=True)
            command.add_argument('--model')
        else:
            command.add_argument('--returned-root', type=Path, required=True)
            command.add_argument('--returned-file', type=Path, required=True)
            command.add_argument('--tool-record', type=Path, required=True)
    args = parser.parse_args()
    try:
        root = args.root.resolve(strict=True)
        if args.command == 'reserve':
            result = reserve(root, args.request, args.tool, args.model)
        else:
            result = record(root, args.request, args.returned_root, args.returned_file, args.tool_record)
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0
    except (ImportError, OSError, ValueError, KeyError, TypeError, AttributeError):
        print(json.dumps({'error': 'Native operation refused. Preserve reservation, returns, ownership and history; reconcile before another generation. No model was called by this helper.'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
