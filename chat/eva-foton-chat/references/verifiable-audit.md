# Traceable Evidence, Selective Checks, and Evaluation

Internal agent reference for EVA Foton Chat. Inputs are photographs/briefs attached in the conversation; delivery is in that conversation. Any paths, JSON files, SKU/RUN identifiers, locks, or Python commands below are internal runtime details managed by the agent, never folders or commands the user must provide.

These executable checks validate documentary consistency and narrowly defined comparisons. They do not independently prove correct visual interpretation. Python standard-library tools provide evidence validation; optional Pillow provides region comparisons and the synthetic benchmark. No automatic dependency installation, OCR, or C2PA is implemented.

## Attribute evidence

Every run requires `evidence_version=1` in `progress.json` and `product_truth.json`. Each globally shared attribute appears once, with stable component/instance IDs and applicability conditions:

```json
{
  "evidence_version": 1,
  "traceable_attributes": [
    {
      "id": "component_profile",
      "attribute": "component_cross_section",
      "value": "rectangular",
      "status": "confirmed",
      "application_conditions": ["Corresponding component is visible"],
      "evidence": [{
        "file": "original.jpg",
        "sha256": "MEASURED_SOURCE_HASH",
        "region": "The component, including its ends",
        "observed_value": "rectangular",
        "visibility": "visible",
        "confidence": "high",
        "status": "confirmed"
      }],
      "conflicts": []
    }
  ]
}
```

Replace placeholders with measured data. Attribute status is `confirmed`, `unknown`, or `conflicting`; unknown/conflicting values are null. Evidence status is `confirmed`, `corroborated`, `inconclusive`, or `conflicting`. Visibility is `visible`, `partial`, `hidden`, or `unknown`; confidence is `high`, `medium`, `low`, or `unknown`. Confidence is judgment, not calibrated probability. Confirmation requires a corresponding observed value, visible/partial region, high confidence, and no conflict. A hidden part does not establish its shape.

Conflicts use `type="source_conflict"`, at least two inventoried source `files`, and a `description`. Preserve divergent interpretations/extraction versions instead of silently combining variants.

Each original description contains `original_file.relative_path`, `original_file.sha256`, `referenced_global_attributes`, and nonempty `critical_features`. Each criterion has a unique `id` and `global_attribute_id` linking to a referenced confirmed attribute, plus optional boolean `mark_isolated_audit` when a structural sub-assembly must be audited in a region isolated from recognizable brand marks whenever spatially separable. Recognizable brand logos, emblems, badges, or wordmarks in `traceable_attributes` use optional `surface_scoped_mark: true`, nonempty `target_surface`, and `preserve_exact_mark_design: true` (requiring exact original logo preservation while prohibiting global structural prior inference). `manifest.json.source_descriptions` covers every original exactly once. Planned outputs independently link to these descriptions; studio additionally requires one output per original. Scene output counts do not weaken source coverage.

For [cross-view details](cross-view-consistency.md), the confirming evidence is the original where content is readable. Local unreadability in a wider view does not invalidate a corresponding close-up. Keep that distinction and compare the integral output region against the close-up. The validator does not discover surface correspondences or prove that the generator transferred the graphics correctly.

```text
python scripts/evidence.py --root AUTHORIZED_ROOT --sku SKU --run RUN
python scripts/evidence.py --root AUTHORIZED_ROOT --sku SKU --run RUN --prompt sys/RUN/prompts/studio_001_v00.txt
```

The validator only reads and prints JSON. Exit 0 means documentary conformity; exit 1 means refusal. It checks original hashes, coverage, source regions, states, IDs, confirmed links, surface-scoped mark rules, output/source links, and document stability. When `--prompt` is supplied (and automatically during native reservation whenever `surface_scoped_mark` attributes exist), it also verifies the six operational blocks, explicit `target_surface` anchoring, exact original mark-design preservation wording, and anti-prior edition-lock wording, while rejecting destructive logo-removal instructions. The native reservation helper repeats this under its lock and also requires `descriptions_conform=true` in progress and the description audit before calling.

