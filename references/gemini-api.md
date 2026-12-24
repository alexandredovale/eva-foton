# Optional Gemini API Integration

Native/local generation is selected whenever the current skill invocation omits `--api` and requires neither `INSTALL.cmd` nor a key. Adding `--api` selects the configured Gemini API and authorizes its calls and transmission of the supplied references for that request. No additional natural-language authorization phrase is required. Personal configuration or a saved request JSON alone cannot select the API. Keep backend/provider/model fixed within a started run; quota, authentication, or service failures do not authorize automatic provider switching or retries.

## Installation and secrets

Run `INSTALL.cmd` in Windows, or `python scripts/install.py` in an interactive terminal. Options are `--destination`, `--resolution`, `--aspect-ratio`, `--configure`, and `--config-dir`. The installer copies a self-contained English package exclusively; it refuses to overwrite another installation. `--configure` updates only personal settings. Importing a skill does not run its installer automatically.

The key is entered privately with hidden terminal input and stored outside the package in `~/.config/eva-foton/settings.json`, protected by Windows user DPAPI or Unix file mode 0600. Never place it in chat, arguments, examples, source files, or reports. Do not read project `.env` files or expose arbitrary provider errors. Saving configuration makes no paid call. Python 3.11+ standard library is sufficient; no SDK or PyYAML is required.

```text
python scripts/install.py --resolution 4K --aspect-ratio 3:2
python scripts/install.py --destination SKILL_DIRECTORY/eva-foton
python scripts/install.py --configure
python scripts/generate_image.py --check
```

These terminal commands are setup alternatives and diagnostics, not a mandatory sequence after installation. After one-time configuration, the user supplies the product inputs and invokes the skill in their assistant or IDE:

```text
$eva-foton studio --api --res 4K --ratio 3:2
$eva-foton advanced ugc auto --api --res 4K --ratio 9:16 --cases 3
```

The agent prepares the evidence, resolved contract, and operation files and runs the internal executor automatically. `--api` works with standard and every Advanced mode/strategy and does not imply Advanced. `--check` reads only public settings and reports whether a credential is configured; it does not decrypt/display the key, test account/model access, or generate an image. If private configuration is unavailable, report the API setup blocker without requesting a secret in conversation or switching the selected backend.

## Delivery

**Recommended quality:** For the expected EVA Foton quality, prefer **2K or higher using your API key** (`--api`). The default remains **1K** for direct native generation in Antigravity/Codex, where an image tool is available. Example: `$eva-foton studio --api --res 2K --ratio 3:2`. This recommendation does not automatically enable API calls or change an explicit request.

The automatic model with `--api` is `--nano3` (`gemini-nano-banana-3`). Select `--nano2.1`, another editable catalog flag, or `--model OFFICIAL_MODEL_ID` to choose explicitly, in any profile/mode. See [model selection](gemini-model-selection.md). Known restrictions are enforced before reservation; Nano Banana 2.1 does not accept 8K in this adapter. Future IDs are accepted syntactically without assuming provider access or compatibility. The run's `generation_model` controls the payload and frozen model; personal credential settings never override it. No automatic model fallback is performed.

