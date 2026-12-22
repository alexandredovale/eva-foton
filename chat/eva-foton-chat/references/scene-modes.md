# Scene Modes: Scene, UGC, and Lifestyle

Internal agent reference. Users attach original photos and give scene direction in the conversation; internal paths, RUN identifiers, artifacts, and helpers are agent-managed and are never user setup tasks. These are modes of EVA Foton Chat, not separate skills. Studio remains the automatic standard. Advanced offers custom or autonomous direction for the following distinct photographic results:

| Mode | Visual contract | People and interaction |
|---|---|---|
| `scene` | Audited product in an authored environment, with premium photographic execution. | No people or human hands present. |
| `ugc` | User Generated Content style: natural, spontaneous, smartphone-like, believable available light, and restrained production. Premium execution preserves this visual language. | Optional people; observation or supported interaction can be requested. |
| `lifestyle` | Professionally produced product-in-use photography in a real-looking setting. | A person uses or interacts with the product. A hands-only supported action can satisfy the interaction without showing a face. |

UGC is a visual style here, not a claim that an actual customer created the generated image. Do not invent testimonials, endorsements, performance results, or real-user provenance. Premium UGC must not be transformed automatically into glossy studio photography. Lifestyle can use deliberate professional lighting and art direction while retaining physical plausibility and exact product identity. Opening a cover, touching a surface, or operating a control belongs in `action` when supported; it does not create another mode.

## Custom and auto

```text
$eva-foton-chat advanced scene custom --res 4K --ratio 16:9: follow the attached brief
$eva-foton-chat advanced ugc custom --res 4K --ratio 9:16: follow my scene description
$eva-foton-chat advanced lifestyle custom --ratio 3:2: follow the attached scene JSON
$eva-foton-chat advanced ugc auto --cases 3 --res 4K --ratio 9:16
$eva-foton-chat advanced lifestyle auto --cases 2 --res 4K --ratio 2:3
```

`custom` follows supplied text, English contract fields, a scene JSON, or a mixture; the agent resolves any contradiction before generation. `auto` explicitly delegates authoring the requested number of evidence-grounded creative briefs, honoring partial constraints and premium execution. Missing creative details delegated by auto are authored by the AI; missing technical product facts are not invented. Read [execution contract](execution-contract.md) for the case schema and readiness requirements.

In all three auto modes, follow [material-aware case authorship](execution-contract.md#material-aware-case-authorship-auto-only): resolve the existing case `direction.lighting`, camera, and material restrictions from approved observations before saving/freezing the contract. Retain scene, style, people, and action from the existing authorized mode/brief planning. Carry shared constraints into each case and keep unsupported optional values null. The selected case then supplies the same decisions to the six-block prompt; do not reselect lighting during compilation or merge a competing default recipe.

For scene mode, do not add people/hands; if the user wants human interaction, resolve the appropriate UGC or Lifestyle request. Lifestyle must contain a supported interaction, not simply a person standing near a product. UGC can be people-free. For every mode, check product/scene scale relations, operator access, supported state, anatomy when relevant, contact, shadows, reflection, support, occlusion, framing, and original graphics.

Custom files attached in the conversation are staged by the agent and consumed directly, with their original bytes, internal path, and hash freeze preserved. The user never supplies a filesystem path. Follow [custom scene file direction](execution-contract.md#custom-scene-file-direction): material/lighting presentation must fit the supplied scene, camera, style, and composition.

## Product truth versus scene direction

Original inventoried photos, individual descriptions, and `product_truth.json` continue to control product geometry, components, color, textures, literal inscriptions, logos, symbols, and permitted states. Generated studio images do not replace primary sources. Creative direction controls surroundings, people when allowed, action, camera, lighting, atmosphere, and visual restrictions. Resolve conflicts in favor of supported identity rather than rewriting truth to fit the scene; document unresolved use/state limitations.

The execution request owns resolution/ratio. The scene JSON needs no width, height, or delivery resolution. Embedded scene suggestions do not override the configured generator or explicit execution parameters. The package starts at 4K/3:2; a case delivered in 4K/2:3 does not redefine that default. Actual pixels are measured.

## Execution and audit

Inspect and reconcile all originals before planning/generation; preserve `evidence_version=1` and `descriptions_conform=true`. Use a separate authorized RUN for a new scene batch, retain the studio run, and save the English execution contract, original request/reviewed translation, creative plan, prompts, hashes, and actual reference order under support. Do not modify original bytes or product truth to accommodate art direction.

Source descriptions cover every original; output items follow the explicit plan and use `scene_NNN`, `ugc_NNN`, or `lifestyle_NNN` IDs with matching types. The native reservation helper validates English contracts and evidence before reservation. It does not interpret a scene JSON automatically: the agent compiles the selected direction into the complete English prompt with unchanged product literals. Autonomous plan IDs/count and confirmed evidence links must match planned items exactly.

Pass 1 checks mode/brief adherence and whole-scene physical coherence against originals plus direction. Pass 2 checks all visible product invariants against the original close-ups, individual/global descriptions, and full-resolution output regions. Scene criteria cite the authored brief; product criteria cite primary evidence. Correct product details do not compensate for impossible interaction; a convincing scene does not compensate for a changed product. Mandatory unresolved criteria block approval. `audit_ready` is documentary, not automatic visual certification.

Use internal region comparisons only when their comparability conditions actually hold; perspective/light changes do not justify declaring pixel alignment or controlled lighting. Preserve exclusive ownership, atomic writes, v00-v03, cumulative history, measured delivery, and separate mode metrics. Report partial outcomes honestly.

## White-label documented case

For a complete distributable example, see [Case 001](../docs/showcase/case-001/README.md): five original photographs, two custom scenes at measured 6656 × 9984 pixels, and two `v00` attempts approved on first call using pure-topology descriptions, `surface_scoped_mark`, `references_before_prompt`, and 100%-crop auditing (`exact_mark_fidelity` + `mark_isolated_structure`). The JPEGs and all normalized text records are included. The brief explicitly requests cosmetic restoration; this is not a default permission for other products. This single case demonstrates the workflow, not a general success rate.
