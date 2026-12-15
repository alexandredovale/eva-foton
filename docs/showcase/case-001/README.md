# Case 001: Original photographs to two custom scenes

[Português brasileiro](README.pt-BR.md) · [Project overview](../../../README.md)

Five supplied original photographs, two custom scene briefs, and three recorded raster attempts. The run selected the first scene at v00 and the second at v01 after rejecting a cable-placement defect. The JPEGs below are the user's supplied display exports; the original generation and audits refer to PNG files.

<table>
  <tr><th>Original photograph</th><th>Scene 001 / v00</th><th>Scene 002 / v01</th></tr>
  <tr>
    <td width="25%" align="center"><img src="DEMO_001/original_001.jpeg" alt="Supplied original showing the object's exterior, emblem, microphone and cable" width="180"></td>
    <td width="37%" align="center"><img src="DEMO_001/img/run_001/scene_001_v00.jpg" alt="Selected first scene on a dark architectural stone stage" width="265"></td>
    <td width="38%" align="center"><img src="DEMO_001/img/run_001/scene_002_v01.jpg" alt="Selected corrected second scene on a desk stand" width="265"></td>
  </tr>
</table>

This is one documented execution, not a general success rate or an independent certification of every generated detail. The software remains white label: `DEMO_001` is an authorized demonstration sample, not a fixed brand, model, category, or default product. Visible source markings remain part of the depicted object; no product endorsement is implied.

## Request and execution environment

The user reported running this invocation in Antigravity with **Gemini 4 Hydrogen Medium** as the agent:

```text
/eva-foton advanced scene custom --api --scene "scene.json" --res 8K --ratio 2:3
```

The product directory was supplied separately. Its private absolute path has been removed from this public snapshot. `/eva-foton` is the invocation form used in that environment; the project's canonical skill notation remains `$eva-foton`. These are assistant skill invocations, not standalone terminal commands.

| Setting | Evidence |
|---|---|
| Profile, mode, strategy | `advanced scene custom` in the resolved request |
| Agent application/model | Antigravity / Gemini 4 Hydrogen Medium, reported by the user |
| Raster backend | `gemini_api` |
| Raster model | `gemini-nano-banana-3`, recorded in all three attempt files |
| Requested delivery | Adapter class `8K`, aspect ratio `2:3` |
| Measured native PNG dimensions | `6656 × 9984` pixels for all three attempts |
| Measured supplied JPEG dimensions | `6656 × 9984` pixels for all three exports |
| Product sources | Five JPEG photographs, 199,215 bytes combined |
| Scene outputs planned / selected | 2 / 2, according to the final manifest |
| Attempts recorded | 3: two v00 calls and one v01 correction |
| External product research | None recorded |
| Release containing this case | 2.0.1 |

The agent model and the raster model are different roles. The raster logs do not independently identify the agent model. No executor release/commit fingerprint was recorded, so packaging this case with 2.0.1 does not establish a precise build identity for the original execution.

## Inputs and permitted transformation

The [complete custom brief](DEMO_001/scene.json) defines two scenes without people or hands:

1. **Obsidian Acoustic Monolith:** a dark architectural stone stage, controlled directional lighting, and a restrained crimson rim accent.
2. **Pro Esports Battlestation Desk:** a dark desk environment with a separate support stand and subdued background lighting.

The five originals establish the object's visible geometry, paired components, emblem and accent shapes, articulated microphone, cable routing, slider construction, and inner mesh pattern. Individual descriptions and shared evidence retain their source links. See the [source-role record](DEMO_001/sys/run_001/references.md), [inventory](DEMO_001/sys/run_001/inventory.json), and [global truth](DEMO_001/sys/run_001/product_truth.json).

**The brief explicitly requests cosmetic restoration.** Original cushions and padding show wear/peeling; the scene requests clean, intact padding without changing its shape. Consequently this example combines evidence-based product identity with an expressly requested presentation change. It must not be described as preservation of the original physical condition or proof of exact texture reproduction. Cosmetic restoration is not a default permission for other products.

All original photographs are included unchanged in bytes, with neutral filenames:

| Original | Pixels | Main evidence | File |
|---|---|---|---|
| 001 | 576 × 1280 | Outer side, emblem, accent, microphone, headband | [JPEG](DEMO_001/original_001.jpeg) |
| 002 | 576 × 1280 | Opposite inner cushion and patterned mesh | [JPEG](DEMO_001/original_002.jpeg) |
| 003 | 576 × 1280 | Paired sliders, frontal construction, cable | [JPEG](DEMO_001/original_003.jpeg) |
| 004 | 576 × 1280 | Alternative articulated microphone state | [JPEG](DEMO_001/original_004.jpeg) |
| 005 | 1280 × 576 | Cable boot, braid, outer graphic and padding | [JPEG](DEMO_001/original_005.jpeg) |

## Operational sequence and recorded results

1. Inventory the originals and record their hashes and measured dimensions.
2. Inspect all five originals, save one description per source, and reconcile seven traceable global attributes.
3. Complete the description audit and set `descriptions_conform=true` with `evidence_version=1`.
4. Save the resolved execution request, frozen settings, two planned scene items, and prompts with six blocks and five original attachments in explicit order.
5. Reserve and generate the first version of each scene through the API.
6. Inspect the whole results and detail regions; reject the second scene's initial cable placement.
7. Preserve the rejected attempt, issue the evidence-specific v01 correction, and record the final selections and delivery report.

| Attempt | Outcome recorded in audit/manifest | Recorded finding | Supplied JPEG |
|---|---|---|---|
| `scene_001_v00` | Approved and selected | Both audit passes recorded as complete | [4,625,554 bytes](DEMO_001/img/run_001/scene_001_v00.jpg) |
| `scene_002_v00` | Rejected | Cable and boot attached to the opposite component | [4,866,608 bytes](DEMO_001/img/run_001/scene_002_v00.jpg) |
| `scene_002_v01` | Approved and selected | Cable placement corrected according to the audit | [5,236,655 bytes](DEMO_001/img/run_001/scene_002_v01.jpg) |

