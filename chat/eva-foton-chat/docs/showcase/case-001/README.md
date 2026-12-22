# Case 001: Original photographs to two custom scenes

[Português brasileiro](README.pt-BR.md) · [Project overview](../../../README.md)

Five supplied original photographs, two custom scene briefs, and two recorded raster attempts under the **EVA Foton 2.0.2** protocol. Both scenes (`scene_001_v00` and `scene_002_v00`) were approved on their first attempt after Pass 1 overview and Pass 2 100%-crop inspection (`exact_mark_fidelity` and `mark_isolated_structure`). The JPEGs below are display exports; the original generation and audits refer to the native 8K PNG files.

<table>
  <tr><th>Original photograph</th><th>Scene 001 / v00</th><th>Scene 002 / v00</th></tr>
  <tr>
    <td width="25%" align="center"><img src="DEMO_001/original_001.jpeg" alt="Supplied original showing the object's exterior, emblem, microphone and cable" width="180"></td>
    <td width="37%" align="center"><img src="DEMO_001/img/run_002/scene_001_v00.jpg" alt="Selected first scene on a dark architectural stone stage" width="265"></td>
    <td width="38%" align="center"><img src="DEMO_001/img/run_002/scene_002_v00.jpg" alt="Selected second scene on a desk stand with cable exiting the microphone-side earcup" width="265"></td>
  </tr>
</table>

This is one documented execution, not a general success rate or an independent certification of every generated detail. The software remains white label: `DEMO_001` is an authorized demonstration sample, not a fixed brand, model, category, or default product. Visible source markings remain part of the depicted object; no product endorsement is implied.

## Request and execution environment

Executed in Antigravity with EVA Foton `2.0.2` using the Gemini API (`--api`, `--nano3`, `8K`, `2:3`) in `advanced scene custom` mode (`scene.json`), with one generation per case and no correction repetitions.

| Setting | Evidence |
|---|---|
| Profile, mode, strategy | `advanced scene custom` in the resolved request |
| Agent application | Antigravity (`2.0.2` workflow) |
| Raster backend | `gemini_api` (`input_ordering`: `references_before_prompt`) |
| Raster model | `gemini-nano-banana-3`, recorded in both attempt files |
| Requested delivery | Adapter class `8K`, aspect ratio `2:3` |
| Measured native PNG dimensions | `6656 × 9984` pixels for both attempts |
| Measured display JPEG dimensions | `6656 × 9984` pixels for both exports |
| Product sources | Five JPEG photographs, 199,215 bytes combined |
| Scene outputs planned / selected | 2 / 2, according to the final manifest |
| Attempts recorded | 2: one `v00` call per scene |
| External product research | None recorded |
| Release containing this case | 2.0.2 |

## Inputs and permitted transformation

The [complete custom brief](DEMO_001/scene.json) defines two scenes without people or hands:

1. **Obsidian Acoustic Monolith:** a dark architectural stone stage, controlled directional lighting, and a restrained crimson rim accent.
2. **Pro Esports Battlestation Desk:** a dark desk environment with a separate support stand and subdued background lighting.

The five originals establish the object's visible geometry purely by observed topology (without inferred commercial brand or edition naming): paired earcups, angular shell with tall rounded yoke column, glossy red notched band, glossy black lower band, articulated boom microphone with faceted rectangular capsule, ribbed black cable boot and braided cable exiting only the microphone-side earcup, transversely ribbed headband end blocks, flat metallic sliders, and oval red-dotted inner driver cover. The white angular W-shaped emblem is registered as a `surface_scoped_mark` confined to `outer_face_mic_side_earcup` with `preserve_exact_mark_design=true`. See [references](DEMO_001/sys/run_002/references.md), [inventory](DEMO_001/sys/run_002/inventory.json), and [global truth](DEMO_001/sys/run_002/product_truth.json).

**The brief explicitly requests cosmetic restoration.** Original cushions and headband padding show wear/peeling; the scene requests clean, intact matte dark-grey leatherette without changing shape, size, or seam position. Cosmetic restoration is not a default permission for other products.

