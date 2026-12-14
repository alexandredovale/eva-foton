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
Product {SKU}, exclusively according to original references {SOURCES}.
Individual source description: {INDIVIDUAL_JSON}.
Nonredundant global evidence: {GLOBAL_JSON}.
Mandatory criteria and applicable SKU invariants: {CRITERIA_AND_INVARIANTS}.
Actual attachment order, view/detail roles, target surfaces, and anchors:
{REFERENCE_ROLES_BY_REGION}.
Literal product inscriptions: {UNCHANGED_SOURCE_LITERALS}.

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
Source limitations: {LIMITATIONS}.
Official artwork and its source relationship: {ARTWORK_OR_NOT_APPLICABLE}.
Previous defects requiring correction: {DEFECTS_OR_NONE_FOR_V00}.
```

Fill placeholders only with confirmed evidence or authorized creative direction. Keep all six blocks in every mode. For view/detail propagation follow [cross-view consistency](cross-view-consistency.md). After correction recheck the whole image for regressions, not just the reported defect.

## Premium execution by mode

Standard/Advanced studio use refined controlled lighting and a clean neutral background. Scene mode places the product in an authored environment without people. UGC keeps a natural, spontaneous, smartphone-like visual language, available-light plausibility, and ordinary texture; premium means convincing execution, not glossy studio production. Lifestyle shows a person using or interacting with the product in a real-looking setting with professional photographic production. Hands touching, opening, or operating can be directed through `action` in UGC or Lifestyle. Respect source-supported use and physical continuity.
