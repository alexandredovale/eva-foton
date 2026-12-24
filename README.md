# EVA Foton: Algorithmic Evidence for Images

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25129443.svg)](https://doi.org/10.5281/zenodo.25129443)

**Version:** 3.0.1. **License:** [Apache 2.0](LICENSE). **Ecosystem:** [EVA: Evidence Algorithm](https://github.com/alexandredovale/eva).

EVA Foton is a white-label application and skill for extracting, reconciling, and auditing product evidence across original photographs. Photographs define the object; the generator creates pixels under an evidence-driven workflow. The operational skill has no fixed product brand, model, or category. An authorized documentation sample is included separately; no credentials are embedded.

**See the workflow before installing: original photographs and two audited custom scenes.**

<table>
  <tr><th>Original photograph</th><th>Scene 001 / v00</th><th>Scene 002 / v00</th></tr>
  <tr>
    <td width="25%" align="center"><a href="docs/showcase/case-001/README.md"><img src="docs/showcase/case-001/DEMO_001/original_001.jpeg" alt="One of the five supplied original photographs" width="180"></a></td>
    <td width="37%" align="center"><a href="docs/showcase/case-001/README.md"><img src="docs/showcase/case-001/DEMO_001/img/run_002/scene_001_v00.jpg" alt="Selected custom scene on an architectural stone stage" width="265"></a></td>
    <td width="38%" align="center"><a href="docs/showcase/case-001/README.md"><img src="docs/showcase/case-001/DEMO_001/img/run_002/scene_002_v00.jpg" alt="Selected custom scene on a desk stand with cable exiting the microphone-side earcup" width="265"></a></td>
  </tr>
</table>

Five originals. Two scenes selected on their first attempt (`v00`). Display JPEGs: **6656 × 9984 pixels**. The custom brief also requests cosmetic restoration of worn padding. [Read the complete case and inspect its evidence](docs/showcase/case-001/README.md), including all prompts, `surface_scoped_mark` attributes, 100%-crop audits, measured files, and limitations. This single case is not a general success rate.

## Automatic standard operation

**Recommended quality:** For the expected EVA Foton quality, prefer **2K or higher using your API key** (`--api` for Gemini or `--openai` for OpenAI). The default remains **1K** for direct native generation in Antigravity/Codex, where an image tool is available. Example: `$eva-foton studio --api --res 2K --ratio 3:2`. This recommendation does not automatically enable API calls or change an explicit request.

Invoke `$eva-foton` with the product directory or original photographs. Standard studio processing runs automatically, without a mode selection, JSON configuration, installer, or API key. Its explicit equivalent is:

```text
$eva-foton studio --res 1K --ratio 3:2
```

Without `--api` or `--openai`, use the environment's native image generator, even when an API key is saved. For the optional [Gemini API path](references/gemini-api.md), configure the key once with `INSTALL.cmd` or `scripts/install.py`, then invoke:

```text
$eva-foton studio --api --res 4K --ratio 3:2
```

`--api` selects and authorizes the configured Gemini API for that request; no additional authorization phrase or manual execution commands are needed. It works with standard and all Advanced modes, including auto/custom strategies. The initial delivery defaults are 1K and 3:2; explicit execution requests take precedence. Saved API preferences do not replace the native default. Requested resolution is checked against the actual output bytes.

## Select the Gemini image model

`--api` automatically uses **`--nano3`**. Choose `--nano2.1`, another editable catalog flag, or `--model OFFICIAL_MODEL_ID` when needed:

```text
$eva-foton studio --api --nano3 --res 8K --ratio 2:3
$eva-foton studio --api --nano2.1 --res 4K --ratio 2:3
$eva-foton studio --api --model gemini-3-pro-image --res 4K
```

The model is fixed for the run. Known unsupported combinations are refused; there is no model fallback or resolution downgrade. The [editable catalog and model guide](references/gemini-model-selection.md) describe official IDs, supported classes, and adding compatible future models without editing Python. Model options require `--api` and work in standard and every Advanced mode.

## OpenAI Image API

`--openai` selects and authorizes the configured OpenAI Image API with your own OpenAI key, as a separate alternative to `--api`. Configure the key once with `python scripts/install.py --configure --provider openai`; it is stored apart from the Gemini key. The automatic model is `gpt-image-2.6-sunburst`; `--gpt2.6-flare`, `--gpt2.5-sunburst`, `--gpt2.5-flare`, or `--model OFFICIAL_MODEL_ID` choose another:

```text
$eva-foton studio --openai --res 2K --ratio 3:2
$eva-foton advanced ugc auto --openai --gpt2.6-flare --cases 2 --res 4K --ratio 9:16
```

OpenAI offers 1K, 2K, and 4K with exact pixel sizes, and no 8K. The same evidence, reservation, audit, and v00-v03 rules apply. See [OpenAI API](references/openai-api.md).

## Advanced execution

One skill accepts structured options, editable JSON, natural language, or a mixture:

```text
$eva-foton advanced studio --api --res 4K --ratio 1:1 --lighting "Soft directional studio light"
$eva-foton advanced ugc custom --config "request.json" --ratio 9:16
$eva-foton advanced ugc auto --api --res 4K --ratio 9:16 --cases 3
```

`studio` preserves studio presentation. `scene` places the product in an environment without people. `ugc` supports natural, spontaneous UGC language with premium advertising execution; `lifestyle` shows human use or interaction with professional production. For scene, UGC, and Lifestyle modes, `custom` follows user direction and `auto` delegates creative scene planning to the AI using audited product evidence. The AI then executes the requested cases within the authorized generation scope. Automatic scene planning does not invent product attributes, claims, capabilities, or testimonials.

Supported resolution classes are `1K`, `2K`, `4K`, `8K`; supported adapter ratios are `1:1`, `3:2`, `2:3`, `16:9`, `9:16`. Scene descriptions do not require delivery dimensions. See [HOW_TO_USE.md](HOW_TO_USE.md) for all supported command families, options, delivery combinations, and conflict rules; see the [execution contract](references/execution-contract.md) for the normalized schema.

Custom scene files are used directly, preserving the original bytes, path, and creative decisions under the direction-input hash freeze. Materials, lighting, and camera guidance operate within the supplied brief. See [custom scene file direction](references/execution-contract.md#custom-scene-file-direction).

## Multilingual users; unchanged product inscriptions

The skill understands requests in the user's language and preserves their original wording. Before execution, the agent prepares and reviews an equivalent English operational layer. This translation applies to instructions, never to product inscriptions: labels, scales, logos, warnings, and other source text retain their original language, spelling, exact graphic design, artwork, and placement unaltered, while recognizable brand logos or wordmarks remain strictly confined to their designated physical surfaces so pretrained brand/edition priors never alter the photographed object's structural geometry. A request in Portuguese or Spanish can therefore drive an English operational prompt while the photographed product's text and emblems remain exactly as evidenced.

## Evidence pipeline

```text
Original photographs and measured hashes
  -> individual source descriptions (pure topology, no inferred brand/edition class nouns)
  -> product_truth.json with traceable shared attributes and surface_scoped_mark anchors
  -> description_audit.json and descriptions_conform=true
  -> adaptive surface/material analysis and contextual optical/lighting selection
  -> cross-view detail references, six-block prompt, and anti-prior / exact-logo check
  -> reserved native generation, or a visual-first Gemini or OpenAI API call
  -> two-pass visual audit (exact_mark_fidelity + mark_isolated_structure 100% crops)
  -> incremental manifest selection and REPORT.md
```

Keep counts per set and every visible instance, geometry, articulations, materials, textures, inscriptions, symbols, and graphics. Every original logo, emblem, and inscription remains 100% unaltered in design on its designated surface while strictly decoupled from pretrained brand or historical-edition priors across the object's structural sub-assemblies (`prior_variant_drift` blocks approval). A clearer close-up can define content and artwork on a corresponding visible surface in a wider view. Reference roles and actual attachment order are explicit; the target view retains perspective, placement, occlusion, and movable state. See [cross-view consistency](references/cross-view-consistency.md).

Every output requires visual inspection. v00 permits up to three corrections, v01-v03, with complete history. Reservations and errors consume attempts. Valid JSON, a high-resolution label, matching hashes, or a convincing preview do not independently establish product fidelity.

Adaptive material guidance selects compatible lighting and camera directions from evidence-backed surface observations after evidence approval and before prompt composition. It distinguishes confirmed material identity from observed appearance and unknown properties, selecting only useful compatible light/camera directions—including none when appropriate—without changing backgrounds, scenes, or style. Standard and Advanced studio retain neutral backgrounds without scenery, props, or people. Rendering terms guide appearance; they do not prove a particular engine or simulation ran. See [art direction](references/art-direction.md#adaptive-material-optical-and-photographic-intelligence).

## Documented white-label case

The [Case 001 showcase](docs/showcase/case-001/README.md) contains five original photographs, two custom scene briefs, two `v00` JPEG results, and a normalized snapshot of every textual run artifact from `run_002`. Both `scene_001_v00` and `scene_002_v00` were approved on their first attempt after Pass 1 overview and Pass 2 100%-crop inspection (`exact_mark_fidelity` + `mark_isolated_structure`). Heavy native PNGs and PNG crops remain outside the distribution. Public identifiers are neutral, local paths/session IDs are normalized, and provider operation IDs are removed. Demonstration images never become default evidence for other products.

## Generation audit and image metadata

Every generation writes a separate `ITEM_vNN.md` audit next to its PNG in `SKU/img/RUN/`, listing generated filenames, the command description, complete resolved configuration (including custom scene settings), backend/model, timestamps, measured dimensions, requested resolution/ratio, and final image SHA-256. PNGs embed `EVA Foton - Evidence Algorithm` copyright and the same configuration in UTF-8 iTXt metadata before hash measurement and visual auditing; pixels and existing provider metadata are preserved. PNGs also carry EXIF and XMP. Because Windows Explorer documents title, author, and copyright properties for JPEG and TIFF but not for PNG, each PNG receives an `ITEM_vNN.jpg` copy with title, subject, tags, comments, authors, date, program, and copyright: right-click it, then **Properties > Details**. The copy needs Pillow; without it the generation finishes normally and the audit records the reason. The PNG remains the audited original. The native agent runs `scripts/generation_artifacts.py` on the file returned by the tool, in PNG, JPEG, or WEBP; API finalization is automatic. This provenance does not grant visual approval or invent DPI/physical camera data. See [generation artifacts](references/output-contract.md#per-generation-markdown-and-embedded-metadata).

## Package and verification

- [SKILL.md](SKILL.md): complete skill instructions and automatic standard routing.
- [HOW_TO_USE.md](HOW_TO_USE.md): command combinations and option reference.
- [Execution contract](references/execution-contract.md): Advanced, translation, and autonomous planning.
- [Fidelity JSON](references/fidelity-json.md), [art direction](references/art-direction.md), [output contract](references/output-contract.md), and [verifiable audit](references/verifiable-audit.md): evidence, generation, auditing, and resume requirements.
- `scripts/request_contract.py`: local parameter normalization; no AI translation, scene authorship, or generation calls.
- `scripts/inspect_files.py`, `scripts/evidence.py`: read-only inventory/integrity, surface-scoped mark/prompt anti-prior validation, and evidence validation using Python 3.11+ standard library.
- `scripts/generate_image.py`, `scripts/configuration.py`, `scripts/install.py`: optional Gemini API integration (anchoring reference pixels before prompt text), optional OpenAI Image API integration, and protected personal configuration.
- `scripts/audit_regions.py`, `scripts/benchmark.py`: optional Pillow region comparisons, atomic 100% native-pixel isolated crop extraction under `sys/RUN/`, and seven-case synthetic checks. No automatic dependency installation, OCR, or C2PA.
- `examples/`: English Advanced request templates. Their null creative fields are intentionally editable.
- [Documented showcase](docs/showcase/case-001/README.md): authorized original/result JPEGs, complete normalized run records, independent file checks, and the correction history; documentation only, not a resumable run.

Maintainer regression checks are run locally with isolated directories, mocked calls, and no personal credentials or external APIs; their test directory is excluded from the published version. The user-facing synthetic comparator benchmark does not measure performance on real photographs. The evaluation reference describes real-photo cases, repeated blinded audits, coverage, false positives/negatives, and agreement.

The canonical package, public contracts, filenames, and operational documentation are English; Brazilian Portuguese reading editions [README.pt-BR.md](README.pt-BR.md) and [HOW_TO_USE.pt-BR.md](HOW_TO_USE.pt-BR.md) mirror README and HOW_TO_USE while preserving executable commands. Product literals and original multilingual user inputs remain unchanged as evidence.

## Costs, results, and responsibility

- **API costs:** the costs of a Gemini or OpenAI API key are the user's responsibility. Google or OpenAI bills them to the account of the key used; follow the spending in your API key dashboard.
- **More than one image per run:** EVA Foton can generate more than one image during a run. Each planned image receives a first version, `v00`, and can receive up to three corrections, `v01` to `v03`. Each attempt is a generation and can be charged, including an attempt that ends in an error.
- **Possible mistakes:** EVA Foton is artificial intelligence and can make mistakes. Check every generated image in the project folder before using it.
- **Sizes with the native generator:** without `--api` or `--openai`, only 1K is assured. Before asking for 2K, 4K, or 8K with the native generator, check that the native generator of Antigravity or Codex creates that size with its own provider; that choice is the user's responsibility. The delivered size is measured and recorded.
- **Corrections to the object must be explicit:** the skill follows the original photographs. A correction to the object happens only when the request asks for it before the command is made. Example: if the original photographs show headphones with a torn ear cushion, write in the scene direction, or in the request text of `--config`, that the ear cushion must appear intact and repaired. Without that explicit request, the model has no instruction to deliver this correction.

## Privacy and use of AI

- **Photos and images:** they stay in your project folder. The skill has no sign-up and does not collect usage data.
- **Antigravity or Codex:** the agent that runs the skill reads the photos in the folder to create the images. The use of this data follows the rules of each one.
- **Gemini API:** with `--api`, the reference photos and the request are also sent to Google. **OpenAI API:** with `--openai`, they are sent to OpenAI. Without either flag, the skill's scripts send nothing.
- **API keys:** they are stored outside the skill, in `~/.config/eva-foton/settings.json` (Gemini) and `~/.config/eva-foton/openai-settings.json` (OpenAI). On Windows they are encrypted for your user (DPAPI); on other systems the files are readable only by their owner but are not encrypted. To remove a key, delete its file. To cancel it at the provider as well, delete it in Google AI Studio or in the OpenAI API dashboard.
- **Metadata:** the created images carry the command and the options used, including the text you wrote for the scene. Keep this in mind when sharing.

This software was developed with the aid of artificial intelligence and was supervised by the author at every layer. Artificial intelligence can make mistakes. Follow the procedures and check the results after each generation of images in the projects folder, token consumption and the spending shown in your API key dashboard. More accurate results come from source images with 2K resolution or higher, with good definition and fewer compression artifacts.

## License

Distributed under the [Apache License 2.0](LICENSE). Copyright (c) 2026 Alexandre do Vale Brostel. See [NOTICE](NOTICE). Citation metadata is provided in [CITATION.cff](CITATION.cff).
