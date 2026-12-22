# Output, Audit, Reservation, and Resume Contract

Internal agent reference. The user attaches photos and receives results/checkpoints in the conversation. The agent creates the following isolated layout inside the host runtime; never ask the user for a directory, SKU/RUN, terminal command, or API key. All paths in run documents are relative to that internal SKU directory unless a raster request explicitly uses paths relative to its authorized parent root. Run documents use English filenames and fields. Use an exclusive RUN identifier containing only letters, digits, underscores, or hyphens.

## Layout

```text
SKU/
  original.jpg
  detail.png
  img/RUN/
    studio_001_v00.png
  sys/RUN/
    inventory.json
    execution_request.json
    image_settings.json
    json/original_001.json
    description_audit.json
    product_truth.json
    requests/studio_001_v00.json
    prompts/studio_001_v00.txt
    attempts/studio_001_v00.json
    audit/studio_001_v00.json
    progress.json
    references.md
    manifest.json
    REPORT.md
```

Mode item prefixes/types are `studio`, `scene`, `ugc`, and `lifestyle`. Preserve every rejected image and attempt. Crops, scene plans, artwork conversions, logs, and other support belong in `sys/RUN`, never in the source inventory. Original sources are exact attached photograph bytes staged by `chat_inputs.py`, with attachment IDs/names/roles in its transport record; do not discover previous outputs as inputs. Do not alter unrelated workspaces, `sys/status.json`, server/application state, or originals.

## Source coverage and planned items

`inventory.json` has `sku`, `run`, and a stable ordered `photos` list containing `source`, measured `sha256`, and `bytes`. List only supplied originals; supplied artwork is additional and does not count as an original photo. Unknown hashes/dimensions are null with limitations and cannot pass executable validation.

`manifest.json` separates complete source analysis from planned output count:

```json
{
  "sku": "SKU",
  "model": null,
  "reasoning_effort": null,
  "image_tool": null,
  "raster_model": null,
  "source_descriptions": [
    {"source": "original.jpg", "source_json": "sys/RUN/json/original_001.json"}
  ],
  "items": [
    {
      "id": "studio_001",
      "type": "studio",
      "source": "original.jpg",
      "source_json": "sys/RUN/json/original_001.json",
      "status": "planned",
      "selected": null,
      "attempts": []
    }
  ]
}
```

Create all items before the first call. Every original has exactly one `source_descriptions` record linked to its own JSON/hash. Standard studio has one output item per original. Advanced scene/UGC/Lifestyle can request fewer or more outputs than original photographs while retaining full source description coverage. Every item identifies a real primary original/source description; additional pertinent original references are attached as needed. Autonomous items additionally have `scene_case_id`, exactly matching the requested plan count and distinct case IDs.

An approved attempt records integer `version`, `image`, measured `sha256`, `width`, `height`, `prompt`, `audit`, and `status="approved"`; `selected` points only to one approved image. Rejected attempts remain recorded. Errors without images use null image/hash/dimensions. Model names, reasoning effort, seed, provider IDs, or parameters are recorded only when actually identifiable or used; otherwise use null.

## Evidence and audit gates

All runs require `evidence_version=1` in both global truth and progress, `traceable_attributes`, and criterion links as defined in [verifiable audit](verifiable-audit.md). Before generating, `progress.json` and `description_audit.json` must both have `descriptions_conform=true`, based on actual reconciliation. The native reservation helper verifies these under its lock before reserving an operation. It does not grant visual approval.

An initial audit is deliberately not approved:

```json
{
  "image": null,
  "sha256": null,
  "visually_inspected": false,
  "double_verification": {
    "pass_1_view_and_structure": false,
    "pass_2_details_and_sku_invariants": false
  },
  "status": "rejected",
  "defects": ["Visual inspection has not been completed."],
  "defect_details": [],
  "unverified": [],
  "checks": []
}
```

After actual inspection, each `checks` entry has a unique `criterion`, nonempty `source_evidence`, and `result` of `conformant`, `divergent`, or `unverified`. Include expected/observed per-instance counts, regions, methods, limitations, and actual requested/received dimensions where relevant.

Bind every completed output audit to `image` (the SKU-relative output path) and the measured `sha256` of the inspected bytes. Both visual passes and evidence-backed coverage of all mandatory IDs from the item's source description are required for a completed audit, including a rejection. `audit_complete` checks completion; `audit_ready` additionally requires no defects/divergent checks and conformant mandatory criteria. All checks, including additional optional ones, require valid result values, unique nonempty IDs, and nonempty evidence lists. These functions never perform visual inspection themselves.

Pass 1 checks target view, structural planes, proportions, functional orientation, complete framing, and studio background or authored scene integration. For scenes also check mode requirements, anatomy/contact when applicable, operator access, scale relations, supports, shadows, reflections, occlusions, and action. Pass 2 compares every visible component, fastening, texture, color, literal inscription, original symbol/graphic, and inherited SKU invariant against the individual/global records and all pertinent originals. Inspect propagated graphics/text and revision-defining structural sub-assemblies in regions of the full-resolution output at 100%, not just a thumbnail. When recognizable brand marks or emblems are present, audit `exact_mark_fidelity` (confirming zero alteration to the original logo/emblem design) separately from `mark_isolated_structure` crops (excluding the mark whenever spatially separable to catch `prior_variant_drift` toward older or pretrained brand editions). See [cross-view consistency](cross-view-consistency.md).

