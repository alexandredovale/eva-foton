# Changelog

All notable changes to EVA Foton are documented here.

## [3.0.1] - 2026-12-24

### Added
- README and HOW_TO_USE, in English and Portuguese: "Costs, results, and responsibility". API key costs are the user's responsibility; a run can generate more than one image (`v00` plus up to three corrections, each one a generation that can be charged); EVA Foton can make mistakes.
- The same section states that only 1K is assured with the native generator. 2K, 4K, and 8K remain available without `--api` or `--openai`, and checking whether Antigravity or Codex creates that size natively is the user's responsibility.
- Corrections to the object must be explicit in the request before the command is made, with an example: headphones photographed with a torn ear cushion are delivered with a repaired cushion only when the request asks for it.
- `SKILL.md`: the pre-generation notice also tells the user, when native generation is requested at 2K, 4K, or 8K, that only 1K is assured natively.

### Unchanged
- Scripts (only the version number changed), contracts, Gemini and OpenAI behavior, models, and delivery tables are as in 3.0.0. Native 2K, 4K, and 8K requests are still accepted.

## [3.0.0] - 2026-12-24

### Added
- OpenAI Image API as a second, optional API provider. `--openai` selects and authorizes it for the current request, as `--api` does for Gemini; the two flags are mutually exclusive. The backend is `openai_api`.
- OpenAI model catalog `references/openai-models.json` with `--gpt2.6-sunburst` (automatic, `gpt-image-2.6-sunburst`), `--gpt2.6-flare`, `--gpt2.5-sunburst` and `--gpt2.5-flare`, checked against the official documentation on 2026-12-24. A cataloged model of one provider is refused with the other.
- OpenAI delivery table: 1K, 2K and 4K with exact pixel sizes inside the provider limits (edges multiple of 16, at most 3840 pixels, at most 8,294,400 pixels). There is no OpenAI 8K.
- `scripts/generate_image.py` sends one synchronous request to `/v1/images/edits` with the references as data URLs, the exact size and PNG output; no polling and no second call. Evidence, ownership, reservation, metadata, audits and v00-v03 are unchanged.
- Separate personal key file `~/.config/eva-foton/openai-settings.json`, protected like the Gemini key. `scripts/install.py --configure --provider openai` and `scripts/generate_image.py --check --provider openai`.
- `references/openai-api.md`.

### Unchanged
- `--api`, Gemini models, the Gemini key file and native generation behave as in 2.0.6. A Gemini key saved by 2.0.6 keeps working.

## [2.0.6] - 2026-12-24

### Fixed
- Native generations returned as JPEG or WEBP are now finalized. Version 2.0.5 accepted only PNG, so an Antigravity result, which is a JPEG, could not receive metadata. The received bytes are preserved in `sys/RUN/returns` and decoded once into the PNG deliverable; the JPEG copy with the file properties follows as before. Requires Pillow for these formats.
- The Gemini API adapter converts another returned format in the same way instead of ending a paid attempt without an image.

### Added
- `scripts/generation_artifacts.py --received FILE --sku SKU --run RUN --item ITEM` finishes one native image without a raster request, for agents that skip the reservation steps. The record states that evidence was not recorded; nothing is approved. The local folder is removed from the embedded command.
- `SKILL.md` opens with the mandatory finishing command and forbids copying the raw file into `img/RUN`.
- README: "Privacy and use of AI" explains what stays on the computer, what is sent and by whom, how the key is stored and removed, and the author's notice on the use of artificial intelligence.

### Changed
- File property fields: the title is `EVA Foton - ITEM_vNN`, without the project folder name; the subject is only the profile, mode, and strategy, such as `standard studio`; the single tag is `EVA Algorithm`; and the copyright reads `Copyright (c) 2026 EVA Foton - Evidence Algorithm`. Comments, authors, program, and date are unchanged. Finished images keep their metadata.

## [2.0.5] - 2026-12-24

### Added
- `img/RUN/ITEM_vNN.jpg` copy beside each finalized PNG, with title, subject, tags, comments, authors, date, program, and copyright in EXIF (including the Windows `XP*` fields) and XMP, for **Properties > Details** in Windows Explorer. It requires optional Pillow; without it the generation completes and the reason is recorded in `metadata_copy` and the Markdown audit. The PNG remains the only audited and selected deliverable.
- EXIF (`eXIf`) and XMP in the PNG itself, added before the pixel data only when the provider supplied none. Pixel data and existing chunks stay byte-identical. No camera, lens, exposure, or DPI is claimed.

