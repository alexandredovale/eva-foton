"""Offline synthetic transport tests; no image model, credential or API access."""
from __future__ import annotations

import hashlib
from concurrent.futures import ThreadPoolExecutor
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import warnings

ONLINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ONLINE / 'eva-foton-chat' / 'scripts'))
import chat_inputs as chat
import configuration as config
import evidence
import generate_image
import native_attempt as native
import request_contract
from PIL import Image


def image_bytes(size=(32, 32), color='gray', kind='PNG'):
    buffer = io.BytesIO()
    Image.new('RGB', size, color).save(buffer, format=kind)
    return buffer.getvalue()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    config.atomic_json(path, value)


class ChatWorkflow(unittest.TestCase):
    def setUp(self):
        validation = ONLINE / '.validation'
        validation.mkdir(exist_ok=True)
        self.base = Path(tempfile.mkdtemp(prefix='case-', dir=validation)).resolve()
        self.assertTrue(self.base.is_relative_to(validation.resolve()))
        self.attachments = self.base / 'attachments'
        self.workspace = self.base / 'workspace'
        self.attachments.mkdir()
        self.workspace.mkdir()
        self.source = self.attachments / 'original.png'
        self.source.write_bytes(image_bytes())
        self.intake = {'user_text': 'Use the attached photo.', 'attachments': [
            {'id': 'host-001', 'path': str(self.source), 'name': 'camera.png', 'role': 'photo'}]}
        self.no_credentials = patch.object(config, 'load', side_effect=AssertionError('No credentials in native flow'))
        self.no_credentials.start()
        self.addCleanup(self.no_credentials.stop)

    def ready(self, *, extra=None):
        intake = json.loads(json.dumps(self.intake))
        if extra:
            intake['attachments'].append(extra)
        self.session = chat.stage(self.workspace, intake, [self.attachments])
        self.sku = self.workspace / self.session['sku']
        self.support = self.sku / 'sys' / self.session['run']
        name = 'original_001.png'
        digest = hashlib.sha256(self.source.read_bytes()).hexdigest()
        attr = {'id': 'shape', 'attribute': 'visible_contour', 'value': 'rectangular', 'status': 'confirmed',
                'evidence': [{'file': name, 'sha256': digest, 'region': 'outer contour',
                              'observed_value': 'rectangular', 'visibility': 'visible',
                              'confidence': 'high', 'status': 'confirmed'}], 'conflicts': []}
        write_json(self.support / 'product_truth.json', {'evidence_version': 1, 'traceable_attributes': [attr]})
        write_json(self.support / 'json/original_001.json', {'original_file': {'relative_path': name, 'sha256': digest},
            'referenced_global_attributes': ['shape'], 'critical_features': [{'id': 'contour', 'global_attribute_id': 'shape'}]})
        write_json(self.support / 'description_audit.json', {'descriptions_conform': True})
        write_json(self.support / 'progress.json', {'evidence_version': 1, 'descriptions_conform': True})
        self.manifest = {'sku': self.sku.name,
            'source_descriptions': [{'source': name, 'source_json': 'sys/run_001/json/original_001.json'}],
            'items': [{'id': 'studio_001', 'type': 'studio', 'source': name,
                       'source_json': 'sys/run_001/json/original_001.json', 'selected': None, 'attempts': []}]}
        write_json(self.support / 'manifest.json', self.manifest)
        contract = request_contract.default_contract({'resolution': '1K', 'aspect_ratio': '1:1'})
        contract['user_input'] = {'original_text': self.intake['user_text'], 'original_language': 'en',
            'english_text': self.intake['user_text'], 'translation_status': 'not_required', 'protected_literals': []}
        write_json(self.support / 'execution_request.json', request_contract.validate_contract(contract, require_ready=True))
        self.operation = {'sku_dir': self.sku.name, 'run': 'run_001', 'owner': self.session['owner'],
            'item_id': 'studio_001', 'version': 0,
            'execution_request': f'{self.sku.name}/sys/run_001/execution_request.json',
            'prompt_file': f'{self.sku.name}/sys/run_001/prompts/studio_001_v00.txt',
            'references': [f'{self.sku.name}/{name}'], 'resolution': '1K', 'aspect_ratio': '1:1'}
        self.operation_path = self.support / 'requests/studio_001_v00.json'
        self.tool_record = self.support / 'requests/tool_return.json'
        self.write_operation(0)
        write_json(self.tool_record, {'tool': 'test-native', 'operation_id': None,
                                     'parameters_sent': {'size': '1024x1024'}})
        return self.session

    def write_operation(self, version):
        tag = f'studio_001_v{version:02d}'
        prompt = self.support / 'prompts' / (tag + '.txt')
        prompt.write_text('\n'.join(block + '\nPreserve evidenced contour.' for block in evidence.PROMPT_BLOCKS), encoding='utf-8')
        self.operation['version'] = version
        self.operation['prompt_file'] = prompt.relative_to(self.workspace).as_posix()
        self.operation_path = self.support / 'requests' / (tag + '.json')
        write_json(self.operation_path, self.operation)

    def reserve(self, tool='test-native'):
        return native.reserve(self.workspace, self.operation_path, tool)

    def returned(self, *, kind='PNG', size=(1024, 1024)):
        path = self.attachments / ('generated.' + kind.lower())
        path.write_bytes(image_bytes(size=size, color='navy', kind=kind))
        return path

    def record(self, result):
        return native.record(self.workspace, self.operation_path, self.attachments, result, self.tool_record)

    def audit(self, metadata, *, approved):
        image = metadata['image']
        audit = {'image': image, 'sha256': metadata['sha256'], 'visually_inspected': True,
            'double_verification': {'pass_1_view_and_structure': True, 'pass_2_details_and_sku_invariants': True},
            'status': 'approved' if approved else 'rejected',
            'defects': [] if approved else ['Synthetic rejection'], 'defect_details': [],
            'checks': [{'criterion': 'contour', 'source_evidence': ['original_001.png'],
                        'result': 'conformant' if approved else 'divergent'}]}
        version = metadata['version']
        write_json(self.support / 'audit' / f'studio_001_v{version:02d}.json', audit)
        self.manifest['items'][0]['attempts'].append({'version': version, 'image': image,
            'sha256': metadata['sha256'], 'status': audit['status']})
        self.manifest['items'][0]['selected'] = image if approved else None
        write_json(self.support / 'manifest.json', self.manifest)

    def test_attachment_bytes_names_inventory_and_pending_default(self):
        self.ready()
        self.assertEqual(self.source.read_bytes(), (self.sku / 'original_001.png').read_bytes())
        mapping = chat.read_json(self.support / 'chat_attachments.json')
        self.assertEqual(mapping['attachments'][0]['original_name'], 'camera.png')
        self.assertEqual(mapping['edition'], 'chat')
        self.assertEqual(mapping['version'], '2.0.3')
        self.assertTrue(chat.verify(self.sku, 'run_001', self.session['owner'])['intact'])

    def test_stage_does_not_claim_description_approval(self):
        session = chat.stage(self.workspace, self.intake, [self.attachments])
        support = self.workspace / session['sku'] / 'sys/run_001'
        self.assertFalse(chat.read_json(support / 'progress.json')['descriptions_conform'])

    def test_external_path_refused_before_writing(self):
        elsewhere = self.base / 'unrelated.png'
        elsewhere.write_bytes(image_bytes())
        self.intake['attachments'][0]['path'] = str(elsewhere)
        with self.assertRaises(ValueError):
            chat.stage(self.workspace, self.intake, [self.attachments])
        self.assertEqual(list(self.workspace.iterdir()), [])

    def test_duplicate_bytes_and_ids_refused(self):
        self.intake['attachments'].append(dict(self.intake['attachments'][0]))
        with self.assertRaises(ValueError):
            chat.stage(self.workspace, self.intake, [self.attachments])
        self.assertEqual(list(self.workspace.iterdir()), [])

    def test_unsupported_photo_refused(self):
        self.source.write_bytes(b'not an image')
        with self.assertRaises(OSError):
            chat.stage(self.workspace, self.intake, [self.attachments])

    def test_sources_changed_before_reserve_blocked(self):
        self.ready()
        (self.sku / 'original_001.png').write_bytes(image_bytes(color='red'))
        with self.assertRaises(ValueError):
            self.reserve()
        self.assertFalse((self.support / 'attempts/studio_001_v00.json').exists())

    def test_ownership_and_competing_executor_blocked(self):
        self.ready()
        lock = self.sku / 'sys/native-record.lock'
        lock.write_text('another executor', encoding='ascii')
        with self.assertRaises(FileExistsError):
            self.reserve()
        self.assertEqual(lock.read_text(encoding='ascii'), 'another executor')

    def test_description_gate_before_reservation(self):
        self.ready()
        write_json(self.support / 'description_audit.json', {'descriptions_conform': False})
        with self.assertRaises(ValueError):
            self.reserve()
        self.assertFalse((self.support / 'attempts/studio_001_v00.json').exists())

    def test_pending_attempt_cannot_be_resent_or_skipped(self):
        self.ready()
        self.reserve()
        self.assertTrue(chat.read_json(self.support / 'attempts/studio_001_v00.json')['outcome_unknown'])
        with self.assertRaises(ValueError):
            self.reserve()
        self.write_operation(1)
        with self.assertRaises(ValueError):
            self.reserve()

    def test_png_record_is_measured_but_never_approved(self):
        self.ready()
        self.reserve()
        result = self.returned()
        metadata = self.record(result)
        self.assertEqual(metadata['status'], 'generated_requires_visual_audit')
        self.assertEqual((metadata['width'], metadata['height']), (1024, 1024))
        self.assertEqual((self.sku / metadata['image']).read_bytes(), result.read_bytes())
        self.assertFalse(metadata['visual_approval_granted'])
        self.assertIsNone(chat.read_json(self.support / 'manifest.json')['items'][0]['selected'])
        self.assertEqual(self.record(result), metadata)

    def test_jpeg_native_bytes_and_decoded_pixels_preserved(self):
        self.ready()
        self.reserve()
        result = self.returned(kind='JPEG')
        metadata = self.record(result)
        self.assertTrue(metadata['canonical_png_from_decoded_pixels'])
        self.assertEqual((self.sku / metadata['native_return']).read_bytes(), result.read_bytes())
        with Image.open(result) as original, Image.open(self.sku / metadata['image']) as carrier:
            self.assertEqual(original.tobytes(), carrier.tobytes())

    def test_low_resolution_rejected_without_upscale(self):
        self.ready()
        self.reserve()
        metadata = self.record(self.returned(size=(128, 128)))
        self.assertEqual(metadata['status'], 'rejected_resolution')
        self.assertEqual(metadata['width'], 128)
        self.assertFalse(metadata['local_upscale_applied'])

    def test_wrong_ratio_rejected_without_resizing(self):
        self.ready()
        self.reserve()
        metadata = self.record(self.returned(size=(1100, 1024)))
        self.assertEqual(metadata['status'], 'rejected_resolution')
        self.assertFalse(metadata['matches_requested_aspect_ratio'])
        self.assertEqual(metadata['width'], 1100)

    def test_pending_status_updates_do_not_change_frozen_evidence(self):
        self.ready()
        self.reserve()
        write_json(self.support / 'progress.json', {'evidence_version': 1, 'descriptions_conform': True,
                                                   'stage': 'generation_reserved'})
        self.manifest['items'][0]['status'] = 'reserved'
        self.manifest['items'][0]['attempts'] = [{'version': 0, 'status': 'reserved'}]
        write_json(self.support / 'manifest.json', self.manifest)
        self.assertEqual(self.record(self.returned())['status'], 'generated_requires_visual_audit')

    def test_parallel_reservations_consume_exactly_one_attempt(self):
        self.ready()
        def call():
            try:
                return self.reserve()['reserved']
            except (OSError, ValueError):
                return False
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: call(), range(2)))
        self.assertEqual(results.count(True), 1)
        self.assertEqual(len(list((self.support / 'attempts').glob('*.json'))), 1)

    def test_export_refuses_competing_native_mutation(self):
        self.ready()
        archive = self.workspace / 'checkpoint.zip'
        with chat.run_mutation(self.sku, 'run_001', self.session['owner']):
            with self.assertRaises(FileExistsError):
                chat.export(self.sku, 'run_001', self.session['owner'], archive)
        self.assertFalse(archive.exists())

    def test_unchanged_source_cannot_be_a_generated_return(self):
        self.ready()
        self.reserve()
        with self.assertRaises(ValueError):
            self.record(self.source)
        self.assertTrue(chat.read_json(self.support / 'attempts/studio_001_v00.json')['outcome_unknown'])

    def test_mark_prompt_guard_remains_in_native_gate(self):
        self.ready()
        truth = chat.read_json(self.support / 'product_truth.json')
        truth['traceable_attributes'][0].update(surface_scoped_mark=True, target_surface='front_badge',
                                              preserve_exact_mark_design=True)
        write_json(self.support / 'product_truth.json', truth)
        with self.assertRaises(ValueError):
            self.reserve()
        self.assertFalse((self.support / 'attempts/studio_001_v00.json').exists())

    def test_evidence_changed_during_generation_blocks_record(self):
        self.ready()
        self.reserve()
        (self.support / 'product_truth.json').write_text('{}', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.record(self.returned())
        self.assertTrue(chat.read_json(self.support / 'attempts/studio_001_v00.json')['outcome_unknown'])

    def test_changed_native_return_cannot_overwrite(self):
        self.ready()
        self.reserve()
        self.record(self.returned())
        different = self.returned(size=(1025, 1025))
        with self.assertRaises(ValueError):
            self.record(different)

    def test_correction_requires_audit_and_frozen_generator(self):
        self.ready()
        self.reserve()
        metadata = self.record(self.returned())
        self.write_operation(1)
        with self.assertRaises((OSError, ValueError)):
            self.reserve()
        self.audit(metadata, approved=False)
        with self.assertRaises(ValueError):
            self.reserve(tool='other-native')
        self.assertTrue(self.reserve()['reserved'])

    def test_approved_item_cannot_regenerate(self):
        self.ready()
        self.reserve()
        metadata = self.record(self.returned())
        self.audit(metadata, approved=True)
        self.write_operation(1)
        with self.assertRaises(ValueError):
            self.reserve()

    def test_contiguous_versions_stop_at_v03(self):
        self.ready()
        for version in range(4):
            self.write_operation(version)
            self.reserve()
            metadata = self.record(self.returned())
            self.audit(metadata, approved=False)
        self.write_operation(4)
        with self.assertRaises(ValueError):
            self.reserve()
        self.assertEqual(len(list((self.support / 'attempts').glob('*.json'))), 4)

    def test_optional_direction_attachment_frozen(self):
        scene = self.attachments / 'brief.json'
        scene.write_bytes(b'{"description":"Exact custom brief"}\n')
        self.ready(extra={'id': 'brief-1', 'path': str(scene), 'name': 'brief.json', 'role': 'scene'})
        staged = self.support / 'inputs/scene_001.json'
        self.assertEqual(staged.read_bytes(), scene.read_bytes())
        self.reserve()
        staged.write_bytes(b'{"description":"changed"}')
        with self.assertRaises(ValueError):
            self.record(self.returned())

    def test_checkpoint_full_integrity_no_locks_restore_no_ownership(self):
        self.ready()
        self.reserve()
        metadata = self.record(self.returned())
        self.audit(metadata, approved=True)
        archive = self.workspace / 'checkpoint_001.zip'
        result = chat.export(self.sku, 'run_001', self.session['owner'], archive)
        with zipfile.ZipFile(archive) as snapshot:
            self.assertFalse(any(n.endswith('.lock') for n in snapshot.namelist()))
            checkpoint = json.loads(snapshot.read('CHECKPOINT.json'))
            for name, digest in checkpoint['files'].items():
                self.assertEqual(hashlib.sha256(snapshot.read(self.sku.name + '/' + name)).hexdigest(), digest)
        self.assertFalse(result['visual_approval_granted'])
        recovery = self.base / 'recovery'
        recovery.mkdir()
        restored = chat.restore(recovery, archive, self.workspace)
        self.assertFalse(restored['ownership_acquired'])
        self.assertFalse((recovery / self.sku.name / 'sys/eva-foton.skill.lock').exists())
        self.assertEqual((recovery / self.sku.name / metadata['image']).read_bytes(), (self.sku / metadata['image']).read_bytes())
        with self.assertRaises(FileExistsError):
            chat.restore(recovery, archive, self.workspace)

    def test_restore_rejects_traversal_duplicates_and_hash_tampering(self):
        self.ready()
        archive = self.workspace / 'checkpoint.zip'
        chat.export(self.sku, 'run_001', self.session['owner'], archive)
        with zipfile.ZipFile(archive) as original:
            members = {n: original.read(n) for n in original.namelist()}
        for attack in ('traversal', 'hash'):
            malicious = self.workspace / (attack + '.zip')
            with zipfile.ZipFile(malicious, 'w') as snapshot:
                for name, data in members.items():
                    if attack == 'hash' and name.endswith('original_001.png'):
                        data = image_bytes(color='red')
                    snapshot.writestr(name, data)
                if attack == 'traversal':
                    snapshot.writestr('../escape.txt', b'invalid')
            recovery = self.base / attack
            recovery.mkdir()
            with self.assertRaises(ValueError):
                chat.restore(recovery, malicious, self.workspace)
            self.assertEqual(list(recovery.iterdir()), [])
        duplicate = self.workspace / 'duplicate.zip'
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            with zipfile.ZipFile(duplicate, 'w') as snapshot:
                for name, data in members.items():
                    snapshot.writestr(name, data)
                snapshot.writestr('CHECKPOINT.json', members['CHECKPOINT.json'])
        recovery = self.base / 'duplicate'
        recovery.mkdir()
        with self.assertRaises(ValueError):
            chat.restore(recovery, duplicate, self.workspace)
        self.assertEqual(list(recovery.iterdir()), [])

    def test_return_after_reconciled_ownership_transfer_keeps_request_bytes(self):
        self.ready()
        self.reserve()
        request_bytes = self.operation_path.read_bytes()
        previous = self.session['owner']
        current = 'new-synthetic-owner'
        write_json(self.sku / 'sys/eva-foton.skill.lock', {'owner': current, 'run': 'run_001', 'time': 'test'})
        returned = self.returned()
        with self.assertRaises(OSError):
            self.record(returned)
        write_json(self.support / 'ownership_transfer.json', {'previous_owner': previous, 'owner': current,
            'run': 'run_001', 'previous_executor_inactive': True, 'no_active_generation': False,
            'evidence': 'Synthetic test only; no model was called.'})
        with self.assertRaises(ValueError):
            self.record(returned)
        transfer = chat.read_json(self.support / 'ownership_transfer.json')
        transfer['no_active_generation'] = True
        write_json(self.support / 'ownership_transfer.json', transfer)
        self.assertEqual(self.record(returned)['status'], 'generated_requires_visual_audit')
        self.assertEqual(self.operation_path.read_bytes(), request_bytes)

    def test_api_path_remains_api_only_by_default(self):
        self.ready()
        with self.assertRaises(ValueError):
            generate_image.resolve_job(self.workspace, self.operation_path)
        self.assertEqual(generate_image.resolve_job(self.workspace, self.operation_path, native=True)['execution']['generation_backend'], 'native')

    def test_chat_transport_refuses_api_contract_before_credentials(self):
        self.ready()
        contract_path = self.support / 'execution_request.json'
        contract = chat.read_json(contract_path)
        contract.update(generation_backend='gemini_api', generation_model=config.MODEL)
        write_json(contract_path, contract)
        with self.assertRaises(ValueError):
            self.reserve()
        self.assertFalse((self.support / 'attempts/studio_001_v00.json').exists())

    def test_legacy_checkpoint_restores_without_rewriting_source_history(self):
        self.ready()
        # Build the former transport's metadata shape without changing evidence.
        mapping_path = self.support / 'chat_attachments.json'
        mapping = chat.read_json(mapping_path)
        mapping['edition'] = chat.LEGACY_EDITION
        mapping.pop('version')
        mapping.pop('distribution_revision')
        write_json(mapping_path, mapping)
        self.reserve()
        archive = self.workspace / 'checkpoint-current.zip'
        chat.export(self.sku, 'run_001', self.session['owner'], archive)
        legacy = self.workspace / 'checkpoint-legacy.zip'
        with zipfile.ZipFile(archive) as source, zipfile.ZipFile(legacy, 'w', zipfile.ZIP_DEFLATED) as target:
            for name in source.namelist():
                data = source.read(name)
                if name == 'CHECKPOINT.json':
                    metadata = json.loads(data)
                    metadata['edition'] = chat.LEGACY_EDITION
                    metadata.pop('version')
                    metadata.pop('distribution_revision')
                    data = chat.json_bytes(metadata)
                target.writestr(name, data)
        destination = self.base / 'legacy-recovery'
        destination.mkdir()
        restored = chat.restore(destination, legacy, self.workspace)
        restored_sku = destination / self.sku.name
        self.assertFalse(restored['ownership_acquired'])
        self.assertEqual((restored_sku / 'sys/run_001/chat_attachments.json').read_bytes(), mapping_path.read_bytes())
        attempt = 'sys/run_001/attempts/studio_001_v00.json'
        self.assertEqual((restored_sku / attempt).read_bytes(), (self.sku / attempt).read_bytes())
        self.assertTrue(chat.read_json(restored_sku / attempt)['outcome_unknown'])

    def test_unknown_checkpoint_edition_refused_before_extraction(self):
        self.ready()
        archive = self.workspace / 'checkpoint-current.zip'
        chat.export(self.sku, 'run_001', self.session['owner'], archive)
        unknown = self.workspace / 'checkpoint-unknown.zip'
        with zipfile.ZipFile(archive) as source, zipfile.ZipFile(unknown, 'w', zipfile.ZIP_DEFLATED) as target:
            for name in source.namelist():
                data = source.read(name)
                if name == 'CHECKPOINT.json':
                    metadata = json.loads(data)
                    metadata['edition'] = 'unrelated-product'
                    data = chat.json_bytes(metadata)
                target.writestr(name, data)
        destination = self.base / 'unknown-recovery'
        destination.mkdir()
        with self.assertRaises(ValueError):
            chat.restore(destination, unknown, self.workspace)
        self.assertEqual(list(destination.iterdir()), [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