Approval requires actual inspection, both passes true, no defects, evidence-backed conformant checks for every mandatory criterion, intact output bytes, and adequate delivery. Genuinely hidden details may remain unverified, but a mandatory unresolved criterion prevents selection. Without vision or sufficient evidence retain `selected=null`. Errors record technical status without headers, keys, arbitrary exception bodies, or other secrets.

## Exclusive ownership and attempts

The orchestrating agent acquires `sys/eva-foton.skill.lock` through exclusive creation and records only owner/session ID, RUN, and time. Confirm that no application queue or independent executor is processing the same SKU; the skill lock is not automatically shared with a server. Keep ownership throughout orchestration. Release only a lock owned by the current executor and only when no call remains active. After a crash, reconcile process ownership, external operation IDs, reservations, and existing files before clearing a lock; age alone proves nothing.

Use the exact lock fields `{"owner":"SESSION_ID","run":"RUN","time":"UTC_TIMESTAMP"}`. Owner IDs contain 1-128 letters, digits, underscores, or hyphens. Include the same `owner` in each raster operation request; it is an internal session identifier, not a credential or a user configuration requirement. Chat staging acquires the orchestration lock. Native reservation/record helpers require matching unchanged ownership and serialize mutation under their shared lock. No helper may steal or replace a competing owner's lock. The agent must check matching ownership before every run-document update and retain it across extraction, generation, auditing, and delivery. This path does not read API configuration.

Before each raster call:

1. Save the full English operational prompt and unchanged product literals, actual reference order, resolved execution contract, and next cumulative version.
2. Run `scripts/native_attempt.py reserve` internally. It validates evidence/history/settings under the shared mutation lock and creates `attempts/ITEM_vNN.json` exclusively with `status="reserved"`; reservation consumes the version. Do not manually create or overwrite a reservation. Invoke the native tool only after successful reservation.
3. Make one generation call. If asynchronous, follow the same operation ID. Polling is not a second generation.
4. Run `scripts/native_attempt.py record` internally to save returned bytes exclusively without overwriting another attempt. Preserve the exact native PNG/JPEG/WebP return and the core-compatible PNG carrier, with no resizing or upscaling. Measure dimensions and both hashes, open the image, and audit it before selection.
5. Update attempt/manifest/progress using a unique same-directory temporary file plus atomic replacement. Preserve cumulative history, finalized records, and selected outputs; preserve earlier audit revisions when revising a judgment.

Timeout does not prove a provider failed to generate. A reserved, errored, or unknown-outcome call consumes its version. Reconcile using the saved operation ID and files; never resend the same reservation automatically. Unknown pending outcomes block subsequent calls. Service/authentication/quota failures suspend raster work without switching provider or automatically spending the remaining attempts.

Versions are contiguous integers 0-3, filenames v00-v03. A prepared prompt/request without a reservation/call does not consume an attempt. Never create v04, restart IDs, or rename outputs to escape the limit. At the limit use `rejected_at_limit` and no selected image.

Before any further generation in the run, reconcile every existing output with its attempt hash and a completed audit bound to the same image/hash, even when the pending output belongs to another item. Pending/unknown attempts also block the run. A completed rejected audit permits a bounded correction; approval must agree with the manifest selection and prevents regeneration. Preserve native return metadata as factual delivery history; the visual judgment belongs in the audit and manifest.

## Frozen settings and resume

The initial snapshot also freezes `source_hashes`, `evidence_document_hashes` (inventory, global truth, and individual descriptions), `description_audit_sha256`, and `planned_items` (IDs, types, source/description links, and case IDs). Manifest statuses/attempts and progress may evolve; the evidence baseline and output plan may not. Compare this snapshot before every attempt. Existing history with missing or incomplete frozen evidence is blocked for reconciliation, never silently rebaselined; do not create a new run to bypass this refusal.

`image_settings.json` freezes the native backend, resolution, ratio, null `generation_model`, resolved execution contract hash, and direction input hashes once a run starts. The native tool identity is frozen in `native_generator`; record only actually exposed metadata. Neither an API flag nor saved configuration can change Chat's native-only route. Backend, native binding, delivery, or creative changes require a new explicitly requested run; never create one just to hide pending work. Record factual backend/tool metadata in attempts and the delivery report.

For custom files, freeze and recheck the selected `scene_file` through `direction_input_hashes` together with the execution contract. An incompatible frozen run remains blocked for reconciliation.

On resume, preserve the same SKU/RUN, mode, sources/hashes, model, settings, IDs, reservations, reviewed translation, scene plan, and all selections. Save a support checkpoint of existing artifact hashes and the manifest before new writes. Reconcile outputs without audits before calling again; count versions across manifest, output files, reservations, and audit records. Verify frozen source hashes and keep finalized history as a prefix. Do not regenerate approved items. Report history separately by presentation mode.

## Delivery

Verify JSON, paths confined to the internal SKU, full source description coverage, planned item counts, original/output hashes, PNG chunks/CRC, actual dimensions, attempt limits, and audit/selection links. Byte integrity checks do not replace pixel decoding and visual inspection. `references.md` records actual source roles and any authorized research or its absence. `REPORT.md` states known models, sources, approved/planned counts per mode, selected images, measured delivery, evidence/audit locations, limitations, and next steps. Return selected images plus a concise status directly in the conversation, and export the internal artifacts as a portable checkpoint. For resume, the user continues the conversation or reattaches that checkpoint; the agent restores and validates it without asking for internal paths. Incomplete work is partial; missing tools/access/permissions have specific blockers. Do not describe a planned action as completed.
