# Cross-View Detail Consistency

Internal agent reference for EVA Foton Chat. Inputs are photographs/briefs attached in the conversation; delivery is in that conversation. Any paths, JSON files, SKU/RUN identifiers, locks, or Python commands below are internal runtime details managed by the agent, never folders or commands the user must provide.

Extend the existing propagation of same-SKU geometry, components, per-set/per-instance counts, articulation, observable materials, and textures with explicit text/symbol/graphic reference roles. This applies to studio, scene, UGC, and Lifestyle. Keep the package white-label and preserve original-language product inscriptions literally.

## Known content and target-view readability

A target surface can be visible while its inscriptions are unreadable because of distance, focus, reflections, or resolution. This differs from an occluded surface or content unknown in all sources. Confirm content from the original where it is legible; bind it in the global record to that source's region/hash. Keep the target source's local reading limitation and link applicable `critical_features` through `referenced_global_attributes`, `global_attribute_id`, and `inherited_sku_invariants`, without duplicating global values. A criterion's `verifiable_in_this_photo=false` describes that source, not global ignorance or an exemption from checking the output.

Confirm same component/surface/variant/revision using observable anchors: contour, cutouts, fixings, control positions, and neighboring components. Similar category is insufficient. Conflicts and uncertain correspondences remain pending instead of being resolved silently.

| Reference | Controls |
|---|---|
| Target view | Framing, placement, perspective, relative scale, occlusion, and confirmed movable state; scene composition also follows the authorized brief. |
| Original close-up | Confirmed literal content, artwork, distribution, order, colors, proportions, and spatial relationships on the corresponding surface. |
| Other relevant originals | Structural continuity, surface correspondence, invariants, and visibility limitations. |

A close-up does not change the whole object's angle. Separate permanent markings from knobs, pointers, or articulations: do not transfer a different movable state automatically. An uncertain mandatory state remains unresolved.

## Preparation and raster direction

Select the best source per attribute using legibility, focus, reflections, and coverage. One source need not be best for everything. Consolidate literal inscriptions, accents, units, scale order, symbol design, proportions, orientation, and observed spacing in the global record. A correct transcription does not prove typography; do not guess fonts or replace artwork with translated/typed text.

In the full prompt and `references.md`, record the view source, detail sources/hashes, global attribute IDs, source/target regions, correspondence anchors, and actual attachment order. The model may not receive filenames, so bind roles to attachment indices too. Regions can be described visually; numeric coordinates require actual measurement and an identified coordinate system. Do not invent a calibrated projection.

Attach the target original and pertinent original close-ups within the generator's total reference/payload limits. Prioritize coverage of mandatory details. Record an unmet limit before calling rather than pretending that a textual citation is an attached image. Integrate content/artwork into the correct surface's perspective, scale, curvature, lighting, material, and occlusion. Do not paste a frontal graphic plate over an oblique surface or transfer the close-up's reflections.

Use these instructions inside the existing OBJECT, COMPOSITION, and RESTRICTIONS blocks:

```text
Attachment {VIEW_INDEX}, {VIEW_SOURCE}, defines view and product state.
Attachment {DETAIL_INDEX}, {DETAIL_SOURCE}, defines confirmed attributes
{ATTRIBUTE_IDS} confined strictly to target surface {SURFACE}, matched by
anchors {ANCHORS}.
Unreadability in the wide original does not authorize invented or
simplified content. Preserve literal source-language text and the exact
original logo/emblem artwork, order, proportions, and layout unaltered on
{SURFACE}. Integrate them into target perspective, scale, material, light,
and occlusion without allowing any recognizable mark on {SURFACE} to pull
adjacent or global structural sub-assemblies toward pretrained brand or
edition priors. Preserve movable state according to {STATE_SOURCE}. Do not
enlarge markings or reveal hidden areas.
Documented limitations: {LIMITATIONS}.
```

JSON preserves confirmed content/relationships; original image attachments carry visual design. Neither alone guarantees exact output pixels. The agent passes the saved prompt and original references to the native tool. Neither the transport helpers nor the tool invocation perform deterministic registration, texture projection, or graphic compositing.

## Integral-output audit

Keep both audit passes. Pass 1 checks structural integration and perspective. Pass 2 opens the integral output and checks propagated regions and revision-defining sub-assemblies at 100%, one image pixel per display pixel, against the detail source. Store support crops linked to source/output hashes (using `scripts/audit_regions.py --extract-crops` when Pillow is available). When a recognizable brand mark or emblem is present, inspect an `exact_mark_fidelity` crop pair (verifying zero alteration to the original logo/emblem design) separately from `mark_isolated_structure` crop pairs (excluding the brand emblem whenever spatially separable so sub-assembly topology is compared without gestalt brand-prior bias). Additional enlargement can expose pixels but cannot recover missing information; do not use generative super-resolution on evidence crops.

Each check identifies criterion/global attribute, detail source, output region, method, and result. Separate literal content from design/layout, and separate exact mark fidelity from surrounding structural topology. Reject verifiable changed letters, translated inscriptions, invented text, reordered scales, substituted or altered logos/symbols, simplified graphics, wrong-surface application, and `prior_variant_drift` where a sub-assembly reverts to an earlier or more common pretrained edition associated with a visible mark. Use the existing defect taxonomy. A convincing thumbnail, correct description, or prior knowledge of the expected text does not approve the raster.

4K describes the whole frame, not the pixels allocated to every inscription. Assess reading at actual regional scale without a universal pixel threshold. If insufficient, record `unverified`, region, and cause; mandatory unresolved criteria block approval. Do not lower requirements after seeing the result or change delivery/framing without authorization. Corrections reinforce the reference and defect while rechecking all invariants and the complete image; preserve v00-v03 and history.

The [real-photo evaluation procedure](verifiable-audit.md#real-photo-evaluation-procedure) includes this wide/detail challenge with identical reference sets across compared conditions. Unreadable outputs are not successes, and no generation improvement is claimed before measuring new samples.
