# EVA Foton: Algorithmic Evidence for Images

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25129444.svg)](https://doi.org/10.5281/zenodo.25129444)

**Version:** 2.0.0. **License:** [Apache 2.0](LICENSE). **Ecosystem:** [EVA: Evidence Algorithm](https://github.com/alexandredovale/eva).

EVA Foton is a white-label application and skill for extracting, reconciling, and auditing product evidence across original photographs. Photographs define the object; the generator creates pixels under an evidence-driven workflow. The package contains no fixed product brand/model, customer photographs, or embedded credentials.

## Automatic standard operation

Invoke `$eva-foton` with the product directory or original photographs. Standard studio processing runs automatically, without a mode selection, JSON configuration, installer, or API key. Its explicit equivalent is:

```text
$eva-foton studio --res 4K --ratio 3:2
```

Without `--api`, use the environment's native image generator, even when an API key is saved. For the optional [Gemini API path](references/gemini-api.md), configure the key once with `INSTALL.cmd` or `scripts/install.py`, then invoke:

```text
$eva-foton studio --api --res 4K --ratio 3:2
```

`--api` selects and authorizes the configured Gemini API for that request; no additional authorization phrase or manual execution commands are needed. It works with standard and all Advanced modes, including auto/custom strategies. The initial delivery defaults are 4K and 3:2; explicit requests and configured generator settings take precedence. Requested resolution is checked against the actual output bytes.

## Advanced execution

One skill accepts structured options, editable JSON, natural language, or a mixture:

```text
$eva-foton advanced studio --res 4K --ratio 1:1 --lighting "Soft directional studio light"
$eva-foton advanced ugc custom --config "request.json" --ratio 9:16
$eva-foton advanced ugc auto --res 4K --ratio 9:16 --cases 3
```

`studio` preserves studio presentation. `scene` places the product in an environment without people. `ugc` supports natural, spontaneous UGC language with premium advertising execution; `lifestyle` shows human use or interaction with professional production. For scene, UGC, and Lifestyle modes, `custom` follows user direction and `auto` delegates creative scene planning to the AI using audited product evidence. The AI then executes the requested cases within the authorized generation scope. Automatic scene planning does not invent product attributes, claims, capabilities, or testimonials.

Supported resolution classes are `1K`, `2K`, `4K`, `8K`; supported adapter ratios are `1:1`, `3:2`, `2:3`, `16:9`, `9:16`. Scene descriptions do not require delivery dimensions. See [HOW_TO_USE.md](HOW_TO_USE.md) for all supported command families, options, delivery combinations, and conflict rules; see the [execution contract](references/execution-contract.md) for the normalized schema.

## Multilingual users; unchanged product inscriptions

The skill understands requests in the user's language and preserves their original wording. Before execution, the agent prepares and reviews an equivalent English operational layer. This translation applies to instructions, never to product inscriptions: labels, scales, logos, warnings, and other source text retain their original language, spelling, artwork, and placement. A request in Portuguese or Spanish can therefore drive an English operational prompt while the photographed product's text remains exactly as evidenced.

## Evidence pipeline

```text
Original photographs and measured hashes
  -> individual source descriptions
  -> product_truth.json with traceable shared attributes
  -> description_audit.json and descriptions_conform=true
  -> cross-view detail references and a six-block prompt
  -> reserved native generation or explicitly authorized Gemini API call
  -> two-pass visual audit and full-resolution region inspection
  -> incremental manifest selection and REPORT.md
```

Keep counts per set and every visible instance, geometry, articulations, materials, textures, inscriptions, symbols, and graphics. A clearer close-up can define content and artwork on a corresponding visible surface in a wider view. Reference roles and actual attachment order are explicit; the target view retains perspective, placement, occlusion, and movable state. See [cross-view consistency](references/cross-view-consistency.md).

Every output requires visual inspection. v00 permits up to three corrections, v01-v03, with complete history. Reservations and errors consume attempts. Valid JSON, a high-resolution label, matching hashes, or a convincing preview do not independently establish product fidelity.

## White-label scene observation

An audited object was inserted into a JSON-directed scene with human interaction and UGC photographic language. Its execution report records one output approved at v00, in class 4K and ratio 2:3; the PNG dimensions were independently checked as 3328 x 4992 pixels. This is an observed result for that case, not a general success rate. The source comparison was not repeated during the documentation review. See [scenes and UGC](references/scene-modes.md). The public record includes no product category, brand, model, identifying path, or execution date.

## Package and verification

- [SKILL.md](SKILL.md): complete skill instructions and automatic standard routing.
- [HOW_TO_USE.md](HOW_TO_USE.md): command combinations and option reference.
- [Execution contract](references/execution-contract.md): Advanced, translation, and autonomous planning.
- [Fidelity JSON](references/fidelity-json.md), [art direction](references/art-direction.md), [output contract](references/output-contract.md), and [verifiable audit](references/verifiable-audit.md): evidence, generation, auditing, and resume requirements.
- `scripts/request_contract.py`: local parameter normalization; no AI translation, scene authorship, or generation calls.
- `scripts/inspect_files.py`, `scripts/evidence.py`: read-only inventory/integrity and evidence validation using Python 3.11+ standard library.
- `scripts/generate_image.py`, `scripts/configuration.py`, `scripts/install.py`: optional Gemini API integration and protected personal configuration.
- `scripts/audit_regions.py`, `scripts/benchmark.py`: optional Pillow region comparisons and seven-case synthetic checks. No automatic dependency installation, OCR, or C2PA.
- `examples/`: English Advanced request templates. Their null creative fields are intentionally editable.

Maintainer regression checks are run locally with isolated directories, mocked calls, and no personal credentials or external APIs; their test directory is excluded from the published version. The user-facing synthetic comparator benchmark does not measure performance on real photographs. The evaluation reference describes real-photo cases, repeated blinded audits, coverage, false positives/negatives, and agreement.

The canonical package, public contracts, filenames, and operational documentation are English; Brazilian Portuguese reading editions [README.pt-BR.md](README.pt-BR.md) and [HOW_TO_USE.pt-BR.md](HOW_TO_USE.pt-BR.md) mirror README and HOW_TO_USE while preserving executable commands. Product literals and original multilingual user inputs remain unchanged as evidence. This version applies to new runs only and includes no previous-format compatibility or migration layer.

## License

Distributed under the [Apache License 2.0](LICENSE). Copyright (c) 2026 Alexandre do Vale Brostel. See [NOTICE](NOTICE). Citation metadata is provided in [CITATION.cff](CITATION.cff).
