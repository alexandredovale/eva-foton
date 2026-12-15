# EVA Foton Delivery Report

- **SKU:** `DEMO_001`
- **Run:** `run_001`
- **Mode / Strategy:** `advanced scene custom` (`scene.json`)
- **Backend / Model:** `gemini_api` / `gemini-nano-banana-3`
- **Delivery Target:** `8K`, `2:3` (measured `6656 x 9984` PNG)
- **Sources:** 5 original JPEG photographs inventoried and audited (`descriptions_conform=true`, `evidence_version=1`)

## Summary by Mode

- **Studio:** 0 planned / 0 approved
- **Scene:** 2 planned / 2 approved

## Selected Outputs

1. **`scene_001` (`case_001`: Obsidian Acoustic Monolith)**
   - **Selected:** `img/run_001/scene_001_v00.png`
   - **Dimensions / SHA-256:** `6656 x 9984` / `9230bfe2831cbafab676297ca877cdb0637256b4c8a9bbddf08fd4359310bd8d`
   - **Attempts:** `v00` (approved after Pass 1 + Pass 2 + 100% crop inspection)

2. **`scene_002` (`case_002`: Pro Esports Battlestation Desk)**
   - **Selected:** `img/run_001/scene_002_v01.png`
   - **Dimensions / SHA-256:** `6656 x 9984` / `7a3be6b49a0937d9233c426a6e6c10818e18a2b1e40a47e6524bbb5776636940`
   - **Attempts:**
     - `v00` (`rejected`): Braided cable and strain-relief boot exited from the right earcup instead of the bottom-rear of the left earcup.
     - `v01` (`approved`): Corrected cable placement to the bottom-rear of the left earcup; verified in Pass 1 + Pass 2 + 100% crop inspection.

## Evidence & Audit Locations

- Inventory & Truth: `sys/run_001/inventory.json`, `sys/run_001/product_truth.json`
- Source Descriptions: `sys/run_001/json/original_001.json` .. `original_005.json`
- Audits: `sys/run_001/audit/`
- Prompts & Requests: `sys/run_001/prompts/`, `sys/run_001/requests/`
- Manifest: `sys/run_001/manifest.json`
