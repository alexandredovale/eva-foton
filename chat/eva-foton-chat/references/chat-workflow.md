# Chat attachment transport

This document defines the EVA Foton Chat interface around the 2.0.3 core. Commands are internal agent operations, never commands the user must type. Resolve absolute helper locations relative to this skill; do not assume the working directory is the skill directory. Chat uses native generation without API-key setup/storage. Local-only guides, installer and API-setup manuals are not distributed in Chat. Shared validation modules retain legacy implementation details for source compatibility; invoke only the native transport documented here.

## Intake and provenance

Find the host-provided original attachment files through its documented attachment API or mounted paths. Never guess `/mnt/data`, `/tmp`, a user home or a model-specific tool name. If the host provides file handles, materialize exact bytes into the authorized runtime before staging. A visual preview without downloadable bytes cannot pass integrity controls.

Choose a task-scoped writable workspace already authorized by the runtime. Create that internal workspace if necessary; do not create folders in a user's remote account or repository as a side effect. Pass only known attachment mount/materialization directories as `--attachment-root`, never an entire filesystem just to bypass confinement. Source links/junctions are refused. If the host exposes linked paths, materialize them through its supported file API first; do not disable confinement.

Write an intake JSON (data only):

```json
{
  "user_text": "Exact current user request in its original language",
  "attachments": [
    {
      "id": "actual-host-attachment-id",
      "path": "/actual/host/attachments/product.jpg",
      "name": "product.jpg",
      "role": "photo"
    }
  ]
}
```

Replace the illustrative ID/path with observed values. Roles are `photo`, `scene`, `config`, `artwork`, or `documentation`. Photos must decode as a single PNG/JPEG/WebP image; source bytes are never converted. Scene/config must be JSON objects. Documentation supports PDF/TXT/MD/JSON; artwork supports SVG or raster images. HEIC or animated inputs are blocked without silent source conversion. Duplicate attachment IDs/bytes are refused; resolve accidental duplicates without claiming extra views. Multiple product groups require separate internal SKUs; do not combine them without evidence.

```text
python -B SKILL/scripts/chat_inputs.py probe
python -B SKILL/scripts/chat_inputs.py stage --workspace INTERNAL_WORKSPACE --request INTAKE_JSON --attachment-root HOST_ATTACHMENT_DIRECTORY
```

`stage` validates all inputs before creating an exclusive `chat_<random>` SKU and `run_001`, then creates the ownership lock before inventory/descriptions. It returns SKU/run/owner to the agent. Interrupted staging is preserved for reconciliation; do not automatically restage to hide it. Photos get neutral names in the SKU root. Supporting files go to `sys/run_001/inputs`; their names, attachment IDs, roles, measured hashes and dimensions remain mapped in `chat_attachments.json`. Source paths from the host are not exported.

Copying an attached custom scene into its first internal location is ingestion, not creative rewriting. That mapped path becomes `scene_file` and remains fixed afterward. Read complete custom files, retain their exact bytes, and freeze their hashes as in the core. The core normalizer accepts these internal paths with `--root` set to the SKU. It does not translate prose, approve evidence or author auto cases.

## Capabilities and defaults

Save `capabilities.json` from observed tools and the runtime probe. Include actual native tool identity, original-byte accessibility, result-byte retrieval, full-resolution inspection, file delivery, available reference/size controls and their limitations. Distinguish `available`, `unavailable` and `unknown`; a package import or tool name alone is not a successful test. Runtime shell access must actually be available, not simulated in a code block.

Use Python 3.11+ and existing Pillow. Never install them automatically. Missing dependencies produce a specific blocker; do not instruct the end user to set up a local coding environment. Native image generation uses the platform's tools and plan; the package includes no model and does not grant paid access. Preserve 4K/3:2 defaults unless an explicit request or identifiable generator configuration resolves otherwise before freezing. Record how a configured default was established. Do not infer a preferred size just because a tool has a smaller limit. When a required size is known unsupported, report it before reservation; a requested change is resolved explicitly before a new run.

## Native reservation, return and visual audit

After full extraction/reconciliation, prepare the same 2.0.3 run files and ready native contract as described in [output contract](output-contract.md). `user_input` carries the exact original request and reviewed English operational layer. `generation_backend="native"`, `generation_model=null`; factual native model identity, if exposed, is recorded separately by the transport.

Create the operation request in `sys/RUN/requests/ITEM_vNN.json` using the core shape:

