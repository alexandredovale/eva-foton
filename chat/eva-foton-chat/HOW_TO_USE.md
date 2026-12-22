# Using EVA Foton Chat

Version: 2.0.3. Candidate: `chat-v2.0.3-rc.2`; live-host approval is pending.

## Start in the conversation

Install EVA Foton Chat through the platform's supported skill/plugin interface. In a conversation, select the skill, attach the original photos of the same product, and send:

```text
Use EVA Foton Chat on these attached photos.
```

The agent handles evidence, generation, visual audits and continuation records internally. You do not supply a product directory, create folders, run terminal commands or register an API key. The generator is the native tool available to that conversation. Different products must not share evidence; clarify grouping when necessary.

Standard studio is automatic: neutral background, faithful materials, premium photographic presentation, and one planned result per selected original. The initial delivery is 4K and 3:2 unless your explicit choice or an identifiable configured generator preference resolves otherwise before processing starts. Required source details propagate between corresponding views without revealing hidden construction.

## Describe the result you want

| Mode | Presentation | Example chat request |
|---|---|---|
| Studio | Neutral background without scenery, props or people. | Use EVA Foton Chat on these photos in studio. |
| Advanced studio | Studio with your supported light, camera, framing or photographic style. | Use EVA Foton Chat in advanced studio, with soft directional light and complete framing. |
| Scene | Product in an environment, without people or hands. | Use EVA Foton Chat with a calm editorial setting, without people. |
| UGC | Natural, spontaneous, smartphone-like visual language; people optional. | Use EVA Foton Chat to create two automatic UGC scenes, without people. |
| Lifestyle | Professional product-in-use photography with supported human interaction. | Use EVA Foton Chat in lifestyle, showing a supported hands-only interaction. |

For `custom`, write the scene directly in your message or attach your scene JSON with the photos. State which attachment is the brief. Its description controls scene, style, camera, framing, action and restrictions; the agent preserves the original and resolves conflicts before generation. A JSON file is optional, and no filesystem path is requested.

For `auto`, explicitly delegate the requested number of distinct scenes. The agent authors them after reconciling product evidence, honors your partial constraints, and keeps unsupported product characteristics unknown. The case count is the number of scenes, not a new correction budget. Custom direction and automatic authorship are not combined for the same case.

You may describe style, lighting, a supported camera direction, framing, people and action in ordinary language. An unfamiliar view does not authorize inventing the unseen side. Studio remains neutral; an environment resolves to scene, UGC or Lifestyle. Scene has no people; UGC can be people-free; Lifestyle requires supported use or interaction. Premium presentation retains each mode's photographic language.

## Optional invocation syntax

Natural language is sufficient. Where skill mentions support it, these are equivalent optional forms in the chat, not terminal commands:

```text
$eva-foton-chat
$eva-foton-chat studio --res 4K --ratio 3:2
$eva-foton-chat advanced studio --lighting "Soft directional light"
$eva-foton-chat advanced ugc auto --cases 2 --ratio 9:16
$eva-foton-chat advanced lifestyle custom
Follow the scene description attached to this message.
```

The platform may use `/` or `@` to select the same skill. `standard` and `advanced` are profiles; `studio`, `scene`, `ugc` and `lifestyle` are modes. Auto/custom belong to scene-based modes. Omitting a scene strategy means custom unless you explicitly delegate authorship. Standard accepts delivery choices; creative studio direction belongs to Advanced. Contradictions remain pending instead of being silently overridden.

## Delivery choices

You can request a resolution class (`1K`, `2K`, `4K`, `8K`) and aspect ratio (`1:1`, `3:2`, `2:3`, `16:9`, `9:16`) in your message. These are core delivery contracts, not a promise that every native tool supports each pair. Actual returned bytes are measured. Known unsupported choices block generation; there is no silent downgrade, model switch or upscale to claim compliance.

| Ratio | 1K minimum | 2K minimum | 4K minimum | 8K minimum |
|---|---|---|---|---|
| 1:1 | 1024 x 1024 | 2048 x 2048 | 4096 x 4096 | 8192 x 8192 |
| 3:2 | 1248 x 832 | 2496 x 1664 | 4992 x 3328 | 9984 x 6656 |
| 2:3 | 832 x 1248 | 1664 x 2496 | 3328 x 4992 | 6656 x 9984 |
| 16:9 | 1344 x 756 | 2720 x 1530 | 5440 x 3060 | 10880 x 6120 |
| 9:16 | 756 x 1344 | 1530 x 2720 | 3060 x 5440 | 6120 x 10880 |

The execution request controls delivery. A scene description does not silently replace those settings. Changes after processing starts require an explicitly requested new processing with those changes; they do not reset an unresolved attempt.

## Evidence, corrections and what you receive

The agent inspects every selected original, reconciles common facts and unknowns, and prepares traceable criteria before generation. Your wording is preserved and reviewed operational instructions are prepared in English. Product inscriptions, original logos and artwork stay exactly as photographed in their original language and on the corresponding surfaces. Brand familiarity cannot replace the object's structural revision.

Each returned image requires both a whole-image audit and detail/identity audit. Fine text, marks and revision-defining structures are inspected in full-resolution regions. A convincing preview or valid JSON is not approval. Missing mandatory evidence or unreadable required details block selection.

Each planned output permits an initial v00 and at most three corrections, v01-v03. Failed or uncertain called/reserved attempts count; unknown outcomes are reconciled before another generation. Approved outputs are not regenerated. Corrections recheck the whole image and all invariants.

Receive approved photographs in the conversation, approved/planned counts, measured dimensions and limitations, plus a downloadable audit/continuation checkpoint when the host supports file delivery. Rejected or unverified work is not counted as approved. The agent maintains locks, prompts and history internally; it does not ask you to organize product folders.

## Continue later

In the same conversation, ask to continue. If the session lost its internal files, attach the latest checkpoint and ask to resume it. The agent verifies sources, original contracts, consumed attempts, approvals and pending outcomes before continuing. Conversation memory alone cannot restore missing evidence. A previous checkpoint remains traceable; the current name does not reset its history.

If the host cannot provide native generation, exact attachment/result bytes, full-resolution visual inspection, Python/Pillow or internal storage, the skill reports the concrete blocker. It does not ask you to install a local development environment, fabricate verification or reduce fidelity controls. The local edition's API setup remains separate from Chat.