## Selective region checks

```json
{
  "source": "original.jpg",
  "output": "img/RUN/studio_001_v00.png",
  "inventory": "sys/RUN/inventory.json",
  "checks": [{
    "id": "surface_color",
    "method": "rgb_color",
    "failure_type": "color_mismatch",
    "source_region": [100, 120, 40, 30],
    "output_region": [200, 240, 80, 60],
    "coordinate_system": "stored_pixels",
    "comparability": {
      "corresponding_regions": true,
      "object_only": true,
      "controlled_lighting": true,
      "homogeneous_material": true
    },
    "maximum_stddev": 4,
    "tolerance": 8
  }]
}
```

```text
python scripts/audit_regions.py --root AUTHORIZED_SKU --request sys/RUN/requests/region_audit.json
python scripts/audit_regions.py --root AUTHORIZED_SKU --extract-crops sys/RUN/requests/isolated_crops.json
```

Regions are measured `[x, y, width, height]` pixels. `stored_pixels` uses stored coordinates without EXIF rotation. For regions selected from an EXIF-oriented display use `exif_display`; only the decoded inspection copy is oriented, never original bytes. Identify the coordinate system in reports. Example coordinates/thresholds are not universal: measure corresponding regions and justify tolerances per task. Save revisions atomically in support.

When perspective or lighting differs (including studio relighting, `scene`, `ugc`, and `lifestyle`), `--extract-crops` deterministically writes 100% native-pixel `source` and `output` crop pairs atomically inside `sys/RUN/` (`crop_dir` confined under `sys/`) without generative resizing, recording measured dimensions and SHA-256 hashes while keeping `visually_inspected=false` and `visual_approval_granted=false`. Each region entry declares `id`, `role` (`exact_mark_fidelity`, `mark_isolated_structure`, or `detail_region`), `source_region`, and `output_region`. Whenever recognizable brand logos, emblems, or wordmarks exist on the object, extract an `exact_mark_fidelity` pair (to verify the original logo/emblem design was not altered) alongside `mark_isolated_structure` pairs framed to exclude the brand mark whenever spatially separable, eliminating gestalt brand-recognition bias during Pass 2 structural inspection.

| Method | Validity and measurements |
|---|---|
| `rgb_color` | Corresponding isolated object regions, controlled light, homogeneous material, `maximum_stddev` and `tolerance` in 0-255. Compares maximum mean-channel RGB difference. Rejects applicability when channel variation exceeds the limit. No calibrated physical color or white-balance compensation. |
| `aligned_pixels` | Corresponding isolated regions, controlled light, `geometric_alignment=true`, equal crop sizes, `pixel_tolerance` in 0-255, `maximum_changed_fraction` in 0-1. Counts pixels exceeding maximum channel difference. No automatic registration, SSIM, OCR, or universal geometric identity measurement. |

Comparability flags are auditor declarations requiring actual support. ICC profiles, unsupported modes/transparency, missing tools, invalid regions, or unmet conditions yield `unverified`; do not convert originals or falsely claim alignment to pass the test. Processing records hashes of stable bytes. Perspective/light differences in scenes generally prevent naive pixel equality.

Results are criterion-level `conformant`, `divergent`, or `unverified`. Exit 0 requires all requested checks conformant. No result sets visual approval or edits the manifest. `audit_ready` additionally checks actual-inspection flags, both visual passes, empty defects, and conformant evidence-backed coverage of mandatory IDs; it remains a documentary prerequisite rather than an independent visual judgment. Any substitution of evidenced structural, surface, or hardware details with a generic category prior or different variant is a blocking defect requiring `v01`–`v03` correction, never approval with minor notes.

## Defect taxonomy

