# Product Fidelity: Original Photographs to English JSON

Internal agent reference for EVA Foton Chat. Inputs are photographs/briefs attached in the conversation; delivery is in that conversation. Any paths, JSON files, SKU/RUN identifiers, locks, or Python commands below are internal runtime details managed by the agent, never folders or commands the user must provide.

Apply this white-label protocol to any product. Inspect every original whole and in relevant close-ups. Do not analyze without vision, invent unreadable content, estimate physical measurements from appearance, or treat generated images as primary evidence. Record hashes and pixel dimensions only when measured; unknown values remain null with explicit limitations. Base64 is optional and must round-trip to the exact original bytes/hash when included.

## Source precedence and extraction

Original photographs control observable structure, geometry, counts, placement, proportions, sections, joints, articulation, color, material appearance, texture, finish, inscriptions, logos, and symbols. Official supplied artwork may clarify graphic design; photographs still determine its position, relative size, surface, and color. Supplied documentation can establish technical facts only with provenance. Similar products, general category knowledge, or earlier/more common pretrained editions associated with a visible brand mark never change this SKU's identity.

Preserve source text and original emblem/logo artwork literally in their original language and exact visual design. Never alter, omit, censor, simplify, or redraw an evidenced logo or symbol. At the same time, enforce strict decoupling between surface marks and structural geometry: never name or summarize `overall_form_factor`, `components`, or structural assemblies using inferred external brand/model/edition taxonomy or brand-archetype shorthand. Record recognizable commercial logos, emblems, badges, and wordmarks strictly as surface-bound attributes (`surface_scoped_mark: true`, `target_surface`, `preserve_exact_mark_design: true`), and decompose every structural sub-assembly purely by observed physical topology (outer/inner contours, housing internals, aperture/grid subdivisions, bevels/creases, seam junctions, fasteners, and peripheral profiles). English field names and descriptions must not translate labels, warnings, scales, panel legends, logos, or other product inscriptions. Distinguish the exact transcription from an English explanation of its role. Preserve spelling, accents, numbers, units, order, artwork, and typography. Record whether content is complete, partial, or unreadable; do not complete a cropped inscription without another identified source.

Identify product components and assemblies with stable IDs and parent/child links when supported. For repeated components record total confirmed count, confirmed count per assembly, each visible instance, completely/partly visible counts, confirmed hidden counts, and the source and visibility of each value. Do not aggregate away an instance error, count reflections as parts, infer absence from occlusion, average counts, or transfer counts from another SKU.

For every observable surface/component record shape, contour, planes, linearity/curvature, relative thickness/proportions, sections, holes/grooves, joints, fasteners, continuity, alignment, spacing, supported open/closed states, color, brightness, roughness, grain, relief, brushing direction, graphic elements, and relevant differences between similar pieces. Separate physical texture from reflections, shadows, capture noise, dirt, and unrelated surroundings. Attribute industrial materials, functions, dimensions, or calibrated camera geometry only when supplied evidence establishes them.

Record the functional front, operator side, and control position when confirmed. Camera-facing is not necessarily operator-facing. Scenes must retain controls on the supported operating side. Track movable states separately from permanent markings. Preserve official symbols rather than replacing them with similar icons or guessed fonts.

## Material evidence and uncertainty

For each relevant component/surface, distinguish confirmed material identity, observed appearance, and unresolved material hypotheses. Use `surfaces_and_textures`, component descriptions, limitations, and global traceable attributes; do not add fields, change schemas, or introduce a new evidence status. A confirmed observation such as "dark glossy surface" does not confirm glass, a coating, or a chemical composition. Unsupported material identities remain unknown with null values; describe the supported appearance separately. Hypotheses belong in limitations, never in confirmed attributes or mandatory criteria.

Record visible gloss, apparent roughness, grain, brushing direction, reflection sharpness, transparency, translucency, finish, and differences between surfaces only when observable. Separate these observations from lighting and capture effects. Link observations to their original source regions and stable component/surface IDs. Preserve disagreement across views until reconciled rather than averaging incompatible finishes.