### Changed
- The local finalization helper also creates a missing copy for an already finalized attempt, without changing the PNG or spending an attempt.

### Validation
- 9 offline tests pass: pixel and original-chunk preservation in four color modes, provider EXIF preservation, EXIF/XMP fields, long settings referenced instead of cut, credential redaction, missing Pillow, refusal to replace another JPEG, native finalization and repair, and a simulated API generation with a single call. No live generation was made, and Windows Explorer itself was not run.

## [2.0.4] - 2026-12-23

### Added
- Per-attempt `img/RUN/ITEM_vNN.md` generation audits listing generated filenames, command description, complete resolved execution and custom scene configuration, selected auto case, backend/model, actual recorded parameters, timestamps, measured delivery, reference/prompt/contract hashes, and the final image SHA-256. API failures retain an audit without claiming a confirmed image. Each correction keeps a separate record.
- Embedded `EVA Foton - Evidence Algorithm` copyright/creator/software metadata and complete generation configuration in PNG UTF-8 iTXt, including measured dimensions and requested resolution/ratio. Preserve pixel data and existing provider chunks without image re-encoding; compute final hashes after inserting metadata and before visual auditing. No dependency added.
- Local `scripts/generation_artifacts.py` finalization for native generations and idempotent Markdown repair for finalized native/API outputs. Preserve orchestration ownership, exclusive raster locks, frozen settings, reservation hashes, final image integrity, and separate visual approval. Interrupted report writes remain repairable without a new raster call or image rewrite.
- User-facing recommendation, including a pre-generation notice in the skill and bilingual guides: prefer **2K or higher using an API key and `--api`** for the expected EVA Foton quality. The notice does not block native 1K or silently activate API access.

### Changed
- Set the built-in default to **1K / 3:2** for direct native Antigravity/Codex use, updating normalization, configuration/installer defaults, native JSON templates, and operational documentation. Explicit delivery choices remain supported; saved API preferences do not replace the native default.
- Integrate metadata and Markdown finalization into the API adapter before final image hashing; block further raster work while a generation Markdown is missing or pending. Preserve the existing evidence gates, exact-mark guards, selected backend/model, exclusive reservations, unknown-outcome handling, two visual passes, and v00-v03 budget.
- Align release and citation metadata. Prepare distribution exclusively from the installer file list plus root Git text settings; exclude `sales/`, deleted `chat/`, Git internals, local work, tests, caches, credentials, and other unlisted paths. Historical showcase files remain unchanged.

### Fixed
- Final review restores received-image preservation when CRC/metadata finalization fails: retain the unchanged PNG under `sys/RUN/returns/`, record its path/hash, consume the existing reservation, and keep reconciliation mandatory without a new generation call.

### Validation
- 22 offline regression tests pass, covering native CLI execution, API calls with simulated responses, 2K custom configuration, complete Unicode/long scene metadata, PNG decoding/pixel and original-chunk preservation, final hashes, interrupted Markdown repair, cumulative v01 correction history, missing-report gates, ownership/concurrent locks, frozen direction/settings, delivery rejection, malformed PNG refusal/preservation, credential-shaped field redaction, installer defaults, and explicit package contents.
- Differential review against release `2721429` (2.0.3): 50 files remain byte-identical, 20 change, and one helper is added. Evidence/region auditing, extraction/material/cross-view guidance, and model catalogs remain byte-identical. All 51 explicit request/conflict comparisons agree; three API scenarios send identical payloads and preserve decoded pixels/legacy attempt fields apart from the expected final image hash. Ten pre-call blocking scenarios agree in both versions, and all 48 visual-approval flag/result/evidence combinations retain both mandatory passes. Skill workflow steps 1-7 and 9-11 are identical; step 8 adds local artifact finalization.
- All 65 catalog delivery combinations validate. All Python scripts parse; the existing seven-case synthetic comparator passes with no false positives or false negatives. The 33 file entries in the historical showcase checksum manifest retain their measured bytes and SHA-256.
- No live generation/API calls, personal configuration reads, or external environment changes. These checks verify local behavior and interoperability, not real-photo output quality or current provider/account availability.

## [2.0.3] - 2026-12-18