The adapter uses the configured official Gemini model/endpoint and account quota. Built-in classes are `1K`, `2K`, `4K`, `8K`; ratios are `1:1`, `3:2`, `2:3`, `16:9`, `9:16`. See the complete 20-pair table in [HOW_TO_USE.md](../HOW_TO_USE.md#4-all-delivery-combinations-supported-by-this-adapter). These are adapter capabilities; do not assert a broader provider capability list without verifying it before a separate integration change.

Explicit run parameters override defaults. Resolution in prompt prose alone does not configure the API; use structured `resolution` and `aspect_ratio` matching the resolved execution contract. Settings freeze after the first attempt. Measure actual output bytes; do not apply a local upscale or claim provider-native synthesis merely because a class was requested.

## One reserved raster attempt

Prepare inventory, all source descriptions, global truth, description audit, English prompt, source/graphic references, planned manifest, and the resolved execution request first. The latter must contain `generation_backend="gemini_api"`, resolved from `--api`. The API adapter refuses a native contract before loading personal configuration or decrypting a credential. All runs require English evidence fields and `evidence_version=1`; progress and the description audit must both have `descriptions_conform=true`. Pending/unknown reservations block subsequent versions until reconciled.

Save a raster operation request in `SKU/sys/RUN/requests/studio_001_v00.json`; its paths are relative to the authorized parent root:

The agent first holds `sys/eva-foton.skill.lock` with matching `owner`, `run`, and `time` fields. Copy its owner/session ID into the operation's `owner` below. This is internal orchestration metadata; the user does not need to provide an extra parameter. The adapter verifies ownership before reading personal configuration and before reservation/call, keeps the orchestration lock untouched, and releases only its own raster lock.

```json
{
  "sku_dir": "SKU",
  "run": "RUN",
  "owner": "SESSION_ID",
  "item_id": "studio_001",
  "version": 0,
  "execution_request": "SKU/sys/RUN/execution_request.json",
  "prompt_file": "SKU/sys/RUN/prompts/studio_001_v00.txt",
  "references": ["SKU/original.jpg"],
  "resolution": "4K",
  "aspect_ratio": "3:2"
}
```

```text
python scripts/generate_image.py --root AUTHORIZED_ROOT --request SKU/sys/RUN/requests/studio_001_v00.json
```

Advanced item prefixes/types additionally support `scene`, `ugc`, and `lifestyle`. All generation, including automatic standard studio, requires a ready execution contract prepared by the agent without extra user setup. Autonomous operations include `scene_case_id`; the manifest's case IDs/count must match the authored plan, and referenced product attributes must be confirmed. Frozen contract hashes prevent silently changing direction during a run. Manual scene files are scoped to the SKU, parsed as objects, and hashed for stability.

The adapter sends one to five PNG/JPEG/WEBP references (at most 20 MB total) placed before the English operational prompt in the multimodal input array so visual pixel evidence anchors the model prior to surface-scoped text tokens. Source-language product literals and original emblem/logo designs remain unchanged and confined to their designated target surfaces. At least one reference must be an inventoried original. References cannot come from generated output directories. When `product_truth.json` records `surface_scoped_mark` attributes, the adapter also validates six-block prompt structure, target-surface anchoring, exact mark-design preservation, and anti-prior edition-lock clauses before reserving an attempt. Convert supplied SVG artwork faithfully in support before attaching, preserving provenance and limits. Match attachment indices in the prompt to the actual reference order.

Under an exclusive per-SKU raster lock the adapter validates history/evidence, reserves `attempts/ITEM_vNN.json` exclusively, and makes one POST. It uses the official HTTPS endpoint, an API-key header, the configured revision, and structured response format parameters; no redirects, raw responses, headers, keys, or provider error bodies are recorded. Asynchronous polling follows the same operation ID, never a second generation call.

Received PNG bytes receive EVA Foton copyright and generation configuration in UTF-8 iTXt without re-encoding pixels, then are saved exclusively to `img/RUN/ITEM_vNN.png`; another returned format is preserved in support and decoded into the PNG when Pillow is available. The PNG also receives EXIF and XMP when absent, and an `ITEM_vNN.jpg` metadata copy is written beside it when Pillow is available. Each attempt also writes `img/RUN/ITEM_vNN.md` with generated filenames, command description, full resolved/custom configuration, measured delivery, and the final metadata-bearing image hash. Metadata includes measured dimensions/hash, actual parameters and reference hashes, prompt/request/global/contract/payload hashes, evidence validation, times, and operation ID when available. Seed is unsupported and rejected; it is recorded as null, never claimed as used. Traceability does not guarantee exact reproduction.

The result is `generated_requires_visual_audit` or a delivery rejection, never visual approval. Open the image, perform both audit passes, and update audit/manifest atomically. Errors preserve and consume their reservation; uncertain outcomes require operation/file reconciliation before proceeding. No automatic retries or v04 are permitted. Follow [output contract](output-contract.md) for ownership, resume, delivery, and full-resolution graphic/text inspection.

Before another call, every existing output in the run must have a completed audit at `audit/ITEM_vNN.json`, bound to its SKU-relative `image` path and measured `sha256`. A rejected audit permits a correction; an approved audit must agree with the manifest selection and prevents regeneration. Unknown outcomes or an unaudited output in another item also block calls. Frozen settings additionally preserve the initial source hashes, evidence documents, description-audit hash, and planned item links; never recreate this baseline over existing attempts.
