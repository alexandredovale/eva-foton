# SPDX-License-Identifier: Apache-2.0
'Local region checks: controlled color and aligned pixels.'
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence import FAILURE_TYPES, read_json, stable_bytes
from inspect_files import confined


def number(value, minimum: float, maximum: float) -> float:
    if type(value) not in {int, float} or not math.isfinite(value) or not minimum <= value <= maximum:
        raise ValueError('Invalid numeric parameter.')
    return float(value)


def crop(data: bytes, region: list, coordinate_system: str = 'stored_pixels'):
    from PIL import Image, ImageOps
    if (not isinstance(region, list) or len(region) != 4 or
            any(type(value) is not int for value in region)):
        raise ValueError('Invalid region.')
    with Image.open(io.BytesIO(data)) as image:
        if coordinate_system not in {'stored_pixels', 'exif_display'}:
            raise ValueError('Invalid coordinate system.')
        if coordinate_system == 'exif_display':
            # Orient only the decoded copy; original bytes remain intact.
            image = ImageOps.exif_transpose(image)
        x, y, width, height = region
        if min(x, y) < 0 or min(width, height) < 1 or x + width > image.width or y + height > image.height:
            raise ValueError('Region outside the image.')
        if width * height > 4_000_000:
            raise ValueError('Region exceeds the local pixel limit.')
        # Transparency and color profiles require calibrated treatment, not silent conversion.
        if image.mode not in {"RGB", "L"} or image.info.get("icc_profile"):
            raise ValueError('Image mode or color profile is unsupported by this comparator.')
        return image.crop((x, y, x + width, y + height)).convert("RGB")


def check_regions(check: dict, source: bytes, candidate: bytes) -> dict:
    'Missing dependencies, comparability, or readability return unverified.'
    result = {'criterion': check.get("id"), 'method': check.get('method'),
              'result': 'unverified', 'failure_type': None, 'measurements': {},
              'source_region': check.get('source_region'), 'output_region': check.get('output_region'),
              'coordinate_system': check.get('coordinate_system', 'stored_pixels')}
    try:
        method = check['method']
        failure = check['failure_type']
        if not isinstance(check.get("id"), str) or not check["id"].strip() or failure not in FAILURE_TYPES:
            raise ValueError('Invalid identifier or taxonomy.')
        conditions = check['comparability']
        if conditions.get('corresponding_regions') is not True or conditions.get('object_only') is not True:
            raise ValueError('Region correspondence or object isolation is unconfirmed.')
        original = crop(source, check['source_region'], result['coordinate_system'])
        output = crop(candidate, check['output_region'], result['coordinate_system'])
        if method in {'rgb_color', 'aligned_pixels'}:
            from PIL import ImageChops, ImageStat
            if conditions.get('controlled_lighting') is not True:
                raise ValueError('Lighting is uncontrolled.')
            if method == 'rgb_color':
                if conditions.get('homogeneous_material') is not True or failure != "color_mismatch":
                    raise ValueError('Color check outside its validity domain.')
                maximum_stddev = number(check['maximum_stddev'], 0, 255)
                threshold = number(check['tolerance'], 0, 255)
                left, right = ImageStat.Stat(original), ImageStat.Stat(output)
                if max(left.stddev + right.stddev) > maximum_stddev:
                    raise ValueError('Nonhomogeneous region.')
                distance = max(abs(a - b) for a, b in zip(left.mean, right.mean))
                matches = distance <= threshold
                result['measurements'] = {'source_mean': left.mean, 'output_mean': right.mean,
                                       'maximum_rgb_difference': distance, 'tolerance': threshold}
            else:
                if conditions.get('geometric_alignment') is not True or original.size != output.size:
                    raise ValueError('Regions lack confirmed geometric alignment.')
                threshold = number(check['pixel_tolerance'], 0, 255)
                maximum_fraction = number(check['maximum_changed_fraction'], 0, 1)
                difference = ImageChops.difference(original, output)
                red, green, blue = difference.split()
                maximum = ImageChops.lighter(ImageChops.lighter(red, green), blue)
                histogram = maximum.histogram()
                changed = sum(count for level, count in enumerate(histogram) if level > threshold)
                fraction = changed / (original.width * original.height)
                matches = fraction <= maximum_fraction
                result['measurements'] = {'changed_fraction': fraction, 'maximum_fraction': maximum_fraction,
                                       'pixel_tolerance': threshold}
        else:
            raise ValueError('Unsupported method.')
        result['result'] = 'conformant' if matches else 'divergent'
        result['failure_type'] = None if matches else failure
    except (ImportError, OSError, ValueError, KeyError, TypeError, AttributeError):
        # Do not record system messages or exception contents.
        result['reason'] = 'Method unavailable, invalid parameters, or validity conditions not satisfied.'
    return result


def audit_selective(sku: Path, job: dict) -> dict:
    sku = sku.resolve(strict=True)
    source = confined(sku, job['source'])
    candidate = confined(sku, job['output'])
    inventory = read_json(confined(sku, job['inventory']))
    source_data, candidate_data = stable_bytes(source), stable_bytes(candidate)
    digest = hashlib.sha256(source_data).hexdigest()
    matches = [entry for entry in inventory.get("photos", []) if entry.get("source") == job['source']]
    if (source.parent != sku or inventory.get("sku") != sku.name or len(matches) != 1 or
            matches[0].get("sha256") != digest or not candidate.is_relative_to(sku / "img")):
        raise ValueError('Source or output violates the contract.')
    checks = job.get("checks")
    if not isinstance(checks, list) or not checks:
        raise ValueError('Missing criteria.')
    identifiers = [check.get("id") for check in checks]
    if any(not isinstance(identifier, str) or not identifier.strip() for identifier in identifiers) or len(set(identifiers)) != len(identifiers):
        raise ValueError('Missing or duplicate IDs.')
    results = [check_regions(check, source_data, candidate_data) for check in checks]
    for result in results:
        result['source_evidence'] = [{'file': job['source'], "sha256": digest, 'region': result['source_region']}]
    try:
        from PIL import __version__ as pillow_version
    except ImportError:
        pillow_version = None
    return {"schema": 1, "visually_inspected": False, 'visual_approval_granted': False,
            'tools': {"python": sys.version.split()[0], "pillow": pillow_version},
            'source': job['source'], 'source_sha256': digest, 'output': job['output'],
            'output_sha256': hashlib.sha256(candidate_data).hexdigest(), "checks": results,
            'limitation': 'Local results do not replace both visual passes or validate the whole image.'}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, type=Path, help='Authorized SKU directory')
    parser.add_argument('--request', required=True)
    args = parser.parse_args()
    try:
        job_path = confined(args.root, args.request)
        job_data = stable_bytes(job_path)
        job = json.loads(job_data.decode("utf-8-sig"))
        result = audit_selective(args.root, job)
        result['request_sha256'] = hashlib.sha256(job_data).hexdigest()
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0 if all(check['result'] == 'conformant' for check in result["checks"]) else 1
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        print(json.dumps({"error": 'Audit refused; check documents, paths, and source integrity.'}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