### Added
- Post-reconciliation lighting, camera, and material guidance by surface (`references/art-direction.md`, `references/fidelity-json.md`), distinguishing confirmed material identity, observed appearance (gloss, apparent roughness, grain, brushing direction, reflection sharpness, transparency, translucency), and unknown physical properties within the existing `evidence_version=1` schema, without inventing numeric IOR, calibrated roughness, thickness, chemical composition, focal length, aperture, or ISO.
- A contextual material/light/camera reference library (Lighting, Reflection/Refraction/Optics, Materials/Surfaces, and Camera/Photography), conditional surface-decision table, two-pass material audit guidance, and executive interpretation prompt in `references/art-direction.md`, integrated into the existing six-block prompt (`SURFACE_MATERIAL_EVIDENCE` in `OBJECT`, single `RESOLVED_LIGHTING_BY_SURFACE` in `LIGHTING`, material unknowns/prohibitions in `RESTRICTIONS`) without weakening original-reference, exact-mark, geometry, or audit requirements. Different surfaces on the same product receive independent treatment (avoiding brushed-to-chrome or matte-to-gloss conversions), and selection may add no technique when none offers a justified benefit. The refinement cannot re-author scene/background/style or add scenery, props, or people to studio outputs.

### Changed
- Refine source extraction/reconciliation guidance (`references/fidelity-json.md`) and bilingual user documentation (`README.md`, `README.pt-BR.md`, `HOW_TO_USE.md`, `HOW_TO_USE.pt-BR.md`) for evidence-grounded light/material decisions. Preserve unknown physical parameters and treat renderer terminology (`PBR`, `HDRI`, `Fresnel`) strictly as semantic guidance unless actual controls/execution are verifiably exposed.
- Enforce studio neutral-background protection (`SKILL.md`, `references/art-direction.md`): standard and Advanced studio strictly retain neutral backgrounds without scenery, props, or people, treating surroundings visible in original capture photographs (store displays, rooms, outdoor backgrounds, photographer/phone reflections) strictly as capture context to be excluded rather than authorized backgrounds, while preserving the surface's own reflection behavior.
- Operational review and deterministic ordering (`SKILL.md`, `references/output-contract.md`): order `inventory.json` and complete `manifest.json` preparation before `scripts/evidence.py` validation, and atomic final prompt saving before `scripts/evidence.py --prompt` validation; reuse reconciled material records without opening another extraction/audit cycle; resolve one coherent `LIGHTING` direction within the explicit brief; record material evidence once in `OBJECT` and limitations once in `RESTRICTIONS`; clarify single-executor reservation ownership (`scripts/generate_image.py` alone creates `attempts/ITEM_vNN.json` under `raster-api.lock` in `--api` mode, while the orchestrating agent reserves only in `native` mode, preventing duplicate pre-reservations); retain reserved prompts and frozen direction unchanged on resume.
- Auto-specific pre-freeze integration (`references/execution-contract.md`, `references/scene-modes.md`): in `scene auto`, `ugc auto`, and `lifestyle auto`, author material-aware `direction.lighting`, source-supported `direction.camera`, and material `direction.visual_restrictions` inside each existing `autonomous_scene.plan` case after evidence reconciliation and before saving the ready contract/start-of-run `image_settings.json` freeze. Retain scene/style/people/action from existing authorized mode/brief planning, inherit shared user constraints, keep unsupported optional camera values `null`, and compile the case selected by `scene_case_id` directly into the six-block prompt without reselection or default softbox overlays. Existing JSON examples and runtime validators remain intact.
- Direct custom scene consumption (`SKILL.md`, `references/execution-contract.md`, `references/output-contract.md`, `references/scene-modes.md`): read and compile supplied custom `scene_file` JSONs directly into the operational English prompt without intermediate descriptive rewriting or adapted working copies, preserving original bytes, path, cases, camera, style, framing, and explicit constraints under the existing `direction_input_hashes` freeze.
- Align package and citation version metadata (`SKILL.md`, `CITATION.cff`, `scripts/configuration.py`) and present all operational/README documentation directly in the current state without version-history prose outside `CHANGELOG.md`. Repository comparison against the `2.0.2` baseline (`70` tracked repository files; `68` installer `FILES`): `54` files remain 100% byte-identical by SHA-256 (including `scripts/generate_image.py`, `scripts/evidence.py`, `scripts/audit_regions.py`, `scripts/request_contract.py`, `scripts/inspect_files.py`, `scripts/benchmark.py`, `scripts/install.py`, model catalogs, JSON examples, and all `34` `Case 001` showcase files) and `16` files were updated (`configuration.py` differs solely in `VERSION = "2.0.3"`, and `.gitignore` ignores root `/*.zip` archives). No JSON contract/schema, generation logic, dependency, backend/model, delivery, authorization, `surface_scoped_mark`/`prior_variant_drift` guard, attempt budget (`v00`–`v03`), or approval-rule changes. Clean distribution archives include only the `70` tracked repository files and exclude local untracked/git directories (`.git/`, `work/`, `scripts/__pycache__/`).

