# How to Use EVA Foton

EVA Foton is one white-label skill. `standard` and `advanced` are execution profiles; `studio`, `scene`, `ugc`, and `lifestyle` are modes; `auto` and `custom` are scene strategies. These tokens are interpreted by the skill, not registered as separate skills or independent platform slash commands. Product evidence and both audit passes always apply.

## 1. Automatic standard execution

**Recommended quality:** For the expected EVA Foton quality, prefer **2K or higher using your API key** (`--api` for Gemini or `--openai` for OpenAI). The default remains **1K** for direct native generation in Antigravity/Codex, where an image tool is available. Example: `$eva-foton studio --api --res 2K --ratio 3:2`. This recommendation does not automatically enable API calls or change an explicit request.

**Costs, sizes, and corrections:** API key costs are the user's responsibility, and a run can generate more than one image (`v00` plus up to three corrections, each one a generation that can be charged). EVA Foton can make mistakes; check every image. With the native generator only 1K is assured: before asking for 2K, 4K, or 8K without `--api` or `--openai`, check that Antigravity or Codex creates that size natively, at your own responsibility. Corrections to the object must be requested explicitly before the command is made; for example, headphones photographed with a torn ear cushion are delivered with a repaired cushion only when the request asks for it. See [Costs, results, and responsibility](README.md#costs-results-and-responsibility).

Invoke the skill with the product inputs. No extra setup or parameters are required:

```text
Use $eva-foton with the original photographs in the authorized SKU directory.
```

The skill automatically performs studio generation, one output per original, with the existing evidence and audit workflow. The built-in delivery defaults are 1K and 3:2; explicit execution requests take precedence. Saved API preferences do not replace the native default. Equivalent explicit forms:

```text
$eva-foton
$eva-foton standard
$eva-foton studio
$eva-foton standard studio
$eva-foton studio --res 1K --ratio 3:2
```

### Quick comparison: `standard` vs `advanced`

Both profiles enforce the exact same evidence workflow, exact logo/inscription preservation, anti-prior isolation, two-pass visual auditing, and `v00`-`v03` attempt budget. They differ only in creative control and output structure:

| Aspect | `standard` (default) | `advanced` |
|---|---|---|
| Purpose | Clean neutral-background studio photos (no environment, props, or people). | Creative studio control (`advanced studio`) or environmental/in-use scenes (`scene`, `ugc`, `lifestyle`). |
| Output count | Always **1 output per original** photograph. | Follows `scene.json` or `--cases N` in scene modes; 1 per original in `advanced studio`. |
| Creative options | Refused: accepts only delivery (`--res`, `--ratio`) and backend (`--api` or `--openai` / model). | Accepts `--lighting`, `--style`, `--framing`, `--camera-*`, `--people`, `--action`, `--config`, `--scene`, and `auto`/`custom`. |
| Invocation shortcut | `$eva-foton` or `$eva-foton studio` | Calling `scene`, `ugc`, or `lifestyle` activates `advanced` automatically. |
| Generator (`--api`, `--openai`) | Independent: native by default, Gemini API with `--api`, OpenAI Image API with `--openai`. | Independent: native by default, Gemini API with `--api`, OpenAI Image API with `--openai`. |

## 2. Complete command grammar and valid families

Generation backend is a separate choice in every command family: without `--api` or `--openai`, use the native generator; with `--api`, use the configured Gemini API; with `--openai`, use the configured OpenAI Image API. This also applies to standard studio and both auto/custom strategies. `--api` alone does not select Advanced. A saved key or JSON backend value cannot activate the API without the flag in the current invocation.

```text
$eva-foton [standard|advanced] [studio|scene|ugc|lifestyle] [auto|custom] [OPTIONS]
```

Omitted profile/mode means standard studio. `scene`, `ugc`, or `lifestyle` selects Advanced automatically. Supplying a configuration file or creative options also selects Advanced unless an explicit `standard` conflicts. A profile is followed by a mode before any strategy.