Do not infer numeric IOR, roughness values, thickness, composition, spectral response, or physical camera settings from appearance. A numeric material property needs supplied, verified documentation applicable to the exact material/component, with its provenance and limitations retained in the existing support records. A category default or remembered reference value is not documentation for this product. This stage does not authorize external research; record its absence when none was performed.

During extraction record evidence, not lighting prescriptions. After description reconciliation and approved description conformity, the agent may use [adaptive material direction](art-direction.md#adaptive-material-optical-and-photographic-intelligence) to choose how light reveals those surfaces. In auto modes, record those choices in the case fields before saving/freezing the ready contract, as defined in [material-aware case authorship](execution-contract.md#material-aware-case-authorship-auto-only); studio and custom resolve them during prompt composition within the supplied direction, without rewriting the custom description. The complete manifest and evidence still have to pass the existing pre-generation gate before reservation. This interpretation cannot upgrade an unknown property, rewrite approved evidence, or bypass a blocked description audit.

## Individual plus global reconciliation

Use the extraction and review prompts below before approving descriptions. Their purpose is precise, testable evidence, not a longer catalog description. Keep the existing individual/global schemas and do not add guessed product facts to fill fields.

### Source extraction prompt

Fill the source identity, measured metadata, actual attachment roles, and requested target view before using this prompt. Supply the original image itself, not only a filename or an earlier description. Run the first inspection separately for every original before reconciling views.

```text
TASK
Inspect original photograph {PHOTO_ID}, {SOURCE}, for product {SKU}.
Attachment {SOURCE_INDEX} is this original. Measured source metadata:
{MEASURED_METADATA}. Produce the existing original_NNN.json schema in
English, preserving product inscriptions in their exact source language.
This is evidence extraction, not image generation or creative direction.
Photographic quality, symmetry, category knowledge, and plausible design
are not evidence of an unseen or unreadable feature.

FIRST PASS: OBJECT AND CONSTRUCTION
Inspect the whole original before inspecting details. Identify the visible
silhouette, main structural planes, openings, profiles, and assembly tree.
Assign stable component/assembly IDs. For each visible part describe its
contour, relative proportions, connections, neighboring parts, alignment,
and location relative to the confirmed functional front. Distinguish
openings from dark parts, reflections from duplicate parts, and occlusion
from physical absence. Do not impose symmetry or complete a hidden side.
Keep movable state separate from permanent geometry and markings.
For each clearly visible surface, explicitly record whether it is a
continuous smooth plane or has observed grooves, ribs, holes, or relief.
An evidenced smooth plane must not be "improved" by adding construction.
For visible compartments, describe the actual walls, bottom, openings,
and installed components separately from what this product category
commonly contains. Category conventions never establish an internal part.
Never label the object or its structural sub-assemblies using inferred
commercial brand/model/edition names; describe pure observed physical
geometry (exact outer/inner contours, internal housing subdivisions,
aperture/slat/vent geometry, panel/part seam junctions, chamfers, creases,
and peripheral profiles) so pretrained brand priors cannot substitute a
different product revision or generation.

SECOND PASS: REPEATED PARTS AND SMALL CONSTRUCTION
Inspect each visible assembly instance separately, including supports,
feet, joints, controls, holes, grooves, fasteners, and edge details when
present. Record the counting unit and confirmed count for each instance;
separate fully visible, partly visible, and confirmed hidden components.
Unknown totals remain null, not zero or an estimated symmetric count.
Record which part connects to which, and which gaps remain open. An overall
correct count cannot compensate for a missing or duplicated instance.
Do not infer industrial material, dimensions, or function from appearance.

THIRD PASS: TEXT, SYMBOLS, AND GRAPHIC DESIGN
Inspect every visible marked surface at the actual available resolution.
For each inscription record its surface/component and source region.
Separate (1) literal transcription, (2) graphic/layout observations, and
(3) readability limitations. Preserve exact spelling, case, accents,
punctuation, numbers, units, line sequence, and scale order when readable.
For partial text retain only confirmed fragments and describe the missing
span separately; do not insert placeholder characters into the literal.
Do not autocomplete words, regularize a scale, translate an inscription,
guess a font, or replace an emblem by typed text or a similar symbol.
Describe observed line grouping, relative size, orientation, spacing,
symbol shape, color relationships, and placement using visible anchors.
A correct transcription alone does not establish the logo's design.
When an inscription, emblem, badge, or logo is a recognizable commercial
or brand mark, flag it for surface-scoped isolation (`surface_scoped_mark:
true` with explicit `target_surface` and `preserve_exact_mark_design: true`
in global reconciliation): its exact graphic design must remain 100%
unaltered on that surface while carrying zero authority over the rest of
the object's structural geometry or product revision.

FOURTH PASS: SURFACES AND LIMITATIONS
Record observable color, finish, grain, texture, and relevant differences
between parts, separating them from light, reflections, noise, and dirt.
Distinguish confirmed material identity from observed appearance and
unresolved hypotheses. Describe visible gloss, apparent roughness,
reflection sharpness, transparency, and translucency only as supported.
Do not infer material composition, IOR, numeric roughness, thickness,
or spectral response. Keep unsupported identities/properties unknown
and hypotheses in limitations, using the existing schema only.
For each uncertain detail distinguish visible/readable, visible/unreadable,
partly occluded, fully hidden, and conflicting evidence. State limitations
explicitly; do not convert an observation into an unsupported fact.

FINAL SOURCE CHECK
Look at the original again without relying on the draft as an answer key.
Check silhouette and assembly completeness, then every marked surface and
every repeated instance. Correct omissions in a preserved extraction
revision. Output only observed facts and explicit unknowns in the existing
schema. Global IDs/links are resolved in the subsequent reconciliation,
not invented to make this first draft pass executable validation.
```

### Reconciliation and omission review prompt

After individual extraction, inspect the originals again with the draft records. A different pass is a review procedure, not a claim of an independent auditor. Preserve the review findings and fixes in `description_audit.json` before setting conformity flags.

```text
Compare all supplied originals {ORDERED_SOURCE_ROLES_AND_HASHES} with their
individual descriptions and the draft product_truth.json. Use the images
as the answer key; agreement among JSON files does not establish truth.

For every relevant component, reconcile geometry and connections first.
Then reconcile counts per assembly instance, not just product totals.
Match surfaces across views only with observed contour, cutout, fixing,
control, or neighboring-part anchors. Preserve variant/state conflicts.
Reconcile material identity separately from appearance. A confirmed
gloss/texture observation must not confirm an unresolved material or
numeric physical property. Retain source regions and provenance for
supported properties, and explicit limitations for unknown ones.

For each marked surface choose the original that actually resolves the
literal content and artwork. Retain the wide view's local unreadability
while linking the confirmed global attribute to its legible source.
Permanent graphics can propagate to a corresponding visible surface;
the target original still controls perspective, occlusion, and movable
state. Do not reveal hidden details or borrow facts from another product.

For each confirmed mandatory attribute create a critical criterion with
stable ID, confirmed global link, component/instance scope, source region,
applicability, and concrete rejection condition. Separate literal-content
criteria from graphic-design/placement criteria. Define counting criteria
per instance and construction criteria for connections, gaps, and contours.
Include evidence-backed negative constraints: preserve confirmed smooth,
continuous surfaces without added grooves, ribs, perforations, or fittings;
do not populate a visible empty region with category-typical components.
Whenever any recognizable commercial mark, emblem, or wordmark is present
on the SKU, confirm `surface_scoped_mark: true`, `target_surface`, and
`preserve_exact_mark_design: true` on the mark's global attribute, and
create `mark_isolated_audit: true` structural criteria for every visible
revision-defining sub-assembly (housing internals, aperture subdivisions,
lower/perimeter contours, seam junctions, surface reliefs, and support
profiles) with explicit `prior_variant_drift` rejection conditions against
reversion to earlier or more common pretrained brand editions.
An absence claim applies only to the adequately visible source region
that confirms it. Hidden or poorly resolved regions remain unknown.
Do not turn unknown/conflicting facts into confirmed criteria.

Review in both directions: does each recorded fact have original evidence,
and does each visible identity-defining feature have a record and an
applicable criterion? Record omissions, unsupported statements, unresolved
correspondences, and any fixes. Confirm descriptions only after correcting
the records and linking the evidence. Missing essential readable evidence
is a blocker, not authorization to invent content or lower fidelity.
```

Complete reconciliation before the first raster reservation. Once generation has started, do not rewrite frozen descriptions/truth to match a generated defect. Preserve the finding and stop dependent generation if new evidence or a source-description correction is needed; do not silently reset the run or its attempt budget.

The extraction and reconciliation prompts implement one workflow, not additional extraction/audit cycles. Keep one current `original_NNN.json` per original with preserved earlier revisions, one nonredundant `product_truth.json`, and the corresponding `description_audit.json`. Retain view-specific information and global links. Reuse approved records for adaptive lighting; do not repeat extraction or approval solely to select presentation techniques. Newly discovered omissions/conflicts follow the stop/reconciliation rules above.

Propagate confirmed geometry, construction, counts per assembly and instance, joints, textures, inscriptions, and graphics across every applicable view of the same component. Cite the confirming source and the target view; do not invent parts hidden in all sources. Apply [cross-view consistency](cross-view-consistency.md) for a close-up that resolves an inscription or graphic unreadable in a wider view. Local unreadability is not global ignorance: preserve the target's reading limitation while linking to the confirmed global attribute. The target controls viewpoint, surface, occlusion, and movable state; the clearer original controls confirmed content and artwork.

Create `critical_features` for all confirmed mandatory attributes with stable criterion IDs, `global_attribute_id`, component/assembly scope, counting basis when relevant, sources, local verifiability, rejection conditions, and observations. Consolidated criteria reference global values rather than repeating them. Wrong per-instance counts, missing/fused/duplicated/disconnected parts, simplified geometry, changed text/logo/symbols, erased/invented texture, or altered graphics require rejection when verifiable. A correct aggregate never compensates a wrong instance.

Unknowns and conflicting variants remain explicit. Different revisions must not be silently merged. Unknown/conflicting attributes have null values and do not become confirmed criteria. Confidence is a recorded judgment, not a calibrated probability.

## Minimal individual record

```json
{
  "schema_version": "4.0",
  "product_id": "SKU",
  "photo_id": "original_001",
  "original_file": {"name": null, "relative_path": null, "sha256": null, "width": null, "height": null},
  "image_base64": null,
  "view": {"description": null, "product_state": null, "structural_source": "original_photograph", "limitations": []},
  "functional_orientation": {"functional_front": null, "operator_side": null, "control_position": null, "sources": [], "limitations": []},
  "components": [],
  "repeated_assemblies": [],
  "inscriptions_and_symbols": [],
  "surfaces_and_textures": [],
  "original_graphics": [],
  "inherited_sku_invariants": [],
  "referenced_global_attributes": [],
  "critical_features": [],
  "source_conflicts": [],
  "limitations": []
}
```

This is an unfilled shape, not a product description. Unknowns remain null and lists contain only identified facts. The global requires `evidence_version=1` and `traceable_attributes`; see [verifiable audit](verifiable-audit.md) for executable attribute/criterion links and states. Every original must have its own source description, independently of how many scene outputs are requested.

## Pre-generation gate and output audit

Validate JSON syntax, source/hash correspondence, Base64 when present, counts per instance, textures, graphic elements, literal inscriptions, and all critical criteria against the originals. Valid syntax alone is not visual correctness. Set `descriptions_conform=true` in `progress.json` and `description_audit.json` only after reconciliation. Run `scripts/evidence.py` under exclusive SKU ownership before the raster call; the native reservation helper repeats it under its lock.

Generation and auditing consume the individual plus global records and pertinent original attachments. Preserve mandatory attributes in the full six-block prompt. After each output/correction compare the whole image and enlarged details against originals. Text and graphics propagated from a close-up also require regions from the integral output at 100%, checked for literal content separately from artwork and layout. Knowing what should be written or having a correct JSON does not prove the pixels. Record unresolved mandatory criteria as unverified and do not approve them. Retain v00-v03 and complete history; at the limit report pending/rejected status honestly.
