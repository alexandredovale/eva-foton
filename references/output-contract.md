# Output, Audit, Reservation, and Resume Contract

All paths in run documents are relative to the SKU directory unless a raster request explicitly uses paths relative to its authorized parent root. Run documents use English filenames and fields. Use an exclusive RUN identifier containing only letters, digits, underscores, or hyphens.

## Layout

```text
SKU/
  original.jpg
  detail.png
  img/RUN/
    studio_001_v00.png
    studio_001_v00.md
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

Mode item prefixes/types are `studio`, `scene`, `ugc`, and `lifestyle`. Preserve every rejected image and attempt. Crops, scene plans, artwork conversions, logs, and other support belong in `sys/RUN`, never in the source inventory. Original sources are supplied photographs in the SKU root; do not discover previous outputs as inputs. Do not alter other SKUs, `sys/status.json`, server/application state, or originals.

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

All runs require `evidence_version=1` in both global truth and progress, `traceable_attributes`, and criterion links as defined in [verifiable audit](verifiable-audit.md). Before generating, `progress.json` and `description_audit.json` must both have `descriptions_conform=true`, based on actual reconciliation. The adapter verifies these under its lock before reserving an operation. It does not grant visual approval.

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

Use the exact lock fields `{"owner":"SESSION_ID","run":"RUN","time":"UTC_TIMESTAMP"}`. Owner IDs contain 1-128 letters, digits, underscores, or hyphens. Include the same `owner` in each raster operation request; it is an internal session identifier, not a credential or a user configuration requirement. The API adapter requires the matching lock before reading configuration and checks its unchanged contents under its raster lock and again before reservation/call. It never acquires, replaces, or releases the agent's orchestration lock. The agent must check matching ownership before every run-document update and retain it across extraction, generation, auditing, and delivery, including native execution.

Before each raster call:

1. Save the full English operational prompt and unchanged product literals, actual reference order, resolved execution contract, and next cumulative version.
2. The selected raster executor creates `attempts/ITEM_vNN.json` exclusively with `status="reserved"`; reservation consumes the version. Native orchestration reserves before its tool call; API orchestration lets the adapter acquire `raster-api.lock` and create its own reservation. Never pre-reserve an adapter attempt.
3. Make one generation call. If asynchronous, follow the same operation ID. Polling is not a second generation.
4. Pass the returned file to the finalization helper, which saves the PNG exclusively without overwriting another attempt. Finalize embedded metadata, the JPEG metadata copy, and the adjacent generation Markdown as described below, measure dimensions and the final metadata-bearing hash, then open the image and audit it before selection.
5. Update attempt/manifest/progress using a unique same-directory temporary file plus atomic replacement. Preserve cumulative history, finalized records, and selected outputs; preserve earlier audit revisions when revising a judgment.

Timeout does not prove a provider failed to generate. A reserved, errored, or unknown-outcome call consumes its version. Reconcile using the saved operation ID and files; never resend the same reservation automatically. Unknown pending outcomes block subsequent calls. Service/authentication/quota failures suspend raster work without switching provider or automatically spending the remaining attempts.

Versions are contiguous integers 0-3, filenames v00-v03. A prepared prompt/request without a reservation/call does not consume an attempt. Never create v04, restart IDs, or rename outputs to escape the limit. At the limit use `rejected_at_limit` and no selected image.

Before any further generation in the run, reconcile every existing output with its attempt hash and a completed audit bound to the same image/hash, even when the pending output belongs to another item. Pending/unknown attempts also block the run. A completed rejected audit permits a bounded correction; approval must agree with the manifest selection and prevents regeneration. Preserve adapter return metadata as factual delivery history; the visual judgment belongs in the audit and manifest.

## Frozen settings and resume

The initial snapshot also freezes `source_hashes`, `evidence_document_hashes` (inventory, global truth, and individual descriptions), `description_audit_sha256`, and `planned_items` (IDs, types, source/description links, and case IDs). Manifest statuses/attempts and progress may evolve; the evidence baseline and output plan may not. Compare this snapshot before every attempt. Existing history with missing or incomplete frozen evidence is blocked for reconciliation, never silently rebaselined; do not create a new run to bypass this refusal.

`image_settings.json` freezes generation backend, resolution, ratio, model, the resolved execution contract hash, and external direction input hashes once a run starts. Native generation follows the same rule as the API. `--api` selects the Gemini backend and `--openai` the OpenAI backend; the absence of both selects native generation, regardless of configured credentials. Resume an API run with the same flag again; an invocation without it cannot switch that existing run to native. Backend, delivery, or creative changes require a new explicitly requested run; never create one just to hide pending work. Record the selected backend in attempt metadata and the delivery report.

For custom files, freeze and recheck the selected `scene_file` through `direction_input_hashes` together with the execution contract. An incompatible frozen run remains blocked for reconciliation.

On resume, preserve the same SKU/RUN, mode, sources/hashes, model, settings, IDs, reservations, reviewed translation, scene plan, and all selections. Save a support checkpoint of existing artifact hashes and the manifest before new writes. Reconcile outputs without audits before calling again; count versions across manifest, output files, reservations, and audit records. Verify frozen source hashes and keep finalized history as a prefix. Do not regenerate approved items. Report history separately by presentation mode.

## Delivery

Verify JSON, paths confined to SKU, full source description coverage, planned item counts, original/output hashes, PNG chunks/CRC, actual dimensions, attempt limits, and audit/selection links. Byte integrity checks do not replace pixel decoding and visual inspection. `references.md` records actual source roles and any authorized research or its absence. `REPORT.md` states known models, sources, approved/planned counts per mode, selected images, measured delivery, evidence/audit locations, limitations, and next steps. Incomplete work is partial; missing tools/access/permissions have specific blockers. Do not describe a planned action as completed.

## Per-generation Markdown and embedded metadata

Every raster attempt writes `img/RUN/ITEM_vNN.md` inside the generation folder. Each successful attempt lists its PNG and Markdown filenames, measured dimensions, final image SHA-256, requested resolution/ratio, technical status, equivalent routing/delivery command and its description, complete resolved execution configuration, all auto cases, the selected case ID, full custom scene configuration and source hash when used, actual generator parameters when available, reference hashes, prompt/request/contract hashes, backend/model, and timestamps. Corrections use separate v01-v03 Markdown files, preserving the preceding records. Failed API attempts also record a Markdown audit without claiming a confirmed image. Native orchestration must record the same failure information if no image returns. The run-wide `sys/RUN/REPORT.md` and visual audits remain required.

The built-in delivery default is 1K/3:2 for native Antigravity/Codex generation. Before generation, inform the user in their language: for the expected EVA Foton quality, prefer 2K or higher using an API key and explicit `--api` or `--openai`. This recommendation does not block native 1K or silently change delivery/backend.

Generated deliverables follow the existing PNG contract. `scripts/generation_artifacts.py` adds UTF-8 PNG iTXt fields: `Copyright`, `Author`, `Software`, `Creation Time`, `Image Width`, `Image Height`, `Resolution`, `Aspect Ratio`, `EVA Foton Copyright`, and a structured `EVA Foton` JSON record. Existing provider fields are retained; standard fields are added only when absent. The EVA-specific fields always carry the EVA provenance. Copyright attribution is `EVA Foton - Evidence Algorithm`. The structured record preserves full resolved/custom configuration, actual parameters when recorded, measured dimensions, resolution/ratio, backend/model, references, time, and prompt/request/contract hashes. Do not add a visible watermark or alter product pixels. IDAT, EXIF, color profiles, and other non-EVA chunks remain byte-identical. Do not invent DPI, calibrated camera EXIF, or a provider-native resolution guarantee. Embedded attribution does not replace the required visual audit.

The PNG also receives an `eXIf` chunk and an XMP packet, each only when the provider supplied none. The EXIF date is the generation time, not a photographic capture; camera, lens, exposure, and DPI stay absent.

Windows documents title, author, and copyright properties for JPEG and TIFF, not PNG. The helper and API adapter therefore write `img/RUN/ITEM_vNN.jpg` beside each finalized PNG: same dimensions, quality 95, 4:4:4, with title, subject, tags, comments, authors, date, program, and copyright in EXIF/XMP. The title is `EVA Foton - ITEM_vNN`, the subject is the profile, mode, and strategy (`standard studio`), and the tag is `EVA Algorithm`. The comment holds the command, generator, delivery, run, and resolved configuration, or names the PNG field when it exceeds the segment budget; settings are never cut. This copy is lossy and derived: audit, select, hash-bind, and correct only the PNG, never use the copy as a reference, and do not count it as an output or attempt. It requires optional Pillow. The attempt records `metadata_copy` with `file` and `sha256`, or `reason` (`pillow_unavailable`, `copy_failed`, `destination_exists`). A missing copy never blocks, repeats, or invalidates a generation; running the helper again creates it without changing the PNG. An unrelated existing JPEG is never replaced.

Finalize metadata before measuring the hash used in manifest/audit/selection records. All final hashes refer to the metadata-bearing file; do not embed a self-referential final hash inside that same PNG. Never add/change metadata after visual auditing. Historical runs and showcase artifacts retain their original bytes; do not retrofit them.

The API adapter finalizes metadata, measures the final hash, and writes Markdown automatically under the existing raster lock. It persists the attempt before writing Markdown so an interrupted report can be repaired locally. If PNG CRC/metadata finalization fails, preserve the received PNG unchanged in `sys/RUN/returns/ITEM_vNN.png`, recording `returned_file` and `returned_sha256`; the consumed attempt remains blocked for reconciliation and is never resent automatically. For native generation, the orchestrating agent follows the existing evidence gate, ownership, freeze, and exclusive reservation before calling the native tool. Use the same raster operation request format and root-relative paths as the API, with a ready native `execution_request.json`. Native reservations must include `status="reserved"`, matching `prompt_sha256` and `execution_sha256`, plus the actual `parameters_sent` if identifiable (otherwise null). Do not copy the returned file into `img/RUN`; pass it to the helper with `--received`:

```text
python scripts/generation_artifacts.py --root AUTHORIZED_ROOT --request SKU/sys/RUN/requests/studio_001_v00.json --received RETURNED_FILE
```

Native tools may return JPEG or WEBP. The helper keeps those bytes unchanged in `sys/RUN/returns/ITEM_vNN.EXT`, records `received_file`, `received_sha256`, and `converted_to_png`, and decodes them once into the PNG deliverable with Pillow. The conversion adds no quality and is not an upscale. The API adapter does the same if the service returns another format. A PNG is used as received.

If the run has no raster request for the image, `--received FILE --sku SKU --run RUN --item ITEM --version N` still writes the PNG, JPEG copy, Markdown, and an attempt record with `finalization="direct"` and `evidence_validation="not_recorded"`. It never replaces another image, and it does not approve the image or satisfy the evidence, reservation, or audit requirements.

The helper verifies ownership, exclusive raster locking, frozen native settings/direction, reference stability and reservation hashes; it makes no API or generation call and reads no personal configuration. It updates the attempt with final measured delivery/hash, embedded metadata type, and `generation_audit`. A dimension/ratio mismatch remains `rejected_resolution`; otherwise the technical status is `generated_requires_visual_audit`. Native parameters must be the real tool arguments, never inferred from the contract. Do not claim the normalizer or helper proves that an unavailable native tool can meet a requested delivery.

Use this same helper to recreate a missing generation Markdown from an already finalized native/API attempt; it verifies the image hash and does not modify finalized pixels/metadata or spend another attempt. Reconcile a pending report before generating again. If finalization was interrupted before its attempt record was saved, preserve the returned image and reconcile locally under ownership; never regenerate to repair metadata or Markdown. Missing, changed, audited, or unknown-outcome artifacts must not be silently overwritten. Keep finalization and visual approval separate.
