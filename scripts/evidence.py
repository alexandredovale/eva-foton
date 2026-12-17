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
    "occlusion_unresolved", "source_conflict", "prior_variant_drift",
})
VISIBILITY = {'visible', 'partial', 'hidden', 'unknown'}
CONFIDENCE = {'high', 'medium', 'low', 'unknown'}
PROMPT_BLOCKS = (
    "OBJECT", "TRANSFORMATION", "COMPOSITION", "LIGHTING", "BACKGROUND", "RESTRICTIONS",
)
_DESTRUCTIVE_MARK_RE = re.compile(
    r"\b(?:remove|erase|delete|hide|censor|blur|obfuscate|replace|omit)\s+"
    r"(?:the\s+|original\s+|evidenced\s+|product\s+|brand\s+)?"
    r"(?:logo|logos|emblem|emblems|wordmark|wordmarks|badge|badges)\b",
    re.IGNORECASE,
)
_PRESERVE_MARK_RE = re.compile(
    r"\b(?:preserve|unaltered|unchanged|intact|exact)\b[\s\S]{0,160}"
    r"\b(?:logo|logos|emblem|emblems|mark|marks|artwork|inscription|inscriptions|symbol|symbols)\b",
    re.IGNORECASE,
)
_ANTI_PRIOR_RE = re.compile(
    r"\b(?:pretrained|prior|priors|surface-scoped|surface_scoped|decouple|decoupled)\b",
    re.IGNORECASE,
)


def validate_prompt_prior_guard(prompt: str, truth: dict) -> list[str]:
    'Enforce six-block structure, exact mark preservation, and anti-prior decoupling.'
    errors: list[str] = []
    if not isinstance(prompt, str) or not prompt.strip():
        return ['empty_prompt']
    lines = [line.strip() for line in prompt.splitlines()]
    cursor = 0
    for block in PROMPT_BLOCKS:
        try:
            found = lines.index(block, cursor)
        except ValueError:
            errors.append('missing_or_out_of_order_prompt_block:' + block)
            break
        cursor = found + 1
    if _DESTRUCTIVE_MARK_RE.search(prompt):
        errors.append('prompt_alters_or_removes_original_mark')
    attributes = truth.get('traceable_attributes') if isinstance(truth, dict) else None
    scoped_marks = [
        attr for attr in (attributes if isinstance(attributes, list) else [])
        if isinstance(attr, dict) and attr.get('status') == 'confirmed' and attr.get('surface_scoped_mark') is True
    ]
    if scoped_marks:
        for attr in scoped_marks:
            surface = attr.get('target_surface')
            if isinstance(surface, str) and surface.strip() and surface.strip() not in prompt:
                errors.append('prompt_missing_mark_target_surface:' + str(attr.get('id', '')))
        if not _PRESERVE_MARK_RE.search(prompt):
            errors.append('prompt_missing_exact_mark_preservation')
        if not _ANTI_PRIOR_RE.search(prompt):
            errors.append('prompt_missing_anti_prior_decoupling')
    return errors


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
    scoped_marks = set()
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
        if 'surface_scoped_mark' in attribute:
            if type(attribute.get('surface_scoped_mark')) is not bool:
                errors.append(prefix + 'invalid_surface_scoped_mark')
            elif attribute['surface_scoped_mark'] is True:
                target_surface = attribute.get('target_surface')
                if not isinstance(target_surface, str) or not target_surface.strip():
                    errors.append(prefix + 'surface_scoped_mark_without_target_surface')
                if ('preserve_exact_mark_design' in attribute and
                        attribute.get('preserve_exact_mark_design') is not True):
                    errors.append(prefix + 'surface_scoped_mark_must_preserve_design')
                if identifier in confirmed:
                    scoped_marks.add(identifier)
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
            if 'mark_isolated_audit' in criterion and type(criterion.get('mark_isolated_audit')) is not bool:
                errors.append('invalid_mark_isolated_audit_flag')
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
            'surface_scoped_marks': len(scoped_marks),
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
    defect_details = audit.get("defect_details", [])
    if not isinstance(defect_details, list):
        return False
    for detail in defect_details:
        if not isinstance(detail, dict):
            return False
        detail_evidence = detail.get("source_evidence")
        if (detail.get("type") not in FAILURE_TYPES or
                not isinstance(detail.get("criterion"), str) or not detail["criterion"].strip() or
                not isinstance(detail.get("description"), str) or not detail["description"].strip() or
                not isinstance(detail_evidence, list) or not detail_evidence or
                any(not isinstance(entry, (dict, str)) or not entry or
                    (isinstance(entry, str) and not entry.strip()) for entry in detail_evidence)):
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
    parser.add_argument("--prompt", help="Optional prompt path to verify six-block and anti-prior mark rules")
    args = parser.parse_args()
    try:
        sku = confined(args.root, args.sku)
        support = confined(sku, sku / "sys" / args.run)
        if support.parent != sku / "sys":
            raise ValueError('Invalid RUN.')
        result = validate_evidence(sku, support)
        if args.prompt is not None:
            prompt_candidate = Path(args.prompt)
            prompt_path = (confined(args.root, prompt_candidate)
                           if (args.root / prompt_candidate).exists()
                           else confined(sku, prompt_candidate))
            if not prompt_path.is_relative_to(support / "prompts"):
                raise ValueError('Prompt outside the run prompts directory.')
            prompt_text = stable_bytes(prompt_path).decode("utf-8")
            truth = read_json(confined(sku, support / "product_truth.json"))
            prompt_errors = validate_prompt_prior_guard(prompt_text, truth)
            result["errors"] = result["errors"] + prompt_errors
            result["conformant"] = not result["errors"]
            result["prompt_validated"] = True
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0 if result['conformant'] else 1
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        print(json.dumps({'conformant': False, "errors": ['invalid_documents_or_paths']}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