| Family | Valid form | Meaning |
|---|---|---|
| Standard studio | `$eva-foton [standard] [studio] [--api] [delivery options]` | Automatic evidence-driven studio workflow. |
| Advanced studio | `$eva-foton advanced studio [OPTIONS]` | Editable studio light, camera, composition, and style. |
| Custom general scene | `$eva-foton [advanced] scene [custom] [OPTIONS]` | User-authored environmental direction. |
| Automatic general scene | `$eva-foton [advanced] scene auto [OPTIONS]` | AI-authored environmental briefs grounded in the product evidence. |
| Custom UGC | `$eva-foton [advanced] ugc [custom] [OPTIONS]` | User-authored UGC direction with premium advertising execution. |
| Automatic UGC | `$eva-foton [advanced] ugc auto [OPTIONS]` | AI-authored UGC cases with premium advertising execution. |
| Custom Lifestyle | `$eva-foton [advanced] lifestyle [custom] [OPTIONS]` | Professionally produced human use/interaction from user direction. |
| Automatic Lifestyle | `$eva-foton [advanced] lifestyle auto [OPTIONS]` | AI-authored professionally produced product-in-use cases. |

Square brackets describe optional syntax and are not typed. `studio auto` and `studio custom` are invalid: standard studio already runs automatically, and studio customization belongs to `advanced studio`. Omitting the strategy in scene/UGC/Lifestyle means custom direction unless the configuration explicitly enables autonomous planning. `--auto-scene` is an alternative to the `auto` token; it is invalid with an explicit `custom` token.

## 3. All supported options

Options can be combined across the following groups subject to the compatibility rules below. Free creative descriptions have no finite list of possible phrases; the grammar, tables, and constraints define the supported combinations.

| Option | Accepted value | Purpose |
|---|---|---|
| `--api` | No value | Select and authorize the configured Gemini API for this request, including reference uploads. Without it, use the native generator. |
| `--nano3` | No value | Explicitly select Nano Banana 3; the automatic model when `--api` has no model override. Requires `--api`. |
| `--nano2.1`, `--nano2`, `--nanopro` | No value | Select the corresponding Gemini image model from the editable catalog. Requires `--api`. |
| `--model` | Official Gemini model ID or catalog alias | Select another compatible model without editing Python. Requires `--api`; mutually exclusive with shorthand flags. With `--openai`, it takes an OpenAI model ID or OpenAI catalog alias. |
| `--openai` | No value | Select and authorize the configured OpenAI Image API for this request, including reference uploads. Mutually exclusive with `--api`. |
| `--gpt2.6-sunburst`, `--gpt2.6-flare`, `--gpt2.5-sunburst`, `--gpt2.5-flare` | No value | Select the corresponding OpenAI image model from the editable catalog; `--gpt2.6-sunburst` is automatic. Requires `--openai`. |
| `--resolution`, `--res` | `1K`, `2K`, `4K`, `8K` | Delivery resolution class. |
| `--aspect-ratio`, `--ratio` | `1:1`, `3:2`, `2:3`, `16:9`, `9:16` | Delivery aspect ratio. |
| `--config` | Path to an English execution JSON object | Load editable parameters; explicit options override them. |
| `--scene` | Path to a scene JSON object | Load custom scene direction; does not set delivery dimensions. |
| `--scene-type` | English description | Type of environment or scene. |
| `--scene-description` | English description | Complete custom scene brief. |
| `--style` | English description | Photographic language, such as documentary, editorial, or catalog. |
| `--camera-position` | English description | Camera position relative to the object's functional front. |
| `--camera-height` | English description | Desired camera height; a creative instruction, not inferred EXIF. |
| `--camera-angle` | English description | Desired tilt or observation angle, supported by source evidence. |
| `--framing` | English description | Complete object, supported detail, margins, and composition. |
| `--lighting` | English description | Desired light direction and photographic treatment. |
| `--people` | English description | Whether and how people appear; UGC does not require people. |
| `--action` | English description | Evidence-supported action or interaction. |
| `--auto-scene` | No value | Delegate creative scene planning; equivalent to `auto`. |
| `--cases` | Positive integer | Number of autonomous cases; default 1. Requires auto planning. |
| `--instructions` | Exact original user text | Preserve free-form instructions for semantic interpretation. |
| `--language` | Language identifier | Original request language; not the language of product inscriptions. |
| `--english-instructions` | English operational translation | Supply an English working translation for review, paired with the original text. |
| `--root` | Authorized SKU directory | Scope configuration/scene paths in the local normalizer. |
| `--help` | No value | Display the local normalizer's accepted syntax and options. |