Keep `defects` descriptions and `defect_details` entries with `type`, `criterion`, `description`, and `source_evidence`. Supported types are `geometry_mismatch`, `component_missing`, `component_extra`, `texture_mismatch`, `color_mismatch`, `text_mismatch`, `logo_mismatch`, `orientation_mismatch`, `occlusion_unresolved`, `source_conflict`, and `prior_variant_drift`. Use `prior_variant_drift` whenever a recognizable brand mark, emblem, wordmark, or category cue causes any structural contour, housing internal geometry, aperture subdivision, seam topology, or sub-assembly to revert or drift toward an earlier, more common, or externally learned product edition while keeping the mark recognizable; use `logo_mismatch` or `text_mismatch` whenever the original logo, emblem, or literal inscription design itself is altered. Unresolved occlusion does not prove a missing part. Mandatory unresolved criteria prevent approval.

## Synthetic checks and scoring

```text
python scripts/benchmark.py --self-test
python scripts/benchmark.py --root AUTHORIZED_PROJECT --prepare benchmark/samples
python scripts/benchmark.py --root AUTHORIZED_PROJECT --evaluations benchmark/evaluations.json
```

The synthetic test draws seven fixtures: intact control, changed number, missing component, deformed handle, changed texture, changed color, and changed background. Five object defects should diverge; intact and background-only controls should conform. Number checking compares aligned pixels and does not recognize text. `--prepare` creates a new directory exclusively, preserves fixture hashes and a ground-truth file, and refuses overwrites. Preserve interrupted partial directories. Synthetic drawings are never product references or generation substitutes.

An evaluation file uses `evaluations`, each with `evaluator`, positive integer `repetition`, and `cases` entries containing `id` and `result`. IDs are `control`, `changed_number`, `missing_component`, `deformed_handle`, `changed_texture`, `changed_color`, `changed_background`. Every evaluation covers all seven once; evaluator/repetition pairs are unique. Results are `conformant`, `divergent`, or `unverified`.

TP correctly rejects a defect; TN accepts a control; FP rejects a control; FN accepts a defect. Sensitivity divides TP by all defect cases including abstentions. FP/FN rates use all corresponding control/defect cases. Abstentions reduce coverage and count with FN toward the undetected-defect rate. Agreement compares labels, including abstentions, over evaluation pairs; with no pair it is null. Agreement is not correctness, and the program cannot establish evaluator independence.

## Real-photo evaluation procedure

Build evidence-grounded criteria before generation, independently checking the originals rather than taking generated JSON as an unquestioned answer key. Use generic case IDs and keep actual product identity out of the public package. Evaluate standard studio and optional scene, UGC, and Lifestyle paths separately. Include wide-view surfaces whose text/graphics are readable only in another original close-up. Keep the same source set, generator/model, delivery, repeat count, and attempt budget across conditions. Count failed/uncertain calls and unverified criteria; do not report only selected successes.

For blinded review provide originals, output candidates with neutral IDs, and task/scene requirements, without condition labels, generator prompts, interpretive conclusions, or the answer key. Review whole images and integral output regions. Compare literal text, artwork/layout, geometry, per-instance counts, textures, physical integration, scene adherence, premium execution appropriate to the mode, and regressions. Use repeated independent evaluations and adjudicate disagreements explicitly. Distinguish approval at v00 from eventual approval within v03; report attempts, actual time/cost when recorded, coverage, critical defects, agreement, and results by mode. Keep an independent mapping/answer key outside evaluator inputs.

The current executable benchmark scores its seven synthetic cases only. This real-photo procedure has no measured generation result or universal success claim until real samples and audits are collected.

## Traceability

Record provider/model/revision, actual parameters, time, reference hashes/order, prompt/request/global/contract hashes, and real operation IDs when available. Native transport records reservations, returned-byte hashes/dimensions, timestamps, factual tool metadata, and evidence validation. Never log keys, arbitrary raw responses/error bodies, or image Base64. Record parameters or seed only when actually exposed and used by the native tool; otherwise retain null. Do not infer API payload metadata from the native workflow. SHA-256 detects byte changes, not storage immutability or exact reproduction after provider changes.
