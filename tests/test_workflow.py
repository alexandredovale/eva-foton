"""Local contract, evidence, packaging, and reserved-call regressions; no network."""
from concurrent.futures import ThreadPoolExecutor
import copy
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import configuration
import evidence
import generate_image
import install
import request_contract as contract
import benchmark


def png(width=1, height=1):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) +
            chunk(b"IDAT", zlib.compress((b"\0" + b"\0" * width * 3) * height)) + chunk(b"IEND", b""))


class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        (ROOT / "work").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="test-", dir=ROOT / "work")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def save(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")
        return path


class RequestTests(WorkspaceTest):
    def test_standard_requires_no_parameters(self):
        result = contract.parse_request([])
        self.assertEqual((result["profile"], result["mode"]), ("standard", "studio"))
        self.assertEqual(result["delivery"], {"resolution": "4K", "aspect_ratio": "3:2"})
        contract.validate_contract(result, require_ready=True)

    def test_all_delivery_pairs_and_command_aliases(self):
        for ratio in configuration.SIZES:
            for resolution in configuration.RESOLUTIONS:
                for options in [("--res", "--ratio"), ("--resolution", "--aspect-ratio")]:
                    result = contract.parse_request(["studio", options[0], resolution, options[1], ratio])
                    self.assertEqual(result["delivery"], {"resolution": resolution, "aspect_ratio": ratio})
                    self.assertTrue(all(value > 0 for value in configuration.dimensions(resolution, ratio)))

    def test_every_scene_mode_supports_auto_and_custom(self):
        for mode in ("scene", "ugc", "lifestyle"):
            for strategy in ("auto", "custom"):
                for prefix in (["advanced", mode, strategy], [mode, strategy]):
                    result = contract.parse_request(prefix)
                    self.assertEqual(result["profile"], "advanced")
                    self.assertEqual(result["autonomous_scene"]["enabled"], strategy == "auto")
                    with self.assertRaises(ValueError):
                        contract.validate_contract(result, require_ready=True)

    def test_custom_ready_from_authored_direction(self):
        result = contract.parse_request(["advanced", "ugc", "custom", "--scene-description", "An authored, evidence-supported scene."])
        contract.validate_contract(result, require_ready=True)

    def test_config_and_explicit_overrides(self):
        self.save(self.root / "request.json", {"profile": "advanced", "mode": "studio",
                  "delivery": {"resolution": "2K", "aspect_ratio": "1:1"},
                  "direction": {"lighting": "Soft directional light"}})
        result = contract.parse_request(["advanced", "studio", "--root", str(self.root),
                  "--config", "request.json", "--res", "4K"])
        self.assertEqual(result["delivery"], {"resolution": "4K", "aspect_ratio": "1:1"})
        self.assertEqual(result["direction"]["lighting"], "Soft directional light")

    def test_invalid_combinations_fail_before_execution(self):
        invalid = [["standard", "ugc"], ["studio", "auto"], ["advanced", "studio", "--auto-scene"],
                   ["ugc", "custom", "--auto-scene"], ["ugc", "custom", "--cases", "1"], ["ugc", "custom", "--cases", "2"],
                   ["ugc", "auto", "--cases", "0"], ["standard", "studio", "--lighting", "Soft light"],
                   ["studio", "--res", "4K", "--resolution", "2K"],
                   ["ugc", "auto", "--ratio", "9:16", "--aspect-ratio", "3:2"]]
        for args in invalid:
            with self.subTest(args=args), self.assertRaises(ValueError):
                contract.parse_request(args)

    def test_unknown_fields_and_wrong_types_are_refused(self):
        for value in [{"unknown": True}, {"delivery": {"width": 1200}},
                      {"autonomous_scene": {"case_count": True}}, {"direction": {"lighting": 1}}]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                contract.validate_contract(value)

    def test_paths_are_scoped_and_manual_scene_conflicts_with_auto(self):
        self.save(self.root / "scene.json", {"description": "A custom scene"})
        with self.assertRaises(ValueError):
            contract.parse_request(["ugc", "auto", "--root", str(self.root), "--scene", "scene.json"])
        self.save(self.root / "request.json", {})
        scoped = self.root / "scoped"
        scoped.mkdir()
        with self.assertRaises(ValueError):
            contract.parse_request(["advanced", "studio", "--root", str(scoped), "--config", "../request.json"])

    def test_multilingual_intake_preserves_literal_and_requires_review(self):
        literal = "ATEN\u00c7\u00c3O"
        original = "Preserve " + literal + "."
        result = contract.parse_request(["advanced", "studio", "--instructions", original, "--language", "pt"])
        self.assertEqual(result["user_input"]["original_text"], original)
        with self.assertRaises(ValueError):
            contract.validate_contract(result, require_ready=True)
        result["user_input"].update(english_text="Keep " + literal + " unchanged.",
                                   translation_status="reviewed", protected_literals=[literal])
        result["semantic_review_required"] = False
        contract.validate_contract(result, require_ready=True)
        result["user_input"]["english_text"] = "Keep WARNING unchanged."
        with self.assertRaises(ValueError):
            contract.validate_contract(result, require_ready=True)

    def test_authored_auto_plan_has_exact_requested_count(self):
        result = contract.parse_request(["advanced", "lifestyle", "auto", "--cases", "2"])
        direction = copy.deepcopy(contract.DEFAULT_DIRECTION)
        direction["scene"]["description"] = "A professionally produced supported human interaction."
        case = {"id": "case_001", "direction": direction,
                "evidence_attribute_ids": ["component_profile"], "usage_basis": "Original evidence confirms this visible state."}
        result["autonomous_scene"]["plan"] = [case]
        with self.assertRaises(ValueError):
            contract.validate_contract(result, require_ready=True)
        second = copy.deepcopy(case)
        second["id"] = "case_002"
        result["autonomous_scene"]["plan"].append(second)
        contract.validate_contract(result, require_ready=True)

    def test_cli_preserves_unicode_literals_in_json_output(self):
        original = "Keep \u00e7 and \u8b66\u544a unchanged."
        completed = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/request_contract.py"),
            "advanced", "studio", "--instructions", original, "--language", "es"],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True)
        result = json.loads(completed.stdout)
        self.assertEqual(result["user_input"]["original_text"], original)
        self.assertEqual(result["user_input"]["translation_status"], "pending")


