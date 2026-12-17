# Art Direction for Faithful Product Photography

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

In studio, preserve each source's view, complete object or intentional detail crop, functional orientation, and proportions, with sufficient margins and edge contrast. Do not add people, hands, props, environments, title areas, or CTAs by default. No levitation, explosions, X-ray views, color changes, unsupported perspectives, or dramatic splashes.

Advanced camera choices and scene compositions must remain supported by the original evidence. Lens language can guide natural perspective or macro detail but is creative direction, not inferred EXIF or a calibrated measurement. Do not invent focal length, camera distance, physical dimensions, or azimuth from appearance. Keep important inscriptions and parts readable when the actual pixel scale permits; never enlarge graphics to force legibility.

Planes remain planes. Glass does not become metal, brushed metal does not become chrome, and plastic does not become porcelain. Light reveals finish instead of replacing it. Remove capture distractions without erasing physical product graphics. Do not translate source inscriptions into the language of the prompt.

## Six-block prompt

```text
OBJECT
The exact physical object shown in the attached original reference photographs ({SKU}), exclusively according to original references {SOURCES}.
Individual source description: {INDIVIDUAL_JSON}.
Nonredundant global evidence: {GLOBAL_JSON}.
Mandatory topological criteria and applicable SKU invariants: {CRITERIA_AND_INVARIANTS}.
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
{MODE_APPROPRIATE_LIGHTING}.
Preserve plausible contact shadows, reflections, volume, and true materials.

BACKGROUND
{NEUTRAL_STUDIO_OR_AUTHORED_SCENE}.

RESTRICTIONS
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
Source limitations: {LIMITATIONS}.
Official artwork and its source relationship: {ARTWORK_OR_NOT_APPLICABLE}.
Previous defects requiring correction: {DEFECTS_OR_NONE_FOR_V00}.
Evidence-backed negative constraints by surface/component:
{CONFIRMED_ABSENCES_AND_UNINTERRUPTED_SURFACES_WITH_SOURCE_REGIONS}.
Do not add category-typical grooves, ribs, perforations, fittings, or
internal mechanisms absent from the adequately visible source region.
Hidden/unknown construction is not confirmed absence or permission to
reveal or invent it.
```

Fill placeholders only with confirmed evidence or authorized creative direction. Keep all six blocks in every mode. For view/detail propagation follow [cross-view consistency](cross-view-consistency.md). After correction recheck the whole image for regressions, not just the reported defect.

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