| Original | Pixels | Main evidence | File |
|---|---|---|---|
| 001 | 576 × 1280 | Microphone-side exterior, emblem, accent, boom pivot, headband | [JPEG](DEMO_001/original_001.jpeg) |
| 002 | 576 × 1280 | Opposite inner cushion and red-dotted driver cover | [JPEG](DEMO_001/original_002.jpeg) |
| 003 | 576 × 1280 | Paired sliders, frontal counts, single cable exit | [JPEG](DEMO_001/original_003.jpeg) |
| 004 | 576 × 1280 | Rotated boom microphone and capsule geometry | [JPEG](DEMO_001/original_004.jpeg) |
| 005 | 1280 × 576 | Ribbed cable boot, braid, outer shell and emblem fragment | [JPEG](DEMO_001/original_005.jpeg) |

## Operational sequence and recorded results

1. Inventory the five originals and record SHA-256 hashes and measured dimensions.
2. Inspect all five originals, save pure-topology descriptions (`original_001.json`–`original_005.json`), and reconcile nine traceable global attributes in `product_truth.json` (including `surface_scoped_mark=true` on `mic_side_emblem`).
3. Complete `description_audit.json` and set `descriptions_conform=true` with `evidence_version=1`.
4. Save the resolved execution request, frozen settings, two planned scene items, and six-block prompts validated via `scripts/evidence.py --prompt`.
5. Reserve and generate `scene_001_v00` (`references_before_prompt` multimodal ordering), extract 100% native-pixel crops (`exact_mark_fidelity` + `mark_isolated_structure`) via `scripts/audit_regions.py --extract-crops`, audit both passes, and approve before starting `scene_002_v00`.
6. Reserve and generate `scene_002_v00`, extract 100% native-pixel crops, audit both passes (confirming cable exit on the microphone-side earcup and clean opposite earcup), and approve.

| Attempt | Outcome recorded in audit/manifest | Recorded finding | Display JPEG |
|---|---|---|---|
| `scene_001_v00` | Approved and selected | Both passes and 100% crops conformant | [5,551,030 bytes](DEMO_001/img/run_002/scene_001_v00.jpg) |
| `scene_002_v00` | Approved and selected | Both passes and 100% crops conformant (cable on microphone side) | [6,465,255 bytes](DEMO_001/img/run_002/scene_002_v00.jpg) |

## Verification performed for this documentation

The [verification record](verification.json) separates independently measured file properties from the recorded visual judgments:

- All five original hashes match the inventory; `scripts/evidence.py` (including `--prompt`) reports documentary conformity.
- Both native PNGs measure `6656 × 9984` pixels and match their manifest and audit SHA-256 hashes.
- Both display JPEGs decode at `6656 × 9984` pixels (`5,551,030` and `6,465,255` bytes).
- Both audits satisfy `audit_complete` and `audit_ready`.
- Recorded reservation-to-completion intervals are `52.837` and `57.007` seconds. `local_upscale_applied=false`, `native_resolution_verified=false`, `seed=null`.

## Package contents and provenance

| Location | Contents |
|---|---|
| [`DEMO_001/scene.json`](DEMO_001/scene.json) | Two complete custom scene briefs |
| [`DEMO_001/sys/run_002/json/`](DEMO_001/sys/run_002/json/) | Five pure-topology source descriptions |
| [`DEMO_001/sys/run_002/prompts/`](DEMO_001/sys/run_002/prompts/) | Both complete six-block raster prompts |
| [`DEMO_001/sys/run_002/requests/`](DEMO_001/sys/run_002/requests/) | Sanitized operation requests |
| [`DEMO_001/sys/run_002/attempts/`](DEMO_001/sys/run_002/attempts/) | Recorded call parameters, times, hashes, and delivery metadata |
| [`DEMO_001/sys/run_002/audit/`](DEMO_001/sys/run_002/audit/) | Both completed visual audits |
| [`DEMO_001/sys/run_002/manifest.json`](DEMO_001/sys/run_002/manifest.json) | Complete attempt history and selected native outputs |
| [`DEMO_001/sys/run_002/REPORT.md`](DEMO_001/sys/run_002/REPORT.md) | Delivery report for `run_002` |
| [`artifact-provenance.json`](artifact-provenance.json) | Normalization policy and original/published text hashes |
| [`CHECKSUMS.json`](CHECKSUMS.json) | SHA-256 hashes and byte sizes of the distributed files |

Heavy native PNGs and 100%-crop PNGs remain outside the Git distribution; their measured hashes, dimensions, and byte sizes are recorded in `verification.json`.
