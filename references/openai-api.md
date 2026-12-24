# Optional OpenAI Image API Integration

`--openai` selects the configured OpenAI Image API for the current request and authorizes its calls and the transmission of the supplied references to OpenAI. It is the OpenAI counterpart of `--api` (Gemini); the two flags are mutually exclusive. Without either flag, the skill uses the native/local image generator. Personal configuration, a saved request JSON, or a model option alone never selects a paid API. Keep backend/provider/model fixed within a started run; quota, authentication, organization-verification, or service failures never authorize automatic provider switching or retries.

The built-in image tool of Codex is a native generator, not this adapter: it runs inside Codex and counts toward Codex usage. This adapter uses the user's own OpenAI API key and API pricing.

## Installation and secrets

Configure the key privately once, in an interactive terminal:

```text
python scripts/install.py --configure --provider openai
python scripts/generate_image.py --check --provider openai
```

The key is entered with hidden input and stored outside the package in `~/.config/eva-foton/openai-settings.json`, protected by Windows user DPAPI or Unix file mode 0600. The Gemini settings in `~/.config/eva-foton/settings.json` are separate and unchanged. Keys use the OpenAI format beginning with `sk-`. Never place a key in chat, arguments, examples, source files, metadata, or reports. Saving configuration makes no paid call. `--check --provider openai` reads only public settings and reports whether a credential is configured; it does not decrypt or display the key, test account/model access, or generate an image. OpenAI may require API Organization Verification before GPT Image models can be used; that is an account setting, not something this skill can complete.

## Models

The automatic model with `--openai` is `gpt-image-2.6-sunburst`, the documented default for a new image edit. Select another model with one catalog flag or `--model OFFICIAL_MODEL_ID`, which requires `--openai` in the same invocation:

| Option | API model ID | Adapter resolution classes |
|---|---|---|
| `--gpt2.6-sunburst` (default) | `gpt-image-2.6-sunburst` | 1K, 2K, 4K |
| `--gpt2.6-flare` | `gpt-image-2.6-flare` | 1K, 2K, 4K |
| `--gpt2.5-sunburst` | `gpt-image-2.5-sunburst` | 1K, 2K, 4K |
| `--gpt2.5-flare` | `gpt-image-2.5-flare` | 1K, 2K, 4K |

The editable [OpenAI model catalog](openai-models.json) was checked against the official [models list](https://developers.openai.com/api/docs/models), [image edit reference](https://developers.openai.com/api/reference/resources/images/methods/edit), and [deprecations](https://developers.openai.com/api/docs/deprecations) on 2026-12-24. Sunburst favors detailed editing; Flare favors speed. Retired models such as `gpt-image-1`, `gpt-image-1.5`, and `gpt-image-1-mini` are not cataloged. Alias keys start with `gpt`; Gemini aliases start with `nano`. A cataloged model of one provider is refused with the other provider's flag. A direct future ID is accepted syntactically, without assuming access or compatibility with this request schema.

## Delivery

OpenAI accepts explicit sizes whose edges are multiples of 16 and at most 3840 pixels, with 655,360 to 8,294,400 pixels in total. There is no 8K class: `--openai --res 8K` is refused before credentials or a reservation, with no automatic downgrade. The adapter maps each class and ratio to one exact size:

| Ratio | 1K | 2K | 4K |
|---|---|---|---|
| 1:1 | 1024x1024 | 2048x2048 | 2880x2880 |
| 3:2 | 1536x1024 | 2496x1664 | 3504x2336 |
| 2:3 | 1024x1536 | 1664x2496 | 2336x3504 |
| 16:9 | 1536x864 | 2560x1440 | 3840x2160 |
| 9:16 | 864x1536 | 1440x2560 | 2160x3840 |

OpenAI documents sizes above 2560x1440 as experimental for GPT Image 2.5. Quality is left at the provider default (`auto`); seed is unsupported. Measure actual output bytes; a dimension or ratio mismatch remains `rejected_resolution`.

## One reserved raster attempt

All evidence, contract, ownership, lock, reservation, audit, and resume rules of the [Gemini API adapter](gemini-api.md#one-reserved-raster-attempt) apply unchanged. The execution request must contain `generation_backend="openai_api"`, resolved from `--openai`. The raster request has the same shape and is run with the same command:

```text
python scripts/generate_image.py --root AUTHORIZED_ROOT --request SKU/sys/RUN/requests/studio_001_v00.json
```

The adapter makes one synchronous HTTPS POST to `https://api.openai.com/v1/images/edits` with `Authorization: Bearer` and a JSON body: `model`, the English `prompt` (at most 32,000 characters), `images` with one to five references as base64 data URLs, the exact `size`, `output_format="png"`, and `n=1`. There is no polling and never a second call for the same reservation. The returned `data[0].b64_json` PNG receives the same EVA Foton metadata, JPEG metadata copy, and `ITEM_vNN.md` audit. No headers, keys, raw responses, or provider error bodies are recorded. Errors preserve and consume their reservation; uncertain outcomes require reconciliation before proceeding.
