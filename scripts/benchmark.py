# SPDX-License-Identifier: Apache-2.0
'Controlled synthetic benchmark and repeated external audit scoring.'
from __future__ import annotations

import argparse
import hashlib
import io
import itertools
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_regions import check_regions
from evidence import read_json
from inspect_files import confined

CASES = (
    ('control', False, None),
    ('changed_number', True, "text_mismatch"),
    ('missing_component', True, "component_missing"),
    ('deformed_handle', True, "geometry_mismatch"),
    ('changed_texture', True, "texture_mismatch"),
    ('changed_color', True, "color_mismatch"),
    ('changed_background', False, None),
)


def fixtures() -> tuple[bytes, dict[str, bytes], list[dict]]:
    'Test drawings, never product photographs or substitutes for generation.'
    from PIL import Image, ImageDraw
    def draw(case):
        image = Image.new("RGB", (160, 160), (30, 30, 30) if case == 'changed_background' else (245, 245, 245))
        pen = ImageDraw.Draw(image)
        pen.rectangle((30, 20, 130, 140), fill=(160, 160, 160))
        pen.rectangle((40, 30, 120, 50), fill=(230, 230, 230))
        pen.text((45, 34), "130" if case == 'changed_number' else "120", fill=(0, 0, 0))
        if case != 'missing_component':
            pen.rectangle((42, 60, 50, 68), fill=(0, 0, 0))
        if case == 'deformed_handle':
            pen.ellipse((60, 60, 115, 70), fill=(0, 0, 0))
        else:
            pen.rectangle((60, 60, 115, 70), fill=(0, 0, 0))
        for y in range(80, 100, 2 if case != 'changed_texture' else 5):
            pen.line((40, y, 120, y), fill=(60, 60, 60))
        pen.rectangle((40, 110, 120, 130), fill=(130, 20, 20) if case == 'changed_color' else (20, 70, 130))
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return buffer.getvalue()
    definitions = [
        ('number', [40, 30, 81, 21], "text_mismatch"),
        ('component', [40, 58, 14, 14], "component_missing"),
        ('handle', [58, 58, 60, 15], "geometry_mismatch"),
        ('texture', [40, 80, 81, 20], "texture_mismatch"),
        ('color', [40, 110, 81, 21], "color_mismatch"),
    ]
    checks = []
    for identifier, region, failure in definitions:
        check = {"id": identifier, 'method': 'rgb_color' if identifier == 'color' else 'aligned_pixels',
                 'failure_type': failure, 'source_region': region, 'output_region': region,
                 'comparability': {'corresponding_regions': True, 'object_only': True,
                                      'controlled_lighting': True, 'geometric_alignment': True,
                                      'homogeneous_material': True},
                 'pixel_tolerance': 0, 'maximum_changed_fraction': 0,
                 'maximum_stddev': 0, 'tolerance': 0}
        checks.append(check)
    return draw('control'), {identifier: draw(identifier) for identifier, _, _ in CASES}, checks


def score(evaluations: list[dict]) -> dict:
    if not isinstance(evaluations, list) or not evaluations:
        raise ValueError('Missing evaluations.')
    expected = {identifier: defect for identifier, defect, _ in CASES}
    keys, normalized = set(), []
    tp = tn = fp = fn = unknown_positive = unknown_negative = 0
    for evaluation in evaluations:
        key = (evaluation['evaluator'], evaluation['repetition'])
        if (not isinstance(key[0], str) or not key[0].strip() or type(key[1]) is not int or
                key[1] < 1 or key in keys):
            raise ValueError('Invalid or duplicate evaluation identifier.')
        keys.add(key)
        answers = evaluation['cases']
        values = {item["id"]: item['result'] for item in answers}
        if len(values) != len(answers) or set(values) != set(expected):
            raise ValueError('Incomplete coverage or duplicate cases.')
        for identifier, answer in values.items():
            if answer not in {'conformant', 'divergent', 'unverified'}:
                raise ValueError('Invalid evaluation result.')
            positive = expected[identifier]
            if answer == 'unverified':
                unknown_positive += int(positive)
                unknown_negative += int(not positive)
            elif positive:
                tp += int(answer == 'divergent')
                fn += int(answer == 'conformant')
            else:
                fp += int(answer == 'divergent')
                tn += int(answer == 'conformant')
        normalized.append(values)
    positive_total = tp + fn + unknown_positive
    negative_total = tn + fp + unknown_negative
    total = positive_total + negative_total
    agreements = comparisons = 0
    for left, right in itertools.combinations(normalized, 2):
        agreements += sum(left[identifier] == right[identifier] for identifier in expected)
        comparisons += len(expected)
    return {'evaluations': len(evaluations), "tp": tp, "tn": tn, "fp": fp, "fn": fn,
            'unverified_positives': unknown_positive, 'unverified_negatives': unknown_negative,
            'sensitivity': tp / positive_total if positive_total else None,
            'false_positive_rate': fp / negative_total if negative_total else None,
            'false_negative_rate': fn / positive_total if positive_total else None,
            'undetected_defect_rate': (fn + unknown_positive) / positive_total if positive_total else None,
            'coverage': (total - unknown_positive - unknown_negative) / total if total else None,
            'agreement': agreements / comparisons if comparisons else None,
            'evaluation_comparisons': comparisons,
            'independence_demonstrated': False}