class WorkflowTests(WorkspaceTest):
    def fixture(self, mode="studio", automatic=False):
        sku = self.root / "SKU"
        support = sku / "sys" / "RUN"
        support.mkdir(parents=True)
        originals, descriptions = [], []
        for index, name in enumerate(("original.png", "detail.png"), 1):
            data = png()
            (sku / name).write_bytes(data)
            digest = hashlib.sha256(data).hexdigest()
            originals.append({"source": name, "sha256": digest, "bytes": len(data)})
            relative = f"sys/RUN/json/original_{index:03d}.json"
            descriptions.append({"source": name, "source_json": relative})
            self.save(sku / relative, {"original_file": {"relative_path": name, "sha256": digest},
                "referenced_global_attributes": ["component_profile"],
                "critical_features": [{"id": "profile", "global_attribute_id": "component_profile"}]})
        self.save(support / "inventory.json", {"sku": "SKU", "run": "RUN", "photos": originals})
        truth = {"evidence_version": 1, "traceable_attributes": [{"id": "component_profile",
            "attribute": "cross_section", "value": "rectangular", "status": "confirmed", "conflicts": [],
            "evidence": [{"file": "detail.png", "sha256": originals[1]["sha256"], "region": "Component",
                          "observed_value": "rectangular", "visibility": "visible", "confidence": "high", "status": "confirmed"}]}]}
        self.save(support / "product_truth.json", truth)
        self.save(support / "progress.json", {"evidence_version": 1, "descriptions_conform": True})
        self.save(support / "description_audit.json", {"descriptions_conform": True})
        items = [{"id": f"{mode}_{index:03d}", "type": mode, **description, "attempts": [], "selected": None}
                 for index, description in enumerate(descriptions if mode == "studio" else descriptions[:1], 1)]
        execution = contract.default_contract({"resolution": "1K", "aspect_ratio": "1:1"})
        if mode != "studio":
            execution.update(profile="advanced", mode=mode)
            execution["direction"]["scene"]["description"] = "An authored evidence-grounded scene."
        if automatic:
            execution["autonomous_scene"]["enabled"] = True
            execution["autonomous_scene"]["plan"] = [{"id": "case_001", "direction": copy.deepcopy(execution["direction"]),
                "evidence_attribute_ids": ["component_profile"], "usage_basis": "Original evidence confirms this state."}]
            items[0]["scene_case_id"] = "case_001"
        self.save(support / "manifest.json", {"sku": "SKU", "source_descriptions": descriptions, "items": items})
        self.save(support / "execution_request.json", execution)
        prompt = support / "prompts" / (items[0]["id"] + "_v00.txt")
        prompt.parent.mkdir()
        prompt.write_text("OBJECT\nUse supplied primary evidence and preserve literal inscriptions.\n", encoding="utf-8")
        request = {"sku_dir": "SKU", "run": "RUN", "item_id": items[0]["id"], "version": 0,
                   "execution_request": "SKU/sys/RUN/execution_request.json",
                   "prompt_file": prompt.relative_to(self.root).as_posix(),
                   "references": ["SKU/original.png", "SKU/detail.png"], "resolution": "1K", "aspect_ratio": "1:1"}
        if automatic:
            request["scene_case_id"] = "case_001"
        operation = self.save(support / "requests" / (items[0]["id"] + "_v00.json"), request)
        return sku, support, operation

    def generate(self, operation, call):
        public = {"model": configuration.MODEL, "resolution": "1K", "aspect_ratio": "1:1", "timeout_seconds": 600}
        with patch.object(generate_image.config, "load", return_value=(public, "unused-test-credential")):
            return generate_image.generate(self.root, operation, self.root / "private", call=call)

    def image_call(self, key, payload, timeout, interaction=None):
        import base64
        return {"output_image": {"data": base64.b64encode(png(1024, 1024)).decode("ascii")}}

    def test_standard_source_coverage_and_generated_result_is_not_approved(self):
        sku, support, operation = self.fixture()
        self.assertTrue(evidence.validate_evidence(sku, support)["conformant"])
        result = self.generate(operation, self.image_call)
        self.assertEqual(result["status"], "generated_requires_visual_audit")
        self.assertTrue(result["matches_requested_aspect_ratio"])
        self.assertTrue((sku / result["image"]).exists())
        self.assertIsNone(json.loads((support / "manifest.json").read_text())["items"][0]["selected"])

    def test_scene_output_count_is_independent_of_source_description_coverage(self):
        for mode in ("scene", "ugc", "lifestyle"):
            with self.subTest(mode=mode):
                # A fresh workspace fixture is needed for each independent run.
                case_root = self.root / mode
                case_root.mkdir()
                original_root, self.root = self.root, case_root
                try:
                    sku, support, operation = self.fixture(mode)
                    self.assertTrue(evidence.validate_evidence(sku, support)["conformant"])
                    result = self.generate(operation, self.image_call)
                    self.assertEqual(result["mode"], mode)
                finally:
                    self.root = original_root

    def test_autonomous_lifestyle_plan_executes_only_a_matching_case(self):
        _, _, operation = self.fixture("lifestyle", automatic=True)
        result = self.generate(operation, self.image_call)
        self.assertEqual(result["scene_case_id"], "case_001")

    def test_missing_evidence_version_has_no_bypass(self):
        _, support, operation = self.fixture()
        self.save(support / "progress.json", {"descriptions_conform": True})
        with self.assertRaises(ValueError):
            self.generate(operation, lambda *args: self.fail("No API call expected"))
        self.assertFalse((support / "attempts").exists())

    def test_autonomous_case_with_unconfirmed_evidence_is_refused(self):
        _, support, operation = self.fixture("ugc", automatic=True)
        execution = json.loads((support / "execution_request.json").read_text())
        execution["autonomous_scene"]["plan"][0]["evidence_attribute_ids"] = ["not_confirmed"]
        self.save(support / "execution_request.json", execution)
        with self.assertRaises(ValueError):
            self.generate(operation, lambda *args: self.fail("Unconfirmed scene evidence must block generation"))
        self.assertFalse((support / "attempts").exists())

    def test_changed_contract_is_refused_after_first_generation(self):
        _, support, operation = self.fixture()
        self.generate(operation, self.image_call)
        execution = json.loads((support / "execution_request.json").read_text())
        execution["profile"] = "advanced"
        self.save(support / "execution_request.json", execution)
        request = json.loads(operation.read_text())
        request["version"] = 1
        self.save(operation, request)
        with self.assertRaises(ValueError):
            self.generate(operation, lambda *args: self.fail("A frozen contract must not change mid-run"))

    def test_wrong_output_ratio_is_rejected_even_when_large_enough(self):
        import base64
        _, _, operation = self.fixture()
        def wrong_ratio(*args):
            return {"output_image": {"data": base64.b64encode(png(1024, 2048)).decode("ascii")}}
        result = self.generate(operation, wrong_ratio)
        self.assertEqual(result["status"], "rejected_resolution")
        self.assertFalse(result["matches_requested_aspect_ratio"])

    def test_changed_external_scene_is_refused_after_first_generation(self):
        sku, support, operation = self.fixture("ugc")
        scene = self.save(sku / "scene.json", {"description": "The original scene brief."})
        execution = json.loads((support / "execution_request.json").read_text())
        execution["scene_file"] = "scene.json"
        self.save(support / "execution_request.json", execution)
        self.generate(operation, self.image_call)
        self.save(scene, {"description": "A changed scene brief."})
        request = json.loads(operation.read_text())
        request["version"] = 1
        self.save(operation, request)
        with self.assertRaises(ValueError):
            self.generate(operation, lambda *args: self.fail("External scene direction must remain frozen"))

    def test_missing_original_description_is_refused(self):
        sku, support, _ = self.fixture("ugc")
        manifest = json.loads((support / "manifest.json").read_text())
        manifest["source_descriptions"].pop()
        self.save(support / "manifest.json", manifest)
        self.assertFalse(evidence.validate_evidence(sku, support)["conformant"])

    def test_translation_review_blocks_before_reservation(self):
        _, support, operation = self.fixture()
        execution = json.loads((support / "execution_request.json").read_text())
        execution["user_input"].update(original_text="Original request", original_language="es", translation_status="pending")
        self.save(support / "execution_request.json", execution)
        with self.assertRaises(ValueError):
            self.generate(operation, lambda *args: self.fail("No API call expected"))
        self.assertFalse((support / "attempts").exists())

    def test_error_consumes_reservation_and_blocks_unknown_outcome_retry(self):
        _, support, operation = self.fixture()
        def fail_call(*args):
            raise OSError("Simulated transport failure")
        with self.assertRaises(ValueError):
            self.generate(operation, fail_call)
        record = json.loads((support / "attempts/studio_001_v00.json").read_text())
        self.assertEqual(record["status"], "error")
        self.assertTrue(record["outcome_unknown"])
        request = json.loads(operation.read_text())
        request["version"] = 1
        self.save(operation, request)
        with self.assertRaises(ValueError):
            self.generate(operation, lambda *args: self.fail("Unknown outcome must block the next call"))

    def test_concurrent_call_cannot_reuse_the_same_reservation(self):
        _, _, operation = self.fixture()
        entered, finish = threading.Event(), threading.Event()
        calls = []
        def delayed_call(*args):
            calls.append(1)
            entered.set()
            if not finish.wait(5):
                raise TimeoutError("Test synchronization failed")
            return self.image_call(*args)
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(self.generate, operation, delayed_call)
            self.assertTrue(entered.wait(5))
            try:
                with self.assertRaises(FileExistsError):
                    self.generate(operation, lambda *args: self.fail("Concurrent invocation must not call the API"))
            finally:
                finish.set()
            self.assertEqual(future.result()["status"], "generated_requires_visual_audit")
        self.assertEqual(len(calls), 1)

    def test_unverified_mandatory_audit_criterion_is_not_ready(self):
        audit = {"visually_inspected": True, "double_verification": {"pass_1_view_and_structure": True,
                 "pass_2_details_and_sku_invariants": True}, "defects": [], "defect_details": [],
                 "checks": [{"criterion": "label", "result": "unverified", "source_evidence": ["detail.png"]}]}
        self.assertFalse(evidence.audit_ready(audit, {"label"}))
        audit["checks"][0]["result"] = "conformant"
        self.assertTrue(evidence.audit_ready(audit, {"label"}))

    def test_installer_copies_complete_english_package(self):
        destination = self.root / "installed"
        with patch.object(install.config, "save") as save:
            install.install(ROOT, destination, self.root / "private", key_reader=lambda: "A" * 20)
        save.assert_called_once()
        self.assertTrue((destination / "HOW_TO_USE.md").exists())
        self.assertTrue((destination / "INSTALL.cmd").exists())
        self.assertTrue((destination / "references/cross-view-consistency.md").exists())
        self.assertTrue((destination / "examples/advanced-lifestyle.json").exists())


if __name__ == "__main__":
    unittest.main()
