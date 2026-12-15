# Execution Contract: Standard and Advanced

This is the English operational contract for the single `eva-foton` skill. It applies to new runs only. Original multilingual requests and product literals are preserved as provenance, not translated into different product content.

## Routing and ownership

`$eva-foton` automatically selects standard studio; users need not choose parameters or create JSON. The skill obtains authorized product inputs, resolves generator defaults, and completes the evidence/generation/audit workflow. `advanced` exposes editable direction and parameterization. Modes are `studio`, `scene`, `ugc`, and `lifestyle`; `auto` and `custom` are strategies for scene/UGC/Lifestyle. UGC defaults to custom when no strategy is supplied. Premium advertising execution applies to all generated scenes, including documentary UGC, without fabricating claims or changing the product.

The agent handles natural language, translation, reference inspection, scene authorship, prompt construction, and semantic review. `scripts/request_contract.py` handles deterministic option/JSON normalization and structural validation only. It never calls a language or image model, reads credentials, or writes artifacts. A normalized request can still require translation/semantic review or an authored scene plan.

## Normalized fields

Backend selection is independent of profile, mode, strategy, and delivery: `--api` in the current invocation resolves `generation_backend="gemini_api"`; its absence resolves `"native"`. A configured key, saved JSON, or natural-language scene instruction cannot activate the API. The flag itself authorizes this request's Gemini calls/reference uploads; no extra authorization sentence is required. The agent must carry that resolved field into the saved contract and route to the selected executor.

| Field | Contract |
|---|---|
| `contract_version` | Integer `1`. |
| `profile` | `standard` or `advanced`. |
| `mode` | `studio`, `scene`, `ugc`, or `lifestyle`. |
| `generation_backend` | `native` by default; `gemini_api` only when the current invocation includes `--api`. Derived at intake, overriding any saved configuration value. |
| `generation_model` | Full Gemini API model ID when using `gemini_api`; default `gemini-nano-banana-3`. Null for native. Set through one catalog flag (`--nano3`, `--nano2.1`, etc.), `--model`, or execution JSON; explicit options override JSON. |
| `delivery.resolution` | `1K`, `2K`, `4K`, or `8K`. |
| `delivery.aspect_ratio` | `1:1`, `3:2`, `2:3`, `16:9`, or `9:16`. |
| `direction.scene.type`, `description` | Optional English scene direction. Not product truth. |
| `direction.photographic_style` | Optional English photographic language. |
| `direction.camera` | Optional `position`, `height`, `angle`, `framing`, and a `reference_frame` defaulting to `object_functional_front`. Creative values are directions, not inferred measurements or EXIF. |
| `direction.lighting`, `people`, `action` | Optional English creative constraints. |
| `direction.visual_restrictions` | List of nonempty English restrictions. |
| `scene_file` | Optional custom scene JSON path relative to the SKU; no delivery dimensions required. |
| `autonomous_scene.enabled` | Boolean; enabled by `auto` or `--auto-scene`. |
| `autonomous_scene.case_count` | Positive integer, default 1; distinct planned outputs, not attempts. |
| `autonomous_scene.quality` | `premium_advertising`. |
| `autonomous_scene.plan` | Authored cases; empty until the agent completes evidence-grounded planning. |
| `user_input` | Original wording/language, English operational wording, translation status, and protected user literals. |
| `semantic_review_required` | Boolean; must be false before raster execution. |

Unknown fields and invalid types are refused. Null optional direction fields add no explicit instruction. Defaults are 4K/3:2; existing configured generator preferences are resolved by the agent and passed explicitly when different. JSON configuration overrides defaults; explicit options override JSON. Ambiguous contradictions involving prose remain pending rather than being silently overridden. Never use a scene's embedded delivery suggestions as an automatic settings override.

## Multilingual processing

For model selection and future aliases read [Gemini model selection](gemini-model-selection.md). Model choice does not imply Advanced or authorize an API call without current `--api`. Known delivery restrictions are checked locally. The resolved full model ID, rather than an alias whose meaning can later change, is sent and frozen for the run.

