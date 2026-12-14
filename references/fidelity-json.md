# Product Fidelity: Original Photographs to English JSON

Apply this white-label protocol to any product. Inspect every original whole and in relevant close-ups. Do not analyze without vision, invent unreadable content, estimate physical measurements from appearance, or treat generated images as primary evidence. Record hashes and pixel dimensions only when measured; unknown values remain null with explicit limitations. Base64 is optional and must round-trip to the exact original bytes/hash when included.

## Source precedence and extraction

Original photographs control observable structure, geometry, counts, placement, proportions, sections, joints, articulation, color, material appearance, texture, finish, inscriptions, logos, and symbols. Official supplied artwork may clarify graphic design; photographs still determine its position, relative size, surface, and color. Supplied documentation can establish technical facts only with provenance. Similar products or general category knowledge never change this SKU's identity.

Preserve source text literally in its original language. English field names and descriptions must not translate labels, warnings, scales, panel legends, logos, or other product inscriptions. Distinguish the exact transcription from an English explanation of its role. Preserve spelling, accents, numbers, units, order, artwork, and typography. Record whether content is complete, partial, or unreadable; do not complete a cropped inscription without another identified source.

Identify product components and assemblies with stable IDs and parent/child links when supported. For repeated components record total confirmed count, confirmed count per assembly, each visible instance, completely/partly visible counts, confirmed hidden counts, and the source and visibility of each value. Do not aggregate away an instance error, count reflections as parts, infer absence from occlusion, average counts, or transfer counts from another SKU.

For every observable surface/component record shape, contour, planes, linearity/curvature, relative thickness/proportions, sections, holes/grooves, joints, fasteners, continuity, alignment, spacing, supported open/closed states, color, brightness, roughness, grain, relief, brushing direction, graphic elements, and relevant differences between similar pieces. Separate physical texture from reflections, shadows, capture noise, dirt, and unrelated surroundings. Attribute industrial materials, functions, dimensions, or calibrated camera geometry only when supplied evidence establishes them.

Record the functional front, operator side, and control position when confirmed. Camera-facing is not necessarily operator-facing. Scenes must retain controls on the supported operating side. Track movable states separately from permanent markings. Preserve official symbols rather than replacing them with similar icons or guessed fonts.

## Individual plus global reconciliation

Create one `original_NNN.json` per original. Preserve extraction versions, then consolidate `product_truth.json` once without redundant shared values. Audit each individual description against the global record in `description_audit.json`, resolve omissions and factual conflicts, and consolidate the individual files to retain view-specific information and global links. Version corrections instead of overwriting earlier evidence.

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

Validate JSON syntax, source/hash correspondence, Base64 when present, counts per instance, textures, graphic elements, literal inscriptions, and all critical criteria against the originals. Valid syntax alone is not visual correctness. Set `descriptions_conform=true` in `progress.json` and `description_audit.json` only after reconciliation. Run `scripts/evidence.py` under exclusive SKU ownership before the raster call; the API adapter repeats it under its own lock.

Generation and auditing consume the individual plus global records and pertinent original attachments. Preserve mandatory attributes in the full six-block prompt. After each output/correction compare the whole image and enlarged details against originals. Text and graphics propagated from a close-up also require regions from the integral output at 100%, checked for literal content separately from artwork and layout. Knowing what should be written or having a correct JSON does not prove the pixels. Record unresolved mandatory criteria as unverified and do not approve them. Retain v00-v03 and complete history; at the limit report pending/rejected status honestly.