def self_test() -> dict:
    from PIL import __version__ as pillow_version
    source, images, checks = fixtures()
    cases = []
    results = []
    passed = True
    for identifier, defect, failure in CASES:
        measured = [check_regions(check, source, images[identifier]) for check in checks]
        failures = {check['failure_type'] for check in measured if check['result'] == 'divergent'}
        answer = ('unverified' if any(check['result'] == 'unverified' for check in measured)
                  else 'divergent' if failures else 'conformant')
        ok = answer == ('divergent' if defect else 'conformant') and (failure is None or failure in failures)
        passed = passed and ok
        cases.append({"id": identifier, 'result': answer})
        results.append({"id": identifier, 'expected': 'divergent' if defect else 'conformant',
                        'result': answer, 'test_passed': ok, "checks": measured})
    metrics = score([{'evaluator': 'synthetic_comparator', 'repetition': 1, 'cases': cases}])
    return {"schema": 1, 'test_passed': passed, 'type': 'controlled_synthetic', 'cases': results,
            'tools': {"python": sys.version.split()[0], "pillow": pillow_version},
            'metrics': metrics, 'limitation': 'Does not recognize text or measure real-photograph interpretation or auditor independence.'}


def prepare(root: Path, destination: str) -> dict:
    root = root.resolve(strict=True)
    target = Path(destination)
    target = target if target.is_absolute() else root / target
    # The parent must exist within the root; exclusive mkdir preserves previous runs.
    parent = confined(root, target.parent)
    if target.name in {"", ".", ".."}:
        raise ValueError('Invalid destination.')
    source, images, checks = fixtures()
    target = parent / target.name
    target.mkdir(exist_ok=False)
    names = {"original.png": source, **{name + ".png": data for name, data in images.items()}}
    hashes = {}
    for name, data in names.items():
        with (target / name).open("xb") as stream:
            stream.write(data)
        hashes[name] = hashlib.sha256(data).hexdigest()
    metadata = {"schema": 1, 'type': 'controlled_synthetic', "hashes": hashes, "checks": checks,
                'ground_truth': [{"id": name, 'defect': defect, 'failure_type': failure} for name, defect, failure in CASES]}
    with (target / 'cases.json').open("x", encoding="utf-8") as stream:
        json.dump(metadata, stream, ensure_ascii=True, indent=2)
    return {'prepared': True, 'cases': len(CASES), 'destination': target.relative_to(root).as_posix()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--self-test', action="store_true")
    mode.add_argument('--prepare')
    mode.add_argument('--evaluations')
    parser.add_argument('--root', type=Path)
    args = parser.parse_args()
    try:
        if args.self_test:
            result = self_test()
        elif args.prepare and args.root:
            result = prepare(args.root, args.prepare)
        elif args.evaluations and args.root:
            result = score(read_json(confined(args.root, args.evaluations))['evaluations'])
        else:
            raise ValueError('Provide the authorized root.')
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0 if result.get('test_passed', True) else 1
    except (ImportError, OSError, ValueError, KeyError, TypeError, AttributeError):
        print(json.dumps({"error": 'Benchmark refused; check optional Pillow, paths, destination, and evaluations.'}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