1. Capture the exact original request and identify its language in `user_input.original_text` and `original_language`.
2. Prepare `user_input.english_text` for the operational layer. Translate instructions only; preserve identifiers, paths, filenames, exact quantities/units, negation, camera relationships, and quoted literals. This is an agent responsibility, not an automatic Python translation feature.
3. In `protected_literals`, list exact literal substrings from the original request that must remain unchanged. Product inscriptions discovered in photographs are separately stored as literal evidence in the global/individual descriptions and mandatory criteria; they need not appear in the original request to be protected.
4. Review semantic equivalence against the original and resolve structured English fields. If meaning, scope, or a requested literal is lost, revise before execution. Retain unresolved ambiguity as a blocker.
5. Set `translation_status="reviewed"` and `semantic_review_required=false` after review. `not_required` is valid only for empty input or declared English input copied unchanged. `pending` blocks raster execution. A manually supplied English draft is still pending until reviewed.

The executor receives English operational instructions and unchanged source literals. It must not translate any product label, warning, scale, panel legend, logo, or graphic text, even if it is in Portuguese, Spanish, or another language. Preserve original spelling, accents, numbers, units, sequence, artwork, typography, surface, and placement. English prompts mark such source strings as immutable evidence. Preserve raw original input in support artifacts; do not forward it as a competing unreviewed instruction layer.

Structural validation checks protected substring preservation and review flags, not translation quality. Semantic review must be performed by the agent. Original user content can retain its language without making the operational schema or public package non-English.

## Autonomous scene planning

`ugc auto` delegates scene authorship after product evidence is consolidated and audited. `scene auto` authors product environments without people; `lifestyle auto` authors professionally produced human use/interaction. Use only supported geometry, states, operator orientation, physical scale relations, and documented use. Creative surroundings, wardrobe, lighting, and composition can be authored within the user's constraints. Do not invent product functions, material claims, dimensions, endorsements, performance results, or unsafe/unverified operation.

For every requested case, author exactly this object:

```json
{
  "id": "case_001",
  "direction": {
    "scene": {"type": "Evidence-supported use setting", "description": "An original scene brief authored for the audited object's confirmed use."},
    "photographic_style": "Credible documentary UGC with premium advertising execution",
    "camera": {"position": "A source-supported view", "reference_frame": "object_functional_front", "height": null, "angle": null, "framing": "Complete object with clear margins"},
    "lighting": "Plausible soft light that preserves the observed materials",
    "people": null,
    "action": null,
    "visual_restrictions": []
  },
  "evidence_attribute_ids": ["CONFIRMED_ATTRIBUTE_ID"],
  "usage_basis": "Explain which original evidence or supplied documentation supports this case's use and visible product state."
}
```

This is a generic shape, not a completed plan for every object. Replace placeholders with actually confirmed IDs and authored direction. Preserve partial user constraints and make cases meaningfully distinct without changing the object's identity. Plan exactly `case_count` cases, save the plan before generation, and audit supported use, framing, anatomy/contact when relevant, light, reflections, occlusions, and original inscriptions. An empty/unresolved plan blocks auto generation.

Each raster item uses `type="ugc"`, `"scene"`, or `"lifestyle"`, a matching ID such as `ugc_001`, and a `scene_case_id` matching exactly one planned case. The raster request also includes that case ID and the path to the resolved execution request. Plan item count and case IDs must match the autonomous plan exactly. All originals retain source descriptions independently of output count. Creating or normalizing a plan does not reserve a raster attempt; calling/reserving does. Auto delegates creative planning; only `--api` selects and authorizes the Gemini backend.

## Execution artifacts and invariants

Save the resolved English contract as `sys/RUN/execution_request.json` under the run lock, atomically. Preserve the original request and its reviewed translation. Save complete six-block prompts with actual reference order, product criteria, and the selected scene brief. The raster operation includes `execution_request`, optionally `scene_case_id`, and the final structured delivery parameters. Its hash is frozen in `image_settings.json` when generation begins. Scene files and execution documents are hashed and checked again before reservation/call.

Standard studio still plans one output per original. Advanced scene/UGC/Lifestyle plans the requested scenes while the manifest's `source_descriptions` covers every original. All modes require `evidence_version=1`, `descriptions_conform=true`, traceable attributes, both visual passes, full-resolution text/graphic inspection, v00-v03, exclusive reservations, and honest partial/blocked outcomes. Auto/custom direction never weakens the product evidence contract.