Names and aliases are English. The user may express the request itself in any language. The AI preserves that original request, translates operational instructions into English, reviews meaning, and then supplies resolved parameters to the executors. It never translates product labels, legends, logos, or warnings. See [the multilingual contract](references/execution-contract.md#multilingual-processing).

## 4. All delivery combinations supported by this adapter

The adapter defines 20 resolution/ratio combinations. Nano Banana 3 accepts all 20; the other bundled model aliases allow 1K/2K/4K with the five ratios, excluding 8K. Dimensions below are the adapter's expected pixel sizes, not a guarantee of native provider synthesis. Actual output bytes are measured and audited. Consult [model selection](references/gemini-model-selection.md) for editable aliases and future model IDs; known unsupported pairs are refused without automatic downgrade.

| Ratio | 1K | 2K | 4K | 8K |
|---|---|---|---|---|
| `1:1` | 1024 x 1024 | 2048 x 2048 | 4096 x 4096 | 8192 x 8192 |
| `3:2` | 1248 x 832 | 2496 x 1664 | 4992 x 3328 | 9984 x 6656 |
| `2:3` | 832 x 1248 | 1664 x 2496 | 3328 x 4992 | 6656 x 9984 |
| `16:9` | 1344 x 756 | 2720 x 1530 | 5440 x 3060 | 10880 x 6120 |
| `9:16` | 756 x 1344 | 1530 x 2720 | 3060 x 5440 | 6120 x 10880 |

```text
$eva-foton studio --res 1K --ratio 1:1
$eva-foton advanced studio --api --res 2K --ratio 16:9
$eva-foton advanced ugc auto --api --res 4K --ratio 9:16
$eva-foton advanced scene custom --api --scene "scene.json" --res 8K --ratio 2:3
```

Arbitrary width/height parameters are not implemented. Choose a supported resolution/ratio pair. A scene JSON need not contain any delivery dimensions; suggestions inside scene prose do not silently replace execution parameters.

## 5. Advanced studio combinations

Use any delivery pair with any supported creative studio fields, in JSON, options, natural language, or a mixture:

```text
$eva-foton advanced studio --api --res 4K --ratio 1:1 --style "Premium catalog photography" --lighting "Broad soft light with controlled reflections" --framing "Complete object with generous margins"
```

```text
$eva-foton advanced studio --api --config "request.json" --res 2K --ratio 3:2
```

```text
$eva-foton advanced studio
Use a supported three-quarter view, preserve the complete object, and apply soft directional light.
```

Studio excludes environmental scene fields, scene files, and auto scene planning. Use `scene`, `ugc`, or `lifestyle` when the request includes an environment. Camera choices must not expose unobserved construction or alter confirmed product geometry.

## 6. UGC custom and scene custom combinations

```text
$eva-foton advanced ugc custom --api --scene "scene.json" --res 4K --ratio 9:16
```

```text
$eva-foton advanced ugc custom --api --scene-type "Product-use setting" --scene-description "Show the audited object in a plausible setting that supports its documented use." --style "Documentary UGC with premium advertising execution" --camera-position "Supported three-quarter frontal position" --camera-height "Slightly above the object" --camera-angle "Gently downward" --lighting "Plausible soft available light" --people "No people" --framing "Complete object with clear margins" --res 4K --ratio 2:3
```

```text
$eva-foton advanced ugc custom --config "request.json" --ratio 9:16
Use the supplied scene direction and prioritize a clear reading of the product's original graphics.
```

```text
$eva-foton advanced scene custom --api --scene "scene.json" --style "Premium editorial photography" --res 4K --ratio 16:9
```

Custom mode requires usable scene direction before raster execution, supplied through the file, structured description, or semantically resolved natural language. It does not silently delegate missing direction to autonomous planning. A supplied scene file can be combined with additional constraints; record how the agent resolves them without dropping requirements.

Custom scene files are read directly, preserving their bytes, path, case count, scene, camera, style, framing, and explicit restrictions. Material/lighting guidance operates only within the supplied brief. Direction hashes and freeze are required; unresolved conflicts block execution. Camera guidance and the auto workflow below remain available. See [custom scene file direction](references/execution-contract.md#custom-scene-file-direction).

## 7. UGC auto and scene auto combinations

```text
$eva-foton advanced ugc auto --api --res 4K --ratio 9:16
$eva-foton advanced ugc auto --api --cases 3 --res 4K --ratio 2:3
$eva-foton advanced ugc --auto-scene --cases 2 --style "Premium documentary UGC"
$eva-foton advanced ugc auto --config "request.json" --people "No people" --framing "Complete object, no accidental cuts"
$eva-foton advanced scene auto --cases 2 --style "Premium editorial photography" --ratio 16:9
```

The AI reads and audits product evidence first, authors the requested number of distinct English scene cases, states each case's confirmed evidence IDs and supported use basis, checks camera/interaction feasibility, and preserves premium advertising execution. It saves the complete plan before generation and executes the requested cases within the already-authorized tool/API scope. It does not ask the user to fill the creative details delegated to auto mode. Unknown technical use conditions remain unresolved rather than being invented.

For `scene auto`, `ugc auto`, and `lifestyle auto`, the AI fills each case's existing lighting, camera, and material restriction fields from approved observations, retaining scene and photographic style from the authorized mode/brief planning before saving/freezing the ready contract. Shared user constraints are carried into each case; unsupported optional values stay null. The selected case supplies those same decisions to the prompt, including its exact lighting instruction, without a second selection or a default-light overlay. See [material-aware case authorship and prompt mapping](references/execution-contract.md#material-aware-case-authorship-auto-only); this is agent authorship, not automatic inference by the Python normalizer.

Auto can use a configuration and partial creative constraints. It cannot use a manual `--scene` file or explicit `custom` strategy. `--cases` counts distinct scene outputs, not correction attempts; each item still has at most v00-v03. Default case count is 1. No extra cases or generations are added without a request.

## Lifestyle combinations and mode distinctions

```text
$eva-foton advanced lifestyle custom --api --scene "scene.json" --res 4K --ratio 3:2
$eva-foton advanced lifestyle custom --config "request.json" --action "Show a supported manual interaction" --framing "Hands and the relevant product surface"
$eva-foton advanced lifestyle auto --api --cases 2 --res 4K --ratio 9:16
```

`scene` places the product in an environment without people or hands. UGC uses natural, spontaneous, smartphone-like available-light language, with people optional. Lifestyle requires supported human use/interaction with professional photographic production. Touching, opening, or operating can appear as an `--action` in UGC or Lifestyle, including hands-only framing. Premium execution preserves each mode's visual language rather than making every image look like a studio advertisement. These modes share all valid delivery, config, natural-language, and auto/custom combinations described above. See [scene modes](references/scene-modes.md).

## 8. Natural language and translation

Users can write the entire request naturally, append prose after a skill invocation, or mix parameters and prose. The agent interprets these forms and calls the local normalizer with resolved English fields. The normalizer itself is not a language model and does not translate or infer camera/scene instructions from prose.

```text
Use $eva-foton to create two autonomous premium UGC cases for the audited object in 4K, vertical 9:16. Preserve all original inscriptions and avoid people.
```

For programmatic intake, `--instructions` preserves the exact request and `--language` records its language. When a translation is needed, the agent supplies `user_input.english_text`, protects quoted literals and paths, checks semantic equivalence, marks the translation reviewed, resolves the structured fields, and clears `semantic_review_required`. Supplying `--english-instructions` alone does not claim this review has occurred. A pending review blocks dependent generation.

Source product text is not part of the translation target: its language, accents, numbers, wording, symbol design, typography, and placement remain evidence requirements. English executor prompts quote these source literals unchanged, keep original logos and emblems 100% unaltered in design on their designated physical surfaces (`surface_scoped_mark`), and prohibit using recognizable marks to pull pretrained brand or edition geometry onto the object. Preserve the original user text separately rather than replacing it with the translation.

## 9. Precedence and invalid combinations

The generation backend is derived only from the current invocation's `--api` flag and overrides any backend value in configuration. Natural-language creative direction remains supported; it does not replace the backend flag. If the selected generator is unavailable or the API is unconfigured, report the blocker without switching providers. Backend choice is frozen with the run; resume an API run with `--api` again, or report the mismatch before further generation.

Apply configured defaults, then JSON configuration, then explicit command options. Natural language is equally explicit user direction: if it conflicts with an option or config in a way the latest instruction does not resolve, retain the conflict and clarify before dependent generation. Do not silently pick one meaning.

- Standard allows delivery changes and original free-form instructions awaiting semantic review; creative scene or camera settings require Advanced.
- Advanced supports studio, scene, UGC, and Lifestyle. Auto/custom strategies belong to scene/UGC/Lifestyle only.
- Custom plus auto, manual scene file plus auto, and `--cases` without auto are invalid.
- Studio plus environmental scene parameters is invalid.
- Unsupported options, unknown JSON fields, invalid types, nonpositive case counts, and unsupported delivery pairs are refused locally.
- Paths must remain under the authorized root and cannot use symbolic links/junctions. Configuration and scene files are input data, not executable commands.
- English operational instructions, a completed evidence-grounded autonomous plan when requested, and pre-generation evidence conformity are required before raster execution.
- The resolved contract and delivery settings are frozen once a run starts. Changes then require a new explicitly requested run.

## 10. What is validated in code vs. what is semantic AI direction

Creative options such as `--lighting`, `--style`, `--camera-*`, `--framing`, `--people`, `--action`, `--scene-type`, and `--scene-description` combine **deterministic Python checks** with **semantic AI interpretation and visual auditing**:

| Layer | What is checked deterministically (Python) | What is semantic (AI agent & visual audit) |
|---|---|---|
| Input & contract (`scripts/request_contract.py`) | Validates nonempty strings, rejects creative options when `standard` is forced, rejects environmental scene fields in `studio`, promotes omitted profile to `advanced` when creative flags are present, and validates JSON field types. | Translates instructions, resolves natural-language phrasing into English fields, detects semantic contradictions across prose and flags, and compiles `--lighting` and other direction fields into the six-block prompt (`LIGHTING`, `COMPOSITION`, `BACKGROUND`, etc.). |
| Pre-generation & freeze (`scripts/generate_image.py`, `scripts/evidence.py`) | Freezes the SHA-256 of `execution_request.json` inside `image_settings.json` so creative direction cannot silently drift mid-run; validates evidence links and six-block anti-prior/mark-preservation guards (`--prompt`). | Verifies that the authored scene or lighting brief does not contradict confirmed product evidence (e.g., operator orientation or supported states). |
| Output inspection (`scripts/audit_regions.py`, Pass 1 & Pass 2) | Compares isolated RGB mean or aligned pixels only under declared controlled conditions, or extracts deterministic 100% native-pixel crops (`--extract-crops`). Does **not** measure light direction, photographic style, or scene mood. | Opens the generated image in **Pass 1** and **Pass 2** to visually judge whether the rendered lighting, framing, style, and scene match the requested creative direction and product evidence. |

### Adaptive material direction

After approved description reconciliation, material-aware direction is selected once: during case authorship for auto modes as described above, or during prompt composition for standard/Advanced studio and custom requests. The [art-direction library](references/art-direction.md#adaptive-material-optical-and-photographic-intelligence) guides only useful compatible choices, including no additional technique. Auto prompts compile the selected case's saved decisions; other modes resolve one direction within their existing brief. Reuse approved material records, preserve unknowns, and retain evidence once in OBJECT and limitations once in RESTRICTIONS. No repeated extraction, extra model call/audit cycle, new flag, or user-facing standard-studio creative control is introduced.

Adaptive material direction applies strictly to lighting, camera, and evidence-backed materials. It does not rewrite scene descriptions, backgrounds, style, people, or action. Standard and Advanced studio keep a neutral background without scenery, props, or people, including when the source photographs show an environment. This combines semantic interpretation with two-pass visual auditing; it is not a Python material classifier or renderer control. Never invent IOR, physical roughness values, thickness, composition, aperture, or ISO. PBR, Ray Tracing, and AgX terminology alone does not prove those algorithms were used. Preserve contracts, reservations, v00-v03, frozen evidence/settings, and prompt traceability.

## 11. Editable templates and local normalization

Start from [Advanced studio](examples/advanced-studio.json), [Advanced UGC custom](examples/advanced-ugc.json), [autonomous UGC](examples/autonomous-ugc.json), or [Advanced Lifestyle](examples/advanced-lifestyle.json). Fill only desired optional controls. Unknown product details remain unknown; null creative fields do not add explicit instructions. Configurations are partial or complete English contracts. See [execution contract](references/execution-contract.md) for every normalized field and AI responsibilities.

The following are terminal helper commands, not skill invocations:

```text
python scripts/request_contract.py
python scripts/request_contract.py studio --api --res 4K --ratio 3:2
python scripts/request_contract.py advanced studio --config examples/advanced-studio.json
python scripts/request_contract.py advanced ugc auto --api --res 4K --ratio 9:16 --cases 3
python scripts/request_contract.py advanced ugc custom --root AUTHORIZED_SKU --scene scene.json
```

The helper prints JSON and makes no writes or API calls. The agent saves the resolved result as `SKU/sys/RUN/execution_request.json` using the run's exclusive ownership and atomic-write rules. Requests may need semantic review or an authored auto plan after normalization; they are not automatically ready for generation.

## 12. Optional Gemini API configuration

Native generation requires neither `INSTALL.cmd` nor a key. For explicitly requested Gemini API use, run `INSTALL.cmd` in Windows or `python scripts/install.py` in an interactive terminal. The installer reads the key privately and stores it outside the skill, protected by Windows DPAPI or Unix file mode 0600. Never put the key in chat, arguments, examples, or package files. Configuration makes no paid test call and does not itself authorize generation.

```text
python scripts/install.py --resolution 4K --aspect-ratio 3:2
python scripts/install.py --destination SKILL_DIRECTORY/eva-foton
python scripts/install.py --configure
python scripts/generate_image.py --check
```

The terminal commands above are setup alternatives and diagnostics, not a sequence users must run after installation. Once the key is configured, supply the product inputs and use a skill invocation in your assistant or IDE:

```text
$eva-foton --api
$eva-foton studio --api --res 4K --ratio 3:2
$eva-foton advanced studio --api --res 4K --ratio 1:1 --lighting "Soft directional studio light"
$eva-foton advanced scene custom --api --scene "scene.json" --res 4K --ratio 16:9
$eva-foton advanced scene auto --api --cases 2 --res 4K --ratio 3:2
$eva-foton advanced ugc custom --api --scene "scene.json" --res 4K --ratio 9:16
$eva-foton advanced ugc auto --api --cases 3 --res 4K --ratio 9:16
$eva-foton advanced lifestyle custom --api --scene "scene.json" --res 4K --ratio 3:2
$eva-foton advanced lifestyle auto --api --cases 2 --res 4K --ratio 9:16
```

`--api` is sufficient authorization for the configured API and reference uploads for that request; no additional authorization phrase is needed. The agent prepares and runs the internal commands automatically. For native generation, omit `--api` and use `--res 1K`; a saved key never enables the API automatically. `--check` confirms saved configuration presence, not API access or successful 4K generation. Follow [Gemini API](references/gemini-api.md); both backends use the same product evidence, actual output measurements, and audits.

## Gemini image-model selection

```text
$eva-foton studio --api
$eva-foton advanced scene custom --api --nano3 --scene "scene.json" --res 8K --ratio 2:3
$eva-foton advanced scene custom --api --nano2.1 --scene "scene.json" --res 4K --ratio 2:3
$eva-foton studio --api --model gemini-3-pro-image --res 4K
```

With `--api`, automatic selection is `--nano3`. Execution JSON can set `generation_model`; one explicit model option overrides it. Without `--api`, a saved model is cleared to null and explicit model flags are refused. Model choice does not select Advanced. The public `references/gemini-models.json` defines shorthand flags and known resolutions; `--model` accepts direct current/future IDs without a Python allowlist. The selected full ID is sent, recorded, and frozen. Unknown IDs are not a compatibility or account-access guarantee; failures never switch models. Keep the same model/contract on resume. Full details and official sources: [Gemini model selection](references/gemini-model-selection.md).

## OpenAI Image API

`--openai` selects and authorizes the configured OpenAI Image API with the user's own OpenAI key, for the same command families as `--api`; the two flags are mutually exclusive. Configure the key once with `python scripts/install.py --configure --provider openai` and check it with `python scripts/generate_image.py --check --provider openai`.

```text
$eva-foton studio --openai --res 2K --ratio 3:2
$eva-foton advanced scene custom --openai --gpt2.5-sunburst --scene "scene.json" --res 4K --ratio 16:9
$eva-foton advanced ugc auto --openai --gpt2.6-flare --cases 2 --res 4K --ratio 9:16
```

The automatic model is `gpt-image-2.6-sunburst`. OpenAI accepts 1K, 2K, and 4K with the five ratios and no 8K; the exact pixel sizes are listed in [OpenAI API](references/openai-api.md#delivery). Evidence, freeze, reservation, both audit passes, and v00-v03 are unchanged.

## 13. Resume, auditing, and delivery

Every generation writes a separate `ITEM_vNN.md` audit next to its PNG in `SKU/img/RUN/`, listing generated filenames, the command description, complete resolved configuration (including custom scene settings), backend/model, timestamps, measured dimensions, requested resolution/ratio, and final image SHA-256. PNGs embed `EVA Foton - Evidence Algorithm` copyright and the same configuration in UTF-8 iTXt metadata before hash measurement and visual auditing; pixels and existing provider metadata are preserved. PNGs also carry EXIF and XMP. Because Windows Explorer documents title, author, and copyright properties for JPEG and TIFF but not for PNG, each PNG receives an `ITEM_vNN.jpg` copy with title, subject, tags, comments, authors, date, program, and copyright: right-click it, then **Properties > Details**. The copy needs Pillow; without it the generation finishes normally and the audit records the reason. The PNG remains the audited original. The native agent runs `scripts/generation_artifacts.py` on the file returned by the tool, in PNG, JPEG, or WEBP; API finalization is automatic. This provenance does not grant visual approval or invent DPI/physical camera data. See [generation artifacts](references/output-contract.md#per-generation-markdown-and-embedded-metadata).

To resume, identify SKU/RUN and ask to continue. Preserve inventory hashes, English contracts, model, delivery parameters, approved selections, exclusive ownership, and cumulative attempt history. Reconcile existing unaudited images and unknown operations before new calls. Never regenerate approved items or produce v04. The workflow preserves source bytes, descriptions per original, one nonredundant global truth, traceable criteria, pre-generation description conformity, six-block prompts, reservations, visual audits, measured outputs, and incremental reporting.

```text
python scripts/evidence.py --root AUTHORIZED_ROOT --sku SKU --run RUN
python scripts/evidence.py --root AUTHORIZED_ROOT --sku SKU --run RUN --prompt sys/RUN/prompts/studio_001_v00.txt
python scripts/audit_regions.py --root AUTHORIZED_SKU --extract-crops sys/RUN/requests/isolated_crops.json
python scripts/benchmark.py --self-test
```

The optional Pillow benchmark checks controlled synthetic defects; it does not establish real-photo generation quality. Full-resolution region auditing (separating `exact_mark_fidelity` unaltered logo checks from `mark_isolated_structure` topological sub-assembly checks when recognizable marks exist) and the existing propagation of geometry, pieces, counts, textures, text, and graphics remain required in every mode. See [output contract](references/output-contract.md), [verifiable audit](references/verifiable-audit.md), and [cross-view consistency](references/cross-view-consistency.md).
