# Changelog

All notable changes to EVA Foton are documented here.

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