### Removed
- Withdraw the experimental descriptive adaptation of custom scene files (`custom_scene.py`, `custom-scene.md`, working-copy bundle/audit requirement, and API adaptation guard) following unsatisfactory user-reported generation results; use the original selected custom JSON directly with the existing direction-input hashes and freeze. Preserve materials, lighting, camera guidance, auto case population, and all original fidelity/audit requirements. Historical test/run artifacts remain untouched.
- Exclude the separate rendering/image-management library (`AgX`, `Filmic Color Response`, `Path Tracing` recipes) and adaptive scene/style rewriting from the 2.0.3 refinement; keep only lighting, camera, and evidence-backed materials.

### Observed limitation
- The user reports degraded or simulated product text in generated images despite sufficient legibility in the original photographs, motivating withdrawal of descriptive custom adaptation. This violates literal inscription fidelity; no image-level re-audit or controlled causal comparison was performed in this local revision. Removing adaptation alone does not establish that inscription fidelity has been restored; full-resolution 100% native-pixel auditing (`exact_mark_fidelity` and `mark_isolated_structure`) remains mandatory.
- The user also reports studio outputs with environmental backgrounds despite the neutral studio default. Standard and Advanced studio explicitly retain neutral backgrounds without scenery, props, or people, regardless of source-photo surroundings. This revision records and constrains the reported failure; it does not establish visual recovery without new image inspection.

### Validation
- Offline comparison against the preserved 2.0.2 baseline (`55ae30205e8d00beec8fb02a2149004c9b14b08f`): `271` general regression assertions pass; all Python scripts parse (`py_compile`); generation and normalization bytes are unchanged, configuration differs only in the version constant, and installer functions are unchanged. Twelve valid/invalid CLI cases retain identical outcomes, seven CLI help paths work, and 65 catalog delivery combinations validate.
- All 34 historical showcase checksums/lengths match; existing evidence, both saved prompts, and documentary audit-readiness checks pass without modifying or generating showcase files. The existing seven-case synthetic comparator passes (`sensitivity: 1.0`, `fp: 0`, `fn: 0`).
- Six authored hypothetical prompt A/B pairs (glass, brushed metal with matte plastic, unknown material, no additional technique, explicit scene backlight, and natural-light UGC) retain six-block/mark guards and explicit unknowns. Revised prompts contain the selected lighting, material evidence, and source/material limitations once without a competing generic lighting recipe. These checks do not measure autonomous material inference, real-photo generation quality, or physical optical accuracy.
- Auto integration: `54` regression assertions across three modes and four authored synthetic cases pass native/API readiness validation with the existing schema; selected lighting is copied once to each prompt and inherited constraints/null camera values are retained. Real local history checks freeze the complete authored-plan hash and refuse subsequent light changes or unconfirmed attribute links before reservation. No credentials, raster calls, outputs, or attempt reservations are created by these tests.
- Visual A/B generation and acceptance remain pending. No external calls or personal configuration access were performed; the 2.0.2 showcase remains historical and is not evidence of a 2.0.3 improvement.

## [2.0.2] - 2026-12-17