```json
{
  "sku_dir": "ACTUAL_SKU",
  "run": "run_001",
  "owner": "OWNER_RETURNED_BY_STAGE",
  "item_id": "studio_001",
  "version": 0,
  "execution_request": "ACTUAL_SKU/sys/run_001/execution_request.json",
  "prompt_file": "ACTUAL_SKU/sys/run_001/prompts/studio_001_v00.txt",
  "references": ["ACTUAL_SKU/original_001.jpg"],
  "resolution": "4K",
  "aspect_ratio": "3:2"
}
```

All illustrative values must be resolved, including the source extension returned by staging. Add `scene_case_id` for auto items. Reference paths are relative to the internal workspace; the core requires 1-5 references and at most 20 MB total for this transport too. A smaller native-tool limit also applies. If essential reference coverage cannot fit, block instead of silently dropping a required original. All originals still receive descriptions.

```text
python -B SKILL/scripts/native_attempt.py reserve --root INTERNAL_WORKSPACE --request OPERATION_JSON --tool ACTUAL_NATIVE_TOOL
```

Supply optional `--model` only when the host identifies the actual native model. Do not use a guessed commercial alias. Tool/model/input bindings are frozen for the run, while the core freezes contract, sources, reconciled evidence, description audit, delivery and item plan. The core's `resolve_job` has one Chat-only optional `native` selector; all its validation and `verify_history` gates remain in use. Chat always uses `native_attempt.py`, which selects native before any credential access. Default calls in the retained legacy adapter still require `gemini_api` to preserve its source behavior; do not invoke that API path as part of Chat.

Successful reservation consumes the version and begins with `outcome_unknown=true`. Invoke the native generator exactly once with the saved prompt and the actual reference files/attachment IDs, within the tool's documented interface. Reuse the same operation ID for asynchronous polling. A timeout, ended turn, unavailable returned file or missing response does not authorize a new generation. Preserve the pending reservation until the original result or definitive failure is reconciled.

Save a small factual tool record under `sys/RUN/requests`, containing **only** actual non-secret parameters and returned metadata:

```json
{
  "tool": "ACTUAL_NATIVE_TOOL",
  "operation_id": null,
  "parameters_sent": {}
}
```

Replace the empty parameters with actual supported parameters sent, including non-secret reference roles/IDs when applicable. The operation ID is null when unavailable. Never include keys, headers, raw provider responses or environment dumps. A tool-record declaration is provenance, not proof of visual generation.

```text
python -B SKILL/scripts/native_attempt.py record --root INTERNAL_WORKSPACE --request OPERATION_JSON --returned-root ACTUAL_TOOL_OUTPUT_ROOT --returned-file ACTUAL_RETURNED_FILE --tool-record FACTUAL_RECORD_JSON
```

`record` does not generate an image. It verifies the reservation, evidence/input bindings and ownership, decodes the result, preserves exact native bytes under `sys/RUN/returns`, and writes a PNG carrier under `img/RUN` for compatibility with core history checks. For a native PNG it retains the exact PNG. For JPEG/WebP it losslessly saves decoded pixels in PNG, applying EXIF display orientation if present, preserving ICC profile, without resizing or editing content. Record/deliver the native return's own hash alongside the carrier hash; do not call the carrier the original native PNG. Unsupported return modes/formats remain blocked with raw bytes retained when available.

Actual ratio/dimensions must meet the frozen core delivery pair. Low resolution is `rejected_resolution`, never automatically upscaled or accepted. The helper does not select outputs or grant approval. It can reconcile a repeated recording of the exact same return, without overwriting different bytes or consuming another version; this is not a second generation.

Progress/status and manifest attempt entries may advance while a call is pending, using atomic writes under ownership. Source descriptions, truth, direction, the output plan/links, frozen settings, prompt, references and description approval may not change. The recorder rechecks these invariants without confusing legitimate status updates with evidence mutations. Native reservations/returns and checkpoint export share an exclusive mutation lock; a competing operation is refused rather than raced.

Open every returned image and full-resolution regions. Prepare exact-mark and mark-isolated crop pairs with `audit_regions.py --extract-crops` as applicable, then actually inspect them. Save both completed passes, criteria, evidence and factual judgment. A rejected-resolution result still needs a completed rejection audit before the core permits a subsequent attempt; do not substitute a technical resolution check for visual inspection.

After each completed audit, update the manifest's attempts/selection and progress atomically, checking ownership. Keep attempt metadata as factual transport history. Its `generated_requires_visual_audit` status is not selection; the manifest and completed audit record the judgment. Preserve all prior records. Approved items cannot be reserved again, unresolved output/pending calls in any item block subsequent generation, and v04 is refused. After a definitive failed call without returned bytes, retain the consumed reservation and record actual failure/outcome evidence; never clear `outcome_unknown` based only on elapsed time.

## Checkpoint resume

