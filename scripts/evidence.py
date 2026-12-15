# SPDX-License-Identifier: Apache-2.0
'Validate local traceability; documentary consistency does not prove visual truth.'
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inspect_files import confined

FAILURE_TYPES = frozenset({
    "geometry_mismatch", "component_missing", "component_extra", "texture_mismatch",
    "color_mismatch", "text_mismatch", "logo_mismatch", "orientation_mismatch",
    "occlusion_unresolved", "source_conflict",
})
VISIBILITY = {'visible', 'partial', 'hidden', 'unknown'}
CONFIDENCE = {'high', 'medium', 'low', 'unknown'}


def stable_bytes(path: Path) -> bytes:
    before = path.stat()
    data = path.read_bytes()
    after = path.stat()
    if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
        raise ValueError('File changed during reading.')
    return data


def read_json(path: Path) -> dict:
    value = json.loads(stable_bytes(path).decode("utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError('Document must be a JSON object.')
    return value


def validate_evidence(sku: Path, support: Path) -> dict:
    'Require links to inventoried photographs and individual criterion coverage.'
    sku = sku.resolve(strict=True)
    support = confined(sku, support)
    documents = {}
    def load(path):
        path = confined(sku, path)
        data = stable_bytes(path)
        documents[path.relative_to(sku).as_posix()] = hashlib.sha256(data).hexdigest()
        value = json.loads(data.decode("utf-8-sig"))
        if not isinstance(value, dict):
            raise ValueError('Invalid document.')
        return value
    inventory = load(support / "inventory.json")
    truth = load(support / 'product_truth.json')
    manifest = load(support / 'manifest.json')
    errors: list[str] = []
    if type(truth.get('evidence_version')) is not int or truth['evidence_version'] != 1:
        errors.append('invalid_evidence_version')
    if inventory.get("sku") != sku.name or manifest.get("sku") != sku.name:
        errors.append('sku_mismatch')
    photos = {}
    for entry in inventory.get("photos", []):
        source = confined(sku, entry["source"])
        name = source.relative_to(sku).as_posix()
        digest = hashlib.sha256(stable_bytes(source)).hexdigest()
        if source.parent != sku or source.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
            errors.append('nonprimary_source')
        if name in photos or digest != entry.get("sha256"):
            errors.append('duplicate_inventory_or_hash_mismatch')
        photos[name] = digest
    if not photos:
        errors.append('empty_inventory')

    attributes = truth.get('traceable_attributes')
    if not isinstance(attributes, list) or not attributes:
        return {'conformant': False, "errors": errors + ['missing_traceable_attributes']}
    ids = set()
    confirmed = set()
    for index, attribute in enumerate(attributes):
        prefix = f"traceable_attributes[{index}]:"
        identifier = attribute.get("id")
        if not isinstance(identifier, str) or not identifier.strip() or identifier in ids:
            errors.append(prefix + 'missing_or_duplicate_id')
        else:
            ids.add(identifier)
        if not isinstance(attribute.get('attribute'), str) or not attribute['attribute'].strip():
            errors.append(prefix + 'missing_attribute')
        status = attribute.get("status")
        conflicts = attribute.get('conflicts')
        if status not in {'confirmed', 'unknown', 'conflicting'} or not isinstance(conflicts, list):
            errors.append(prefix + 'invalid_state')
            continue
        if status != 'confirmed' and attribute.get('value') is not None:
            errors.append(prefix + 'unconfirmed_value')
        if (status == 'conflicting') != bool(conflicts):
            errors.append(prefix + 'inconsistent_conflicts')
        evidence = attribute.get('evidence')
        if not isinstance(evidence, list):
            errors.append(prefix + 'invalid_evidence')
            continue
        supported = False
        for item in evidence:
            source = item.get('file')
            if source not in photos or item.get("sha256") != photos.get(source):
                errors.append(prefix + 'evidence_outside_inventory_or_hash_mismatch')
            if not isinstance(item.get('region'), str) or not item['region'].strip():
                errors.append(prefix + 'missing_region')
            if item.get('visibility') not in VISIBILITY or item.get('confidence') not in CONFIDENCE:
                errors.append(prefix + 'invalid_visibility_or_confidence')
            if item.get("status") not in {'confirmed', 'corroborated', 'inconclusive', 'conflicting'}:
                errors.append(prefix + 'invalid_evidence_status')
            if item.get("status") == 'conflicting' and status != 'conflicting':
                errors.append(prefix + 'conflict_not_propagated')
            if item.get("status") in {'confirmed', 'corroborated'}:
                if item.get('observed_value') is None or item.get('observed_value') != attribute.get('value'):
                    errors.append(prefix + 'observed_value_mismatch')
                if item.get('visibility') not in {'visible', 'partial'} or item.get('confidence') != 'high':
                    errors.append(prefix + 'confirmation_without_visibility_or_confidence')
                supported = True
        if status == 'confirmed':
            if not supported or attribute.get('value') is None or conflicts:
                errors.append(prefix + 'unsupported_confirmation')
            else:
                confirmed.add(identifier)
        for conflict in conflicts:
            if (conflict.get('type') != "source_conflict" or
                    not isinstance(conflict.get('files'), list) or
                    len(set(conflict['files'])) < 2 or
                    any(name not in photos for name in conflict['files']) or
                    not conflict.get('description')):
                errors.append(prefix + 'conflict_without_sources')

    covered = set()
    descriptions = manifest.get("source_descriptions")
    if not isinstance(descriptions, list) or not descriptions:
        errors.append('missing_source_descriptions')
        descriptions = []
    for item in descriptions:
        source = item.get("source")
        if source not in photos or source in covered:
            errors.append('item_without_unique_original')
        covered.add(source)
        descriptor_path = confined(sku, item["source_json"])
        if not descriptor_path.is_relative_to(support / "json"):
            errors.append('description_outside_run')
        descriptor = load(descriptor_path)
        original = descriptor.get('original_file', {})
        if original.get('relative_path') != source or original.get("sha256") != photos.get(source):
            errors.append('description_not_linked_to_original')
        refs = descriptor.get('referenced_global_attributes', [])
        if not isinstance(refs, list) or any(ref not in ids for ref in refs):
            errors.append('invalid_global_reference')
        criteria = descriptor.get('critical_features')
        if not isinstance(criteria, list) or not criteria:
            errors.append('missing_individual_criteria')
            continue
        criterion_ids = set()
        for criterion in criteria:
            identifier = criterion.get("id")
            if not isinstance(identifier, str) or not identifier.strip() or identifier in criterion_ids:
                errors.append('criterion_without_unique_id')
            else:
                criterion_ids.add(identifier)
            ref = criterion.get('global_attribute_id')
            if ref not in confirmed or ref not in refs:
                errors.append('criterion_without_confirmed_global_attribute')
    if covered != set(photos):
        errors.append('incomplete_original_coverage')
    items = manifest.get("items")
    if not isinstance(items, list) or not items:
        errors.append('missing_output_items')
        items = []
    item_ids = set()
    description_links = {(entry.get("source"), entry.get("source_json")) for entry in descriptions}
    for item in items:
        identifier = item.get("id")
        if (not isinstance(identifier, str) or identifier in item_ids or
                item.get("type") not in {"studio", "scene", "ugc", "lifestyle"} or
                not re.fullmatch(re.escape(item.get("type", "")) + r"_[0-9]{3,}", identifier)):
            errors.append('invalid_or_duplicate_output_item')
        else:
            item_ids.add(identifier)
        if (item.get("source"), item.get("source_json")) not in description_links:
            errors.append('output_without_source_description')
    studio_sources = [item.get("source") for item in items if item.get("type") == "studio"]
    if studio_sources and (len(studio_sources) != len(photos) or set(studio_sources) != set(photos)):
        errors.append('studio_requires_one_output_per_original')
    if any(hashlib.sha256(stable_bytes(confined(sku, path))).hexdigest() != digest
           for path, digest in documents.items()):
        errors.append('documents_changed_during_validation')
    return {'conformant': not errors, "errors": errors, 'attributes': len(attributes),
            'originals': len(photos), "document_hashes": documents,
            'limitation': 'Consistency and integrity only; does not certify visual interpretation.'}


def audit_complete(audit: dict, required_ids: set[str]) -> bool:
    'A completed visual audit can reject an image; every check still needs evidence.'
    if not isinstance(audit, dict):
        return False
    passes = audit.get('double_verification', {})
    if (not required_ids or not isinstance(passes, dict) or
            audit.get("visually_inspected") is not True or
            passes.get('pass_1_view_and_structure') is not True or
            passes.get('pass_2_details_and_sku_invariants') is not True):
        return False
    checks = audit.get("checks", [])
    if not isinstance(checks, list):
        return False
    seen = set()
    for check in checks:
        if not isinstance(check, dict):
            return False
        identifier = check.get('criterion')
        evidence = check.get('source_evidence')
        if (not isinstance(identifier, str) or not identifier.strip() or identifier in seen or
                not isinstance(check.get('result'), str) or
                check['result'] not in {'conformant', 'divergent', 'unverified'} or
                not isinstance(evidence, list) or not evidence or
                any(not isinstance(entry, (dict, str)) or not entry or
                    (isinstance(entry, str) and not entry.strip()) for entry in evidence)):
            return False
        seen.add(identifier)
    return required_ids <= seen


def audit_ready(audit: dict, required_ids: set[str]) -> bool:
    'Necessary documentary condition without automatic visual approval.'
    if (not audit_complete(audit, required_ids) or audit.get("defects") != [] or
            audit.get("defect_details", []) != []):
        return False
    return all(check['result'] != 'divergent' and
               (check['criterion'] not in required_ids or check['result'] == 'conformant')
               for check in audit['checks'])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, type=Path)
    parser.add_argument("--sku", required=True)
    parser.add_argument("--run", required=True)
    args = parser.parse_args()
    try:
        sku = confined(args.root, args.sku)
        support = confined(sku, sku / "sys" / args.run)
        if support.parent != sku / "sys":
            raise ValueError('Invalid RUN.')
        result = validate_evidence(sku, support)
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0 if result['conformant'] else 1
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        print(json.dumps({'conformant': False, "errors": ['invalid_documents_or_paths']}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