### Added
- White-label surface-scoped mark isolation (`surface_scoped_mark`, `target_surface`, `preserve_exact_mark_design`) in `product_truth.json` and `mark_isolated_audit` in `original_NNN.json`, decoupling recognizable commercial logos, emblems, and wordmarks from pretrained brand or historical-edition priors while strictly prohibiting any alteration to original logo/emblem artwork.
- Pre-reservation six-block prompt anti-prior and mark-preservation validation (`validate_prompt_prior_guard`, exposed via `scripts/evidence.py --prompt` for native workflows and enforced automatically inside `scripts/generate_image.py` before API reservations when `surface_scoped_mark` attributes exist).
- Universal `prior_variant_drift` defect type in `FAILURE_TYPES` and structured `defect_details` validation in `audit_complete`, capturing structural regressions toward earlier or more common pretrained brand/category editions across any product domain.
- Deterministic 100-percent native-pixel crop-pair extraction (`scripts/audit_regions.py --extract-crops`) writing atomic PNG crops under `SKU/sys/RUN/` with `exact_mark_fidelity`, `mark_isolated_structure`, and `detail_region` roles so Pass 2 auditing verifies unchanged original logo designs separately from mark-isolated sub-assembly topology.

### Changed
- Place attached original reference images before the operational prompt text in the Gemini Interactions API multimodal input (`"input_ordering": "references_before_prompt"`), anchoring attention on observed reference pixels prior to surface-scoped text tokens.
- Refine `SKILL.md`, `references/fidelity-json.md`, `references/art-direction.md`, `references/cross-view-consistency.md`, `references/verifiable-audit.md`, `references/output-contract.md`, `references/gemini-api.md`, and bilingual guides (`README` and `HOW_TO_USE`) to forbid inferred commercial brand/edition class naming in structural descriptions, require surface-scoped emblem anchoring in six-block prompts, and separate unaltered logo checks from mark-isolated topological sub-assembly audits. These deterministic safeguards and auditing controls do not modify external provider weights or claim a universal first-attempt generation success rate.

### Validation
- Renewed `docs/showcase/case-001` (`run_002`) under the `2.0.2` protocol using `gemini-nano-banana-3` (`8K`, `2:3`, `references_before_prompt`), replacing the obsolete `run_001` snapshot: both `scene_001_v00` and `scene_002_v00` approved on first attempt after pure-topology extraction, `surface_scoped_mark` isolation, prompt validation (`evidence.py --prompt`), and 100%-crop auditing (`exact_mark_fidelity` + `mark_isolated_structure`).
- End-to-end white-label sandbox regression tests verified refusal of logo-altering prompts, required `target_surface` anchoring, visual-first API payload ordering, atomic 100-percent `exact_mark_fidelity` and `mark_isolated_structure` crop extraction, `prior_variant_drift` audit rejection, and zero category-specific vocabulary leaks across all 23 active code/documentation files.

## [2.0.1] - 2026-12-15

### Added
- Editable Gemini image-model selection: automatic `--nano3` with `--api`, catalog flags including `--nano2.1`, and direct `--model` IDs for compatible current/future models. Selected IDs are sent, recorded, and frozen per run; known model/resolution conflicts are refused without fallback.
- A visual original-to-result cover in both README editions, using supplied JPEG photographs and outputs without re-encoding or regenerating the product.
- A complete English/Brazilian Portuguese Case 001 study: five originals, two custom scene briefs, three recorded attempts, the rejected cable-placement result, and its selected correction.
- All 27 normalized text artifacts, supplied result JPEGs, measured PNG/JPEG hashes and dimensions, artifact provenance, and distribution checksums. Heavy PNGs/crops remain in the source run.
- Explicit separation of the user-reported agent model, logged raster model, requested cosmetic restoration, historical visual judgments, and independently measured file properties. One case does not establish a general generation success rate.

### Fixed
- Preserve exact showcase snapshot bytes in Git so Windows line-ending conversion cannot invalidate the distributed provenance and checksums.
- Require the raster request's owner/session ID to match the exclusive SKU orchestration lock before configuration access, reservation, calls, and attempt updates; do not release another executor's raster lock.
- Freeze source hashes, initial evidence/description audit, and planned item links, while allowing progress and manifest attempt history to evolve. Refuse missing baselines over existing attempts.
- Require completed image/hash-bound visual audits for existing outputs across the run before additional generation; preserve approved selections, unknown outcomes, and v00-v03 limits.
- Validate result values, unique nonempty criterion IDs, and evidence lists for every audit check, including optional checks.
- Confine and parse the final scene path regardless of whether it came from command options or JSON configuration.

### Changed
- Add explicit source extraction and omission-review prompts within the existing description schema, emphasizing geometry, per-instance counts, literal text versus artwork, smooth surfaces, and evidence-backed negative constraints without category-specific product assumptions.
- Require actual critical-criterion and reference coverage in raster/correction prompts. These changes do not claim measured improvement on real product generation.

