# Execution Contract: Standard and Advanced

This is the English operational contract for the single `eva-foton` skill. Original multilingual requests and product literals are preserved as provenance, not translated into different product content.

## Routing and ownership

`$eva-foton` automatically selects standard studio; users need not choose parameters or create JSON. The skill obtains authorized product inputs, resolves generator defaults, and completes the evidence/generation/audit workflow. `advanced` exposes editable direction and parameterization. Modes are `studio`, `scene`, `ugc`, and `lifestyle`; `auto` and `custom` are strategies for scene/UGC/Lifestyle. UGC defaults to custom when no strategy is supplied. Premium advertising execution applies to all generated scenes, including documentary UGC, without fabricating claims or changing the product.

The agent handles natural language, translation, reference inspection, scene authorship, prompt construction, and semantic review. `scripts/request_contract.py` handles deterministic option/JSON normalization and structural validation only. It never calls a language or image model, reads credentials, or writes artifacts. A normalized request can still require translation/semantic review or an authored scene plan.

## Normalized fields

Backend selection is independent of profile, mode, strategy, and delivery: `--api` in the current invocation resolves `generation_backend="gemini_api"` and `--openai` resolves `"openai_api"`; the two are mutually exclusive, and the absence of both resolves `"native"`. A configured key, saved JSON, or natural-language scene instruction cannot activate an API. The flag itself authorizes this request's calls/reference uploads to the selected provider; no extra authorization sentence is required. The agent must carry that resolved field into the saved contract and route to the selected executor.

| Field | Contract |
|---|---|
| `contract_version` | Integer `1`. |
| `profile` | `standard` or `advanced`. |
| `mode` | `studio`, `scene`, `ugc`, or `lifestyle`. |
| `generation_backend` | `native` by default; `gemini_api` only when the current invocation includes `--api`; `openai_api` only when it includes `--openai`. Derived at intake, overriding any saved configuration value. |
| `generation_model` | Full API model ID: default `gemini-nano-banana-3` for `gemini_api` and `gpt-image-2.6-sunburst` for `openai_api`. Null for native. Set through one catalog flag of the selected provider (`--nano3`, `--nano2.1`, `--gpt2.6-flare`, etc.), `--model`, or execution JSON; explicit options override JSON. |
| `delivery.resolution` | `1K` by default; `2K`, `4K`, or `8K` when explicitly selected. |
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

Unknown fields and invalid types are refused. Null optional direction fields add no explicit instruction. Defaults are 1K/3:2 for direct native Antigravity/Codex execution. Saved API preferences do not replace the native default. Recommend 2K or higher with an API key and explicit `--api` or `--openai` for the expected EVA Foton quality; the recommendation does not change routing or delivery automatically. JSON configuration overrides defaults; explicit options override JSON. Ambiguous contradictions involving prose remain pending rather than being silently overridden. Never use a scene's embedded delivery suggestions as an automatic settings override.

## Multilingual processing

