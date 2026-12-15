# Gemini Image Model Selection

The generation backend and the image model are separate choices. `--api` selects and authorizes Gemini for the current request. Without a model option or a model in the execution JSON, it resolves to **`--nano3` automatically**. Model options never enable the API by themselves.

```text
$eva-foton studio --api
$eva-foton studio --api --nano3 --res 8K --ratio 2:3
$eva-foton advanced scene custom --api --nano2.1 --scene "scene.json" --res 4K --ratio 2:3
$eva-foton advanced ugc auto --api --nanopro --cases 2 --res 4K --ratio 9:16
$eva-foton studio --api --model gemini-nano-banana-3
```

## Editable aliases

The public [model catalog](gemini-models.json), checked against Google documentation on 2026-12-15, defines the shorthand flags and known resolution restrictions:

| Option | API model ID | Adapter resolution classes |
|---|---|---|
| `--nano3` (default) | `gemini-nano-banana-3` | 1K, 2K, 4K, 8K |
| `--nano2.1` | `gemini-nano-banana-2.1` | 1K, 2K, 4K |
| `--nano2` | `gemini-3.1-flash-image` | 1K, 2K, 4K |
| `--nanopro` | `gemini-3-pro-image` | 1K, 2K, 4K |

Official references: [image-model selection](https://aistudio.google.com/docs/image-generation#model-selection), [Nano Banana 3](https://aistudio.google.com/docs/models/gemini-nano-banana-3), [Nano Banana 2.1](https://aistudio.google.com/docs/models/gemini-nano-banana-2.1), and [Interactions API model support](https://aistudio.google.com/docs/interactions-overview#supported-models-agents). Availability and capabilities can change; the checked date is not an account-access guarantee.

The catalog is local JSON, not a Python switch or a closed list of accepted model IDs. Each entry has `model`, `resolutions`, and a documentation `source`; its key becomes a flag. To add a verified future alias, add an entry such as the following **illustrative shape**, substituting an actual provider ID and supported classes:

```json
{
  "nanoVERSION": {
    "model": "OFFICIAL_MODEL_ID",
    "resolutions": ["1K", "2K"],
    "source": "OFFICIAL_DOCUMENTATION_URL"
  }
}
```

Alias keys must be lowercase, start with `nano` followed by at least one letter/digit, and use only letters, digits, dots, and hyphens thereafter. The uppercase words above are placeholders, not executable values. Keep the `nano3` default mapping intact. Review capability changes against the official documentation instead of guessing from a version number. Nothing downloads or modifies the catalog automatically.

## Direct IDs and future models

`--model OFFICIAL_MODEL_ID` accepts a safe model identifier even when it is absent from the catalog. It also accepts an existing alias, such as `--model nano2.1`. This allows future models without editing Python. URLs, endpoint paths, whitespace, and query strings are rejected; the provider and API endpoint remain fixed.

This is forward-compatible selection, not a promise that every future model implements the current image request/response schema. A model must support this adapter's Gemini Interactions API raster request, PNG output, reference inputs, and requested delivery. Unknown IDs/capabilities are not silently certified; confirm them with the provider. Unsupported access or requests fail without switching to another model, making a second generation call, or reducing resolution. The adapter still enforces its five-reference/20 MB limits and measures the actual output.

## Contract, precedence, and resume

The resolved English execution contract has `generation_model`: a full API ID for `gemini_api`, and null for `native`. It is independent of standard/Advanced profile and works in every mode. A partial configuration can contain:

```json
{
  "generation_model": "gemini-nano-banana-2.1",
  "delivery": {"resolution": "4K", "aspect_ratio": "2:3"}
}
```

Use that configuration with `--api`. Precedence is automatic Nano Banana 3, then execution JSON, then one explicit model selector. Supplying multiple different selectors is an error. A saved model never authorizes API access: without current `--api`, JSON backend/model selection resolves to native/null; explicit model flags without `--api` are refused. Personal credential configuration does not override the run's resolved model or change the automatic default.

Known model/delivery conflicts, such as `--nano2.1 --res 8K`, are refused before credentials or a raster reservation. Choose a supported pair explicitly; no automatic downgrade occurs. All five adapter ratios remain available with each cataloged model's supported classes.

The executor sends `generation_model` in the API payload, records the ID in attempt metadata, and freezes it with the contract hash and other settings in `image_settings.json`. Changing models during an existing run is refused. Resume with `--api` and the same resolved model/contract; request a separate run explicitly when changing the model, without resetting or hiding prior attempts. Source evidence, exclusive ownership, both audits, approved selections, and v00-v03 remain mandatory.

The bundled Case 001 is a historical documentation snapshot. It retains the original recorded model and is not rewritten to appear to have used these newly added selection flags. This implementation was validated locally with mocked calls; no comparison of live model quality or new paid API test is claimed.