The first-pass outcome was one approved and one rejected scene. The final outcome was two selections after one correction, with three recorded raster attempts. The failed version is retained so readers can examine the actual correction cycle rather than seeing selected results alone.

### What changed in the correction

The evidence locates the cable boot and braided cable on the same component as the emblem and articulated microphone. The [v00 audit](DEMO_001/sys/run_001/audit/scene_002_v00.json) reports that the generator attached the cable to the other component, classifying it as `orientation_mismatch`.

The [v01 prompt](DEMO_001/sys/run_001/prompts/scene_002_v01.txt) preserves the complete six-block direction and explicitly binds the cable exit to the emblem/microphone component, with no cable or boot on the opposite component. The [v01 audit](DEMO_001/sys/run_001/audit/scene_002_v01.json) records the correction as conformant. This is a useful example of an evidence-backed negative constraint and an explicit connection between parts.

<table>
  <tr><th>Rejected v00</th><th>Selected v01</th></tr>
  <tr>
    <td width="50%"><img src="DEMO_001/img/run_001/scene_002_v00.jpg" alt="Rejected version: cable exits the opposite component" width="360"></td>
    <td width="50%"><img src="DEMO_001/img/run_001/scene_002_v01.jpg" alt="Corrected version: cable exits the emblem and microphone component" width="360"></td>
  </tr>
</table>

## Verification performed for this documentation

The [verification record](verification.json) separates independently measured file properties from the execution's recorded visual judgments:

- All five original hashes match the inventory. The evidence validator reports documentary conformity.
- All three native PNGs pass the local chunk/CRC and dimension checks; their hashes match the manifest and their audits.
- All three supplied JPEGs decode successfully and measure 6656 × 9984 pixels. They are copied without re-encoding. JPEG/PNG correspondence is based on the supplied item/version filenames, dimensions, and visual overview; their bytes and hashes are different.
- All three audits meet documentary completion requirements. `audit_ready` is true for the two selected attempts and false for the rejected one. These checks do not perform or prove visual interpretation.
- A visual overview comparison was performed for documentation. The original execution records both visual passes and full-resolution crop inspection; this documentation review does not claim a new exhaustive 100% pixel audit or blinded independent certification.

The recorded adapter fields state `local_upscale_applied=false` and `native_resolution_verified=false`. Measured delivery size therefore supports the stated pixel dimensions, not a claim of provider-native synthesis at that size. Seed is recorded as unsupported/null, and exact reproduction is not guaranteed.

Recorded reservation-to-completion intervals are 102.968, 82.788, and 93.928 seconds, totaling 279.684 seconds across the three attempts. They describe the logged operations only, not the complete analysis/audit workflow, a general speed benchmark, or billing. No verified monetary cost is included.

## Package contents and provenance

The public snapshot includes all 27 text artifacts from the supplied brief and run, all five original JPEGs, and all three supplied result JPEGs. It retains the descriptions, reconciliation audit, global truth, execution/frozen settings, inventory, manifest, progress, report, reference roles, prompts, operation requests, attempt records, and visual audits.

| Location | Contents |
|---|---|
| [`DEMO_001/scene.json`](DEMO_001/scene.json) | Two complete custom scene briefs |
| [`DEMO_001/sys/run_001/json/`](DEMO_001/sys/run_001/json/) | Five source descriptions |
| [`DEMO_001/sys/run_001/prompts/`](DEMO_001/sys/run_001/prompts/) | All three complete raster prompts |
| [`DEMO_001/sys/run_001/requests/`](DEMO_001/sys/run_001/requests/) | Sanitized operation requests |
| [`DEMO_001/sys/run_001/attempts/`](DEMO_001/sys/run_001/attempts/) | Recorded call parameters, times, hashes and delivery metadata |
| [`DEMO_001/sys/run_001/audit/`](DEMO_001/sys/run_001/audit/) | Both approvals and the rejection |
| [`DEMO_001/sys/run_001/manifest.json`](DEMO_001/sys/run_001/manifest.json) | Complete attempt history and selected native outputs |
| [`DEMO_001/sys/run_001/REPORT.md`](DEMO_001/sys/run_001/REPORT.md) | Normalized edition of the original delivery report |
| [`artifact-provenance.json`](artifact-provenance.json) | Normalization policy and original/published text hashes |
| [`CHECKSUMS.json`](CHECKSUMS.json) | Hashes and byte sizes of the distributed files, excluding the checksum file itself |

The heavy native PNGs and three PNG detail crops remain in the private source run. Their measured hashes, sizes, and dimensions are documented in `verification.json`. The three native outputs total 251,278,856 bytes; the three JPEG display exports total 14,728,817 bytes, about 94.1% smaller. PNG hashes in historical audits refer to those native files, not to the included JPEGs. The JPEGs are for demonstration and do not replace the native audit evidence.

**This is a normalized archival snapshot, not a resumable execution directory.** Product/run identifiers, source filenames, absolute local paths and session identifiers are normalized, and provider operation IDs are removed. Historical execution/document hashes are retained as historical evidence; normalized text has different bytes and new hashes in `artifact-provenance.json` and `CHECKSUMS.json`. Missing PNG paths are intentionally historical references, not claims that those binaries are distributed. No migration, new API call, or attempt reset was performed to create this case.

No API key, authentication header, credential/configuration file, environment secret, or visitor email is included. This documentation preparation made no generation API call and published nothing to GitHub. The original product directory is preserved unchanged.