For model selection and future aliases read [Gemini model selection](gemini-model-selection.md) and [OpenAI API](openai-api.md#models). Model choice does not imply Advanced or authorize an API call without current `--api` or `--openai`. Known delivery restrictions are checked locally. The resolved full model ID, rather than an alias whose meaning can later change, is sent and frozen for the run.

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

This is a generic shape, not a completed plan for every object. Replace placeholders and illustrative prose with actually confirmed IDs and authored direction using the field mapping below. Preserve partial user constraints and make cases meaningfully distinct without changing the object's identity. Plan exactly `case_count` cases and audit supported use, framing, anatomy/contact when relevant, light, reflections, occlusions, and original inscriptions. An empty/unresolved plan blocks auto generation.

### Material-aware case authorship (auto only)

For `scene auto`, `ugc auto`, and `lifestyle auto` (including equivalent `--auto-scene` requests), resolve material-dependent decisions while authoring each case, after the individual/global descriptions have been reconciled and approved, and before saving the ready execution contract and creating the existing start-of-run frozen settings, which precede the first reservation. Reuse the approved observations and [adaptive material direction](art-direction.md#adaptive-material-optical-and-photographic-intelligence); do not repeat extraction or add another model call/audit cycle. The later full evidence validation still requires the complete manifest and must pass before any raster reservation. Planning never grants generation approval.

The request's top-level `direction` holds shared constraints. Carry every applicable explicit constraint into each case's existing `direction` before filling delegated gaps. Material-aware authorship fills lighting, supported camera direction, and material restrictions only; scene, style, people, and action follow the mode/brief planning without adaptive rewriting. Resolve one coherent direction per case; do not treat a case as permission to override a shared restriction. If a supplied case, user instruction, mode requirement, or material choice conflicts with confirmed evidence or another explicit constraint, keep it unresolved and block dependent execution. Creative selection may use no additional optical technique. Unknown material properties remain unknown rather than becoming required values.

| Existing case field | Authoring responsibility |
|---|---|
| `direction.scene.type`, `direction.scene.description` | Retain the setting and supported use/state from the existing auto planning and shared constraints; the material refinement does not rewrite them. Do not embed a second competing light or camera recipe. |
| `direction.lighting` | Write one concrete English instruction for this case's relevant surfaces: source/direction/diffusion, supported reflection or transmission behavior, and exposure/detail visibility as useful. Preserve material distinctions and explicit light constraints. If no added technique is useful, state the retained mode/brief lighting; do not leave a generic placeholder or a list of library terms. |
| `direction.camera` | Resolve the source-supported view, `reference_frame`, framing, and any justified position/height/angle direction so the light reveals the material without distortion, hidden construction, or unreadable mandatory details. Optional values may remain null when unsupported or unnecessary; do not invent calibrated focal length, aperture, ISO, distances, or dimensions. |
| `direction.photographic_style` | Retain the mode/brief's photographic language from planning; material guidance does not select or rewrite it. UGC retains plausible available light/spontaneity. |
| `direction.visual_restrictions` | Record concise applicable material/optical limits and uncertainties, deduplicating inherited restrictions. For example, preserve observed brushing, avoid a chrome conversion, or retain unknown IOR/composition. Do not turn those unknowns into product attributes. |
| `direction.people`, `direction.action` | Honor shared constraints and mode-specific people/interaction rules. Material presentation must not introduce unsupported use, physical contact, states, or occlusion of mandatory features. |
| `evidence_attribute_ids` | Link the relevant confirmed global observations, including material identity only when confirmed. If identity is unknown, link the confirmed appearance/finish instead. Do not reference an unknown attribute as if confirmed. |
| `usage_basis` | Explain the supported use/state and briefly why the chosen material/light/camera combination follows the linked observations; state when no additional technique was needed. Do not duplicate the full instructions or technical library. |

Keep exactly the existing case/direction keys and value types. These are agent authorship rules, not new JSON fields, provider controls, or stronger physical measurements. The normalizer does not infer materials or populate the plan; it continues to validate structure only. Review each authored case against the originals, shared constraints, confirmed IDs, and the other populated fields. Unsupported optional camera values remain null; unknown physical properties are retained as limitations in existing prose/restrictions.

After the case review, validate the ready contract with the existing `validate_contract(..., require_ready=True)`, save the complete plan atomically under the SKU ownership, finalize its matching manifest items, and run the full evidence gate. Resolve discrepancies before reservation. Existing locks, input/evidence hashes, backend/model/delivery, authorization, case count, audit passes, and v00-v03 remain unchanged.

### Compile the selected case into the prompt (auto only)

Select exactly the case named by the item's `scene_case_id`. Its populated `direction` is the resolved presentation decision record; compile it into the existing six blocks without another adaptive selection or a second overlay of top-level/default direction:

| Existing source | Prompt destination |
|---|---|
| Confirmed observations linked by `evidence_attribute_ids`, with original attachments and individual/global records | OBJECT: expand the relevant material/appearance and source/surface links once. IDs and filenames alone do not transmit visual evidence. |
| `direction.photographic_style` | TRANSFORMATION: retain the authored photographic language without changing product identity. |
| `direction.camera`, applicable `direction.people` and `direction.action` | COMPOSITION: retain the chosen view/reference frame, framing, and supported interaction. |
| `direction.lighting` | LIGHTING: include this exact authored instruction once as `RESOLVED_LIGHTING_BY_SURFACE`; do not append a default softbox or reselect effects. |
| `direction.scene` | BACKGROUND: compile the authored setting while retaining the selected case's action/state in the appropriate composition instructions. |
| `direction.visual_restrictions`, source limitations, and existing fidelity guards | RESTRICTIONS: preserve every distinct constraint, deduplicate equivalent prose, and retain unknowns without weakening evidence, exact-mark, geometry, or audit requirements. |

`usage_basis` is the explanation/traceability record, not a second lighting or camera recipe to append to the prompt. Before reservation, the agent compares the compiled prompt with every applicable non-null case direction and restriction; missing, contradictory, or newly invented decisions must be resolved before generation. Python structural validation does not perform this semantic comparison. Save the actual prompt with its normal hashes/reference order.

Freeze the reviewed execution contract through the existing start-of-run mechanism. On resume, reuse the frozen case and reserved prompt; do not backfill new fields, re-author decisions, or rewrite an existing plan. Permitted corrections reinforce the same case decisions and address recorded defects within v01-v03, without changing frozen direction. A requested change to the plan follows the existing new-run authorization rules, never a reset to bypass pending outcomes or consumed attempts. Standard/Advanced studio and custom requests retain their existing direction workflow.

Each raster item uses `type="ugc"`, `"scene"`, or `"lifestyle"`, a matching ID such as `ugc_001`, and a `scene_case_id` matching exactly one planned case. The raster request also includes that case ID and the path to the resolved execution request. Plan item count and case IDs must match the autonomous plan exactly. All originals retain source descriptions independently of output count. Creating or normalizing a plan does not reserve a raster attempt; calling/reserving does. Auto delegates creative planning; only `--api` selects and authorizes the Gemini backend, and only `--openai` the OpenAI backend.

## Custom scene file direction

Use the supplied custom JSON directly through `scene_file`; preserve its bytes and path. Read the whole brief, compile its original requirements and resolved explicit execution constraints once into the English prompt, and retain translation review without creative rewriting. Evidence-backed material/lighting guidance must fit the supplied camera, style, framing, scene, case count, and restrictions. Do not replace the brief or treat custom as auto. Resolve contradictions before reservation; an unresolved conflict remains a blocker.

Scene-object validation, confined paths, direction-input hashes, pre-call stability checks, and the start-of-run freeze apply directly to the selected file. On resume, verify that same frozen direction and reuse reserved prompts.

## Execution artifacts and invariants

Save the resolved English contract as `sys/RUN/execution_request.json` under the run lock, atomically. Preserve the original request and its reviewed translation. Save complete six-block prompts with actual reference order, product criteria, and the selected scene brief. The raster operation includes `execution_request`, optionally `scene_case_id`, and the final structured delivery parameters. Its hash is frozen in `image_settings.json` when generation begins. Scene files and execution documents are hashed and checked again before reservation/call.

Standard studio still plans one output per original. Advanced scene/UGC/Lifestyle plans the requested scenes while the manifest's `source_descriptions` covers every original. All modes require `evidence_version=1`, `descriptions_conform=true`, traceable attributes, both visual passes, full-resolution text/graphic inspection, v00-v03, exclusive reservations, and honest partial/blocked outcomes. Auto/custom direction never weakens the product evidence contract.
