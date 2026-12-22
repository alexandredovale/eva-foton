# Art Direction for Faithful Product Photography

Internal agent reference for EVA Foton Chat. Inputs are photographs/briefs attached in the conversation; delivery is in that conversation. Any paths, JSON files, SKU/RUN identifiers, locks, or Python commands below are internal runtime details managed by the agent, never folders or commands the user must provide.

Studio is the automatic standard presentation. Advanced adds studio controls or `scene`, `ugc`, and `lifestyle` direction. See [scene modes](scene-modes.md) and [execution contract](execution-contract.md). The pipeline produces still images, not videos. Every mode preserves product evidence and cross-view details.

## Semantic shorthand

These are natural-language abbreviations, not official provider functions. Expand applicable meanings in the actual prompt; do not apply every token indiscriminately.

| Token | Meaning |
|---|---|
| `/studio` | Neutral background, studio illumination, and plausible contact shadows. |
| `/softbox` | Broad diffused light, soft reflections, and clear volume. |
| `/catalog`, `/packshot` | Clean presentation and faithful object proportions. |
| `/preserve` | Preserve geometry, parts, literal text, logos, color, and finish. |
| `/nodistortion` | Preserve planes, lines, structure, and graphic shapes. |
| `/photoreal` | Physically plausible light, materials, contact, shadows, and reflections. |
| `/macroshot`, `/macro` | Supported close-up of texture or construction; not a new invented view. |
| `/texture` | Preserve observed grain, roughness, relief, brushing, and their relative scale. |
| `/premium` | Precise photographic execution without changing product design or materials. |
| `/heroreveal` | Improve product readability through supported light/composition, without motion, levitation, or invented monumental scale. |

## Composition and optics

In studio, preserve each source's view, complete object or intentional detail crop, functional orientation, and proportions, with sufficient margins and edge contrast. Do not include people, hands, props, reflections of people holding photographical instruments, backgrounds, title areas or CTAs by default. No levitation, explosions, X-ray views, color changes, unsupported perspectives, or dramatic splashes.

Advanced camera choices and scene compositions must remain supported by the original evidence. Lens language can guide natural perspective or macro detail but is creative direction, not inferred EXIF or a calibrated measurement. Do not invent focal length, camera distance, physical dimensions, or azimuth from appearance. Keep important inscriptions and parts readable when the actual pixel scale permits; never enlarge graphics to force legibility.

Planes remain planes. Glass does not become metal, brushed metal does not become chrome, and plastic does not become porcelain. Light reveals finish instead of replacing it. Remove capture distractions without erasing physical product graphics. Do not translate source inscriptions into the language of the prompt.

## Adaptive material, optical, and photographic intelligence