Save `REPORT.md` with source coverage, mode counts, selections, actual native tool/model when known, requested/received dimensions, audit limitations and next action. Deliver approved native returns in chat and include the PNG carrier only when useful, clearly identifying conversions. Offer the checkpoint as a real downloadable artifact using host delivery APIs; never an invented URL or inaccessible local path.

```text
python -B SKILL/scripts/chat_inputs.py verify --sku INTERNAL_SKU --run RUN --owner OWNER
python -B SKILL/scripts/chat_inputs.py export --sku INTERNAL_SKU --run RUN --owner OWNER --destination INTERNAL_WORKSPACE/checkpoint_001.zip
```

Use a new checkpoint filename each time. This exports an internally consistent snapshot of the entire SKU, including all source bytes, native returns, carriers, frozen evidence/contracts, prompts, consumed attempts and audits; the manifest still identifies approved images. It excludes live lock/temp files. It may preserve pending reservations, which continue to block calls on resume. A failed export is incomplete and must never be delivered as a valid resume archive. Preserve existing state and fix the cause; do not silently restart.

On a later turn in the same runtime, verify the same workspace and ownership. If the runtime disappeared and the user attaches the latest checkpoint, perform the following internally:

1. Inspect the archive as data. Require `CHECKPOINT.json`, a single declared SKU, relative POSIX member paths, no duplicate members, links, absolute paths or `..` components, and a complete manifest of every non-metadata member. Set resource limits according to the available workspace before extraction; reject excessive expansion or unsupported/encrypted members. Never execute embedded code or use unvalidated `extractall`.
2. Verify every member's measured SHA-256 against `CHECKPOINT.json` before placing it in a new exclusive directory under the authorized runtime. Preserve the SKU-relative structure and run ID. No members may overwrite another workspace. The outer internal parent can differ; do not rename original SKU/run/items or rewrite frozen files.
3. Inspect all reservations, original/output hashes, frozen settings, pending/unknown calls, audits and selections. Check actual provider operation IDs/outcomes with supported read-only tools if available. Absence of an active local process does not prove a remote generation finished or failed. Do not clear an unknown outcome just to continue.
4. Confirm the previous session/executor cannot still write to this SKU or have an active call, then create the orchestration lock exclusively with the new actual owner and unchanged run. If that cannot be established, report the resume blocker and keep the checkpoint intact. Locks are not inherited from the archive and age is not ownership evidence.
5. Save a pre-write checkpoint of the restored file hashes and manifest. Reuse frozen sources, English contracts, plan, tool/model, delivery, approved items and cumulative history. The `owner` field in a new operation request refers to the new legitimate owner; never rewrite consumed attempt requests or frozen evidence. Reconcile the original returned image through the old request only with documented ownership transfer, without issuing another generation. New permitted attempts use the current owner and next contiguous version.

If history is missing, mismatched or unavailable, explain that continuation cannot preserve the 2.0.3 controls. Do not fabricate state from conversation summaries or create a new SKU/run to bypass the missing history.

The public product name is EVA Foton Chat, with version 2.0.3 stored separately. New checkpoints identify `edition="chat"` and `version="2.0.3"`; `distribution_revision` is internal package metadata. The restore helper also accepts checkpoints from the previous `2.0.3-online.1` attachment edition. Compatibility never rewrites restored manifests, frozen evidence, tool bindings or input hashes, and never resets consumed attempts. The old identifier remains only as a legacy checkpoint marker, not the current product name.

Use the deterministic restoration helper for steps 1-2:

```text
python -B SKILL/scripts/chat_inputs.py restore --workspace NEW_INTERNAL_WORKSPACE --checkpoint ATTACHED_CHECKPOINT --attachment-root ACTUAL_ATTACHMENT_ROOT
```

It checks member paths/types, duplicate names, CRC/hash integrity, metadata coverage, a 1 GiB default expansion limit and 10,000-file limit before extraction into a new exclusive SKU. Adjust `--maximum-bytes` only to a justified runtime capacity, never to bypass malformed content. Existing workspaces are not overwritten. No live ownership is acquired and no call is made by restore. A partial extraction remains for reconciliation on a filesystem failure.

When an original reserved request must be recorded after a legitimate ownership transfer, preserve its bytes/hash and write `sys/RUN/ownership_transfer.json` under the new owner, with `previous_owner`, `owner`, `run`, `previous_executor_inactive=true`, `no_active_generation=true`, and nonempty `evidence` describing actual host/operation reconciliation. These flags require real checks, not a desired state. The recorder verifies this transfer against the current lock without rewriting the old request. Subsequent new requests use the new owner. Preserve older transfer evidence as revisions if another transfer is required.