### Validation
- Model-selection checks ran locally with 17 passing regression tests and 65 catalog model/resolution/ratio combinations, mocked generation/configuration, and no live generation call. Temporary fixtures and test files are not distributed.
- Final release review passed 23 regression tests covering model selection, frozen evidence/history, ownership, concurrent calls, audit gates, the self-contained installer, CLI help, and showcase integrity. The seven-case synthetic comparator also passed; no live generation call or personal credential configuration was used by these tests.
- Showcase checks cover original/native-output hashes, PNG chunks/CRC, decoded JPEG dimensions, audit documentary readiness, normalized metadata, local links, and distribution checksums. Recorded visual approvals remain attributed to the supplied run.

## [2.0.0] - 2026-12-14

### Added
- `--api` selects and authorizes the configured Gemini API for the current request across standard and all Advanced modes/strategies; without it, generation uses the native tool even when a key is saved.
- A derived `generation_backend` execution field, frozen backend records, API routing examples in both reading languages, and installer guidance for the next skill invocation.
- Brazilian Portuguese reading mirrors of README and HOW_TO_USE, with explanations translated and command/code content preserved.
- English execution contracts and a local normalizer for one skill with automatic standard studio and Advanced studio, scene, UGC, and Lifestyle modes.
- Auto/custom scene strategies, premium advertising scene planning grounded in product evidence, and short --res/--ratio aliases.
- Reviewed English operational instructions for multilingual users, preserving the original request and all source-language product inscriptions literally.
- Complete English command combinations, option explanations, delivery tables, and editable request templates in HOW_TO_USE.md.
- Explicit cross-view reference roles and region-level full-resolution audit guidance for text, symbols and graphics, preserving existing propagation of geometry, components, counts and textures.
- A white-label procedure for evaluating detail-to-wide-view consistency with real photographs; no new generation performance is claimed.
- Documented the observed insertion of an audited product into JSON-directed scenarios, including UGC style, with a white-label case and its result, without execution dates, product brands, models or identifying paths.
- Scenario guidance separates product evidence from creative direction; delivery dimensions are optional in the scenario JSON and follow generator settings unless explicitly requested in the skill execution prompt.
- Primary evidence links per attribute, explicit visibility/confidence states and local validation before generation in new runs.
- Selective local controlled RGB color and aligned region checks, with explicit unverified outcomes outside their validity conditions.
- Seven-case synthetic benchmark and scoring of repeated external audits, including sensitivity, false positives/negatives, coverage and agreement.
- Failure taxonomy and actual generation parameter/hash records; no universal seed requirement, OCR or C2PA integration.
- Local-only regression validation and documented limits of synthetic validation and auditor independence.

### Changed
- Converted the complete current package, filenames, commands, messages, examples, and machine-readable fields to English for new runs only; removed previous-format bypasses without adding compatibility or migration.
- Separated complete source-description coverage from requested scene output counts while preserving standard one-output-per-original processing and bounded audit/reservation rules.
- Scoped studio-only presentation restrictions to studio work, allowing requested scenarios while preserving product fidelity, audit requirements and existing script contracts.
- Added an explicit EXIF display coordinate option for region checks after testing real camera photographs; preserved stored-pixel coordinates by default.
- Clarified SHA-256 integrity verification versus storage immutability.

### Fixed
- Refused native requests in the API executor before reading personal configuration or decrypting credentials; checked configuration stability before reserving a call.
- Excluded maintainer-only test directories from the published repository tree and user download, and removed their commands from user guides.
- Frozen external scene direction hashes for the full run, preventing silent brief changes between attempts.
- Completed the English runtime documentation and release metadata.

### Removed
- Previous batch formats and Portuguese runtime filenames/parameters. Version 2.0.0 applies to new runs only, without a compatibility or migration layer.

## [1.0.0] - 2026-12-12

### Added
- Initial public release.
- Algorithmic evidence workflow for product images.
- SHA-256 inventory of original photographs.
- Individual and global descriptive JSON reconciliation.
- Pre-generation descriptive conformity audit.
- Double visual conformity verification.
- Incremental manifest and generation history.
- Native image generation support.
- Optional Gemini / Nano Banana API integration.
- Secure local API configuration.