This stage refines lighting, camera, and evidence-backed materials, reusing the characterization already approved in individual/global reconciliation. It cannot re-author the scene, background, photographic style, people, or action. For auto modes, select presentation directions once during [material-aware case authorship](execution-contract.md#material-aware-case-authorship-auto-only), before saving/freezing the ready contract, then compile those decisions into the six-block prompt. Other modes resolve their direction during prompt composition. Do not repeat source extraction, reopen approved descriptions, invoke a separate model, or add an audit cycle solely for this stage. Consult the originals as needed to interpret supported appearance; if a new evidence conflict appears, stop dependent generation and follow the existing reconciliation rules. Fidelity takes priority over realism. This is semantic planning/prompt composition, not a new renderer, PBR engine, Blender integration, execution mode, or API parameter.

For custom requests, compile the supplied description directly under [custom scene file direction](execution-contract.md#custom-scene-file-direction). Adaptive material/lighting guidance refines only compatible presentation within that brief; it does not re-author its scene, camera, style, composition, cases, or other explicit decisions. Camera guidance and auto case authorship apply within their authorized scope.

For each relevant surface/component, use the approved individual/global records and original photographs to distinguish confirmed identity, observed appearance, and unknown properties. Apply [material evidence and uncertainty](fidelity-json.md#material-evidence-and-uncertainty). General technical knowledge may guide how to present supported behavior; category or brand familiarity cannot establish a product characteristic. Never invent physical parameters or use a remembered material value as measured product evidence.

Choose the simplest compatible combination from the library below. Consider the surface orientation, observed finish, relevant reflections, supported view, required detail visibility, user direction, mode, and known generator capabilities. Select no additional technique when none offers a justified benefit. Discard redundant/conflicting techniques and effects that obscure mandatory features, distort geometry, or shift documented color/finish. Different surfaces require separate decisions; do not apply one component's metallic, glossy, or translucent response to the whole object. Unknown material identity does not prevent preserving a documented appearance.

Resolve lighting once. In auto modes, the selected case's populated `direction.lighting` is already resolved: use it unchanged in the template and retain that same case's camera, style, and restrictions, following the [case-to-prompt mapping](execution-contract.md#compile-the-selected-case-into-the-prompt-auto-only). Do not perform another adaptive selection or append top-level/default direction as a second recipe. In other modes, resolve lighting before filling the template, within the execution contract and explicit scene/brief constraints. Do not append a generic softbox setup to an explicit backlit brief or turn UGC available light into studio lighting. If a requested effect conflicts with product evidence, retain the conflict as a blocker before reservation rather than silently changing the brief. Do not rewrite a frozen contract or scene plan to accommodate an adaptive preference.

In the saved prompt, state each surface's confirmed identity/observed appearance with source-region/attribute links in OBJECT, the single resolved lighting direction in LIGHTING, supported camera choices in COMPOSITION, and unknowns/material-specific prohibitions once in RESTRICTIONS. For auto, keep the selection rationale in the case usage_basis; other modes may include a concise reason with the resolved lighting. TRANSFORMATION states the requested photographic operation; do not repeat the lighting recipe there. If a material observation is already expanded in mandatory criteria, reference that same surface/criterion within OBJECT instead of restating its description. IDs/filenames alone still do not transmit evidence. This requires no new artifact or schema. Save complete prompts under the existing ownership and atomic-write rules before reservation. On resume, retain the exact saved prompt for every reserved/pending attempt; only a permitted new attempt receives a new prompt, with cumulative defects and unchanged frozen evidence/contracts.

Preserve the surface's evidenced reflection behavior, including gloss, diffusion, directionality, and supported transmission. A changed lighting/environment may change individual highlight shapes and reflected surroundings; do not copy a source room/window reflection into a new scene or mistake it for physical texture. Retain any reflection-dependent evidence needed to represent the finish, without concealing mandatory markings or changing material identity. Unknown properties remain unknown.

### Technical reference library

These are optional natural-language directions, not software commands or guaranteed controls. Select only what applies; do not append the library to each raster prompt.

Several names describe overlapping aspects of one choice: a large softbox may already be broad and diffused; indirect light contributes to global illumination; specular reflection, highlights, Fresnel behavior, and reflection roughness describe related surface responses. Express the relevant visible result once instead of adding another light/effect for each term. The executive prompt below guides that same selection during auto case authorship or other-mode prompt composition; it is not another execution or approval stage.

#### Lighting

| Technique | Contextual use and limit |
|---|---|
| Softbox Lighting | Broad diffused light for volume and controlled reflections. |
| Three-Point Lighting | Key, fill, and separation when appropriate to the object and mode. |
| Global Illumination | Coherent direct/indirect light interaction as a desired appearance. |
| HDRI Lighting | Coherent illumination/reflections only; no assumed HDRI input or permission to add a visible environment or background. |
| Ambient Occlusion | Local contact/recess shading only; never invent grooves. |
| Indirect Lighting | Plausible contribution from bounced light. |
| Rim Lighting | Controlled edge separation without changing the finish or contour. |
| Large-Area Light | Broad controllable reflections on reflective surfaces. |
| Diffused Lighting | Soften aggressive highlights and excessively hard transitions. |
| Controlled Specular Highlights | Reveal surface response without hiding detail. |

#### Reflection, refraction, and optics

| Technique or concept | Contextual use and limit |
|---|---|
| Fresnel Reflection | Angle-dependent reflection consistent with observed appearance. |
| Specular Reflection | Surface reflections consistent with the documented finish. |
| Reflection Roughness | Reflection sharpness/diffusion supported by the observed surface. |
| Refraction | Light transmission/bending only when supported for transparent parts. |
| Total Internal Reflection | Only when evidenced behavior and physical configuration justify it. |
| IOR (Index of Refraction) | A specific value requires verified applicable documentation; never guess. |
| Microfacet BRDF | Conceptual surface reflection response, without invented microgeometry or values. |
| Specular Highlights | Preserve compatible highlights without artificial patches. |

#### Materials and surfaces

| Technique or concept | Contextual use and limit |
|---|---|
| Physically Based Rendering (PBR) | Coherent material/light appearance, without claiming a PBR engine. |
| Surface Roughness | Preserve observed roughness and differences between finishes. |
| Metallic Response | Metallic behavior only on confirmed metallic surfaces. |
| Subsurface Scattering | Internal light dispersion only when supported by observed behavior. |
| Clearcoat | Transparent surface layer only with evidence of that finish. |
| Anisotropic Reflection | Directional reflection for documented brushing/oriented texture. |
| Texture Fidelity | Preserve observed texture scale, direction, intensity, and distribution. |
| Edge and Bevel Response | Light real edges without inventing bevels or thickness. |

#### Camera and photography

| Technique or concept | Contextual use and limit |
|---|---|
| Natural Perspective | Natural perspective without proportion distortion. |
| Perspective Correction | Control convergence/distortion only within the supported target view. |
| Depth of Field | Keep all mandatory product features sufficiently in focus. |
| Focal Length Guidance | Photographic language, not a claim about real focal length without metadata. |
| Exposure Control | Preserve highlight and shadow detail. |
| White Balance | Preserve documented product color. |
| Polarized Reflection Control | Conceptual reflection control; retain reflections that evidence the surface. |
| Macro Photography | Only texture/construction detail supported by originals. |

Do not invent calibrated aperture, ISO, camera distance, or dimensions. Creative camera language is not measured EXIF, and a named setting does not establish that the generator used a physical camera or exposed that control.

Terms such as PBR, HDRI, or Fresnel describe supported material/light appearance only unless the generator exposes an actual corresponding control. Do not add renderer, color-grading, or image-management recipes, unsupported provider parameters, or claims that a simulation was performed. No external research is required or authorized by this stage. Use supplied verified documentation only within its provenance and applicability.

### Conditional decision examples

These examples are hypothetical, never defaults or product evidence. Substitute actual supported observations and source links in a run.

| Supported evidence | Possible selection | Required limits |
|---|---|---|
| Confirmed black glass, observed flat dark glossy top | Broad softbox/large-area light, controlled angle-dependent specular reflection, observed reflection sharpness, environmental light when useful, preserved shadow/highlight detail | Keep real edges, cutouts, controls, inscriptions, color, and opacity; no mirror/metal/plastic substitution, invented IOR, thickness, or internals. If glass is unconfirmed, describe the observed dark glossy surface only. |
| Confirmed brushed metal, visible brushing | Directional reflection, large-area softbox, controlled highlights, coherent shading, texture fidelity, moderate grazing light when helpful | Preserve brushing direction, scale, intensity, and brushed/polished differences; no chrome conversion, invented scratches, or grooves. |
| Confirmed matte plastic, observed fine texture/low gloss | Diffused light, subtle specular response, observed roughness, texture fidelity, moderate contact shading | No varnish, ceramic appearance, exaggerated roughness, artificial texture, or invented recesses. If plastic is unconfirmed, retain the matte appearance without asserting composition. |
| Observed partial light transmission, unknown composition | Gentle controlled backlight, observed translucency, internal scattering guidance only if relevant, refraction only if supported, exposure control | No full transparency, hidden internal structures, assumed composition, or thickness. |

### Executive interpretation prompt

Use the following to guide the agent's analysis/composition together with the reference library. It supplements every existing evidence and audit requirement. It is not a seventh block to append to the raster prompt; integrate only the selected concrete directions into the six blocks below.

```text
ADAPTIVE MATERIAL, OPTICAL AND PHOTOGRAPHIC INTELLIGENCE

PURPOSE
Analyze the materials and relevant surfaces identified in the
original documentary photographs and reconciled product evidence.
Use this analysis to select contextually appropriate lighting and
camera directions that preserve the evidenced materials.
Keep the authorized mode, scene brief, background, and style unchanged.

EVIDENCE AUTHORITY
Original photographs remain the primary visual authority for
product identity, geometry, proportions, components, colors,
textures, finishes, inscriptions, and construction.
Use the individual source descriptions and reconciled global
product evidence as traceable supporting records.
Never use general category knowledge, pretrained product familiarity,
brand priors, or visual assumptions to add product characteristics.

MATERIAL CHARACTERIZATION
For each relevant surface or component:
- identify the material only to the level supported by evidence;
- distinguish confirmed material identity from observed appearance
  and unresolved hypotheses;
- describe observable finish, gloss, roughness, texture, transparency,
  translucency, reflections, and other relevant visual behavior;
- identify which optical properties are supported, uncertain, or unknown;
- do not invent numeric physical parameters or material specifications;
- preserve uncertainty whenever the photographs do not establish
  a property.

ADAPTIVE TECHNICAL SELECTION
Select only the relevant techniques from the supplied technical
reference library.
Consider material behavior, surface orientation, illumination,
camera direction, reflection visibility, texture preservation,
and the capabilities of the selected image generator.
Combine techniques only when they are mutually compatible.
Do not apply the entire library indiscriminately.
Do not use technical terminology as decoration or as a substitute
for a precise description of the desired visual result.

MATERIAL-LIGHT INTERACTION
Treat material and illumination as related decisions.
Choose lighting that reveals the documented material without
changing its apparent identity, finish, color, texture, or geometry.
Preserve reflections when they are part of the documented surface.
Control highlights and shadows so they do not conceal mandatory
components, inscriptions, symbols, or structural details.
Apply different directions to different surfaces when the product
contains multiple materials.

CAMERA AND PRESENTATION
Use camera and photographic directions only to improve the
presentation of the evidenced object.
Preserve the source-supported view, proportions, functional
orientation, and required details.
Do not invent calibrated focal lengths, physical dimensions,
camera distances, or hidden viewpoints.
Depth of field must not obscure mandatory product features.
Exposure and color treatment must preserve the documented
product colors and surface appearance.

GENERATOR CAPABILITY
Treat material/light terms such as PBR, HDRI, and Fresnel
Reflection as semantic guidance unless the
selected generator explicitly exposes the corresponding control.
Never claim that a specific rendering algorithm or physical
simulation was executed without verifiable support.

PROMPT INTEGRATION
Use the selected material, lighting, and camera analysis within the
existing six-block prompt: LIGHTING and supported COMPOSITION details.
Keep TRANSFORMATION, BACKGROUND, and the supplied scene brief unchanged.
Studio requires a neutral background without scenery, props, or people;
source-photo surroundings do not authorize a studio environment.
Add relevant material-specific constraints to OBJECT and RESTRICTIONS.
Do not remove or weaken any existing evidence, reference attachment,
surface-scoped mark, geometry, count, inscription, or audit requirement.
Keep the prompt concrete: state the observed material behavior
and the desired physically plausible representation, not merely
a list of technical terms.

FINAL PRIORITY
Photographic realism is subordinate to documentary fidelity.
Improve the visual representation of the product, never the
product itself.
If a visual effect conflicts with confirmed evidence, discard
the effect. If a property is unknown, preserve the uncertainty.
```

### Material audit within the existing passes

In Pass 1, check that light, perspective, exposure, focus, contact, and scene reflections remain plausible and do not conceal mandatory geometry or inscriptions. In Pass 2, compare each relevant surface against originals at adequate/full resolution: color, finish, texture scale/direction/intensity, reflection behavior, and supported transparency/translucency. Reject unsupported coatings, mirror/chrome/gloss conversions, invented scratches/bevels/internals, or lost material distinctions. Use the existing criteria, `checks`, `defects`, `defect_details`, and applicable failure types such as `texture_mismatch`, `color_mismatch`, or `geometry_mismatch`; do not add a schema or claim the Python validator measured optical correctness. A mandatory unresolved detail still blocks approval. Preserve both passes, exact-mark checks, bounded corrections, and complete history.

## Six-block prompt

Compile only the selected mode's background instruction into the prompt. In studio, use a neutral background with no scenery, props, or people. In scene/UGC/Lifestyle, retain the authorized brief; do not append studio-only restrictions to those modes.

```text
OBJECT
The exact physical object shown in the attached original reference photographs ({SKU}), exclusively according to original references {SOURCES}.
Individual source description: {INDIVIDUAL_JSON}.
Nonredundant global evidence: {GLOBAL_JSON}.
Mandatory topological criteria and applicable SKU invariants: {CRITERIA_AND_INVARIANTS}.
Evidence-backed material/appearance by surface and source-region/attribute
links: {SURFACE_MATERIAL_EVIDENCE}.
Actual attachment order, view/detail roles, target surfaces, and anchors:
{REFERENCE_ROLES_BY_REGION}.
Surface-scoped literal inscriptions and original emblems (preserve exact original logo/artwork design unaltered on each designated target surface only; zero authority over global object geometry or product edition):
{SURFACE_SCOPED_SOURCE_LITERALS_AND_EMBLEMS}.

TRANSFORMATION
Create one new photograph in the requested mode: {MODE_AND_STRATEGY}.
Preserve object construction, proportions, material appearance, color,
textures, original-language inscriptions, symbols, and graphics.

COMPOSITION
Apply the supported target view, framing, functional orientation,
movable state, camera direction, and margins: {COMPOSITION}.
Execution delivery settings: {RESOLUTION_AND_ASPECT_RATIO}.

LIGHTING
{RESOLVED_LIGHTING_BY_SURFACE}
Preserve plausible contact shadows, reflections, volume, and true materials.
Keep mandatory parts and inscriptions visible; retain evidenced surface
reflections and distinctions without changing product color or finish.

BACKGROUND
{NEUTRAL_STUDIO_OR_AUTHORED_SCENE}.

RESTRICTIONS
Do not invent IOR, numeric roughness, composition, thickness, coatings,
internal structures, camera calibration, or unsupported optical behavior.
Do not let highlights, shadows, depth of field, or color treatment hide
mandatory details or alter documented geometry, color, texture, or finish.
Rendering terminology is semantic direction unless corresponding controls
are verifiably exposed; never claim an unverified algorithm was executed.
Preserve every confirmed count in every verifiable assembly instance.
Apply close-up text/graphics to the corresponding target surface with
its perspective, scale, curvature, material, light, and occlusions.
Do not inherit a different movable state from the close-up.
Do not translate labels, redraw logos as typed text, invent unreadable
content, enlarge inscriptions, alter design, or add unsupported claims.
Preserve the exact original design, artwork, typography, proportions,
color, and placement of every evidenced logo, emblem, symbol, and
inscription on its designated target surface; never omit, censor, blur,
or modify original marks.
Strictly decouple every visible brand mark, logo, emblem, and wordmark
from pretrained brand, model-line, or edition priors: treat each mark
solely as local surface artwork/typography on its target surface and do
not revert, normalize, or substitute any structural contour, housing
internal geometry, aperture subdivision, seam topology, surface relief,
or sub-assembly with an earlier, more common, or externally learned
edition associated with that mark.
Source limitations and material-specific unknowns/prohibitions: {LIMITATIONS}.
Official artwork and its source relationship: {ARTWORK_OR_NOT_APPLICABLE}.
Previous defects requiring correction: {DEFECTS_OR_NONE_FOR_V00}.
Evidence-backed negative constraints by surface/component:
{CONFIRMED_ABSENCES_AND_UNINTERRUPTED_SURFACES_WITH_SOURCE_REGIONS}.
Do not add category-typical grooves, ribs, perforations, fittings, or
internal mechanisms absent from the adequately visible source region.
Hidden/unknown construction is not confirmed absence or permission to
reveal or invent it.
```

Fill placeholders only with confirmed evidence, explicit unknowns, or authorized creative direction. For auto, `RESOLVED_LIGHTING_BY_SURFACE` is the exact selected case `direction.lighting`; its rationale stays in `usage_basis`, without appending another recipe. For other modes, it is one coherent instruction combining the mode/brief with compatible surface-specific light, reflection/transmission behavior, exposure, and concise reasons. If no additional technique is justified, retain the already resolved lighting without a second recipe. Template placeholders are authoring aids, not new JSON fields or provider parameters. For studio, fill BACKGROUND with neutral studio direction only; an authored environment is permitted only in the explicitly selected scene/UGC/Lifestyle mode. Adaptive material guidance cannot change that choice or the brief's photographic style. Keep all six blocks in every mode. For view/detail propagation follow [cross-view consistency](cross-view-consistency.md). After correction recheck the whole image for regressions, not just the reported defect.

Before calling, check coverage of the applicable critical criteria in the actual prompt and actual attachments. Include the observed geometry, per-instance counts, connections, and literal/graphic requirements themselves: JSON filenames alone do not transmit their contents to a raster model. Bind each important marked surface to its legible detail attachment and target-view anchors. Preserve literal text separately from artwork/layout instructions. If a mandatory detail has no usable attached evidence, record the limitation before reserving a call rather than expecting generic "preserve all details" wording to supply it.


## Evidence-exclusive generation constraint

The attached original photographs are the exclusive visual
authority for product identity, geometry, components, materials,
textures, colors, markings, proportions, and construction.

The generator must not introduce, reconstruct, complete, or
substitute product characteristics based on pretrained knowledge,
category conventions, brand familiarity, similar products,
external visual references, or assumptions.

Only characteristics directly supported by the attached original
photographs or explicitly documented and verified evidence may
appear in the generated product.

When a characteristic is not sufficiently supported by the
available evidence, preserve the uncertainty. Do not invent,
complete, extrapolate, or normalize missing visual information.

Creative freedom applies exclusively to the environment,
background, lighting, photographic composition, and other
authorized scene elements. It never authorizes modifications
to the evidenced product.

The product must remain visually consistent with its original
reference evidence, including unusual, atypical, incomplete,
or unconventional characteristics.

Any unsupported product detail constitutes an evidence
conformity failure and must be rejected during visual auditing.

Never use the brand, model, or product variant as a generic
object-class prompt, and never list commercial wordmarks as unscoped
global keywords at the top of the prompt. Refer to the subject as
"the exact physical object shown in the attached original reference
photographs", keep every evidenced logo, emblem, and inscription 100%
unaltered in its original graphic design, and bind it strictly to its
designated `target_surface` so pretrained brand priors cannot rewrite
the photographed structural revision.


## Premium execution by mode

Standard/Advanced studio use refined controlled lighting and a clean neutral background. Scene mode places the product in an authored environment without people. UGC keeps a natural, spontaneous, smartphone-like visual language, available-light plausibility, and ordinary texture; premium means convincing execution, not glossy studio production. Lifestyle shows a person using or interacting with the product in a real-looking setting with professional photographic production. Hands touching, opening, or operating can be directed through `action` in UGC or Lifestyle. Respect source-supported use and physical continuity.
