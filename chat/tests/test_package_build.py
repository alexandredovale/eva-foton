"""Regression for the Gemini upload failure; no external services or models."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

CHAT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('eva_chat_build', CHAT / 'build.py')
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


class GeminiPackaging(unittest.TestCase):
    def test_citation_license_and_notice_keep_their_exact_bytes_as_text(self):
        source = {'SKILL.md': b'# Skill', 'CITATION.cff': b'cff-version: 1.2.0\n',
                  'LICENSE': b'Full license\r\n', 'NOTICE': b'Author and copyright\n'}
        result = build.gemini_members(source)
        for original, target in build.GEMINI_TEXT_NAMES.items():
            self.assertNotIn(original, result)
            self.assertEqual(result[target], source[original])

    def test_unknown_extension_is_refused(self):
        with self.assertRaises(ValueError):
            build.gemini_members({'SKILL.md': b'# Skill', 'unsupported.cff': b'not mapped'})

    def test_unknown_extensionless_file_is_refused(self):
        with self.assertRaises(ValueError):
            build.gemini_members({'SKILL.md': b'# Skill', 'UNRECOGNIZED': b'text'})

    def test_mapping_collision_is_refused_instead_of_overwritten(self):
        with self.assertRaises(ValueError):
            build.gemini_members({'SKILL.md': b'# Skill', 'LICENSE': b'original', 'LICENSE.txt': b'other'})

    def test_relative_markdown_links_are_retargeted_and_remote_links_preserved(self):
        markdown = b'[license](../LICENSE#terms) [citation](../CITATION.cff) [remote](https://example.org/LICENSE)'
        source = {'SKILL.md': b'[license](LICENSE)', 'references/example.md': markdown,
                  'LICENSE': b'license', 'CITATION.cff': b'citation'}
        result = build.gemini_members(source)
        self.assertEqual(result['SKILL.md'], b'[license](LICENSE.txt)')
        self.assertEqual(result['references/example.md'],
            b'[license](../LICENSE.txt#terms) [citation](../CITATION.txt) [remote](https://example.org/LICENSE)')
        self.assertEqual(source['references/example.md'], markdown)

    def test_all_current_runtime_evidence_and_image_bytes_are_preserved(self):
        source = {p.relative_to(build.PACKAGE).as_posix(): p for p in build.PACKAGE.rglob('*') if p.is_file()}
        result = build.gemini_members(source)
        for name, path in source.items():
            if name.endswith(('.py', '.json', '.jpg', '.jpeg', '.png', '.yaml')) and name != 'CORE-PROVENANCE.json':
                self.assertEqual(result[name], path.read_bytes(), name)
        self.assertTrue(all(Path(name).suffix.lower() in build.GEMINI_EXTENSIONS for name in result))

    def test_provenance_names_and_measured_hashes_follow_the_gemini_archive(self):
        source = {'SKILL.md': b'# Skill', 'CORE.md': b'[license](LICENSE)', 'LICENSE': b'Full original license'}
        records = [{'source': name, 'packaged': name, 'packaged_sha256': hashlib.sha256(data).hexdigest(),
                    'source_sha256': hashlib.sha256(data).hexdigest(), 'adapted': False}
                   for name, data in source.items()]
        source['CORE-PROVENANCE.json'] = json.dumps({'files': records}).encode('utf-8')
        result = build.gemini_members(source)
        provenance = json.loads(result['CORE-PROVENANCE.json'])
        for record in provenance['files']:
            self.assertEqual(record['packaged_sha256'], hashlib.sha256(result[record['packaged']]).hexdigest())
        self.assertTrue(provenance['distribution']['runtime_scripts_unchanged'])
        self.assertEqual(provenance['files'][2]['packaged'], 'LICENSE.txt')

    def test_size_limit_and_skill_entrypoint_are_required(self):
        with self.assertRaises(ValueError):
            build.gemini_members({'SKILL.md': b'# Skill'}, maximum_bytes=1)
        with self.assertRaises(ValueError):
            build.gemini_members({'README.md': b'not a skill'})

    def test_generated_zip_roundtrips_transformed_bytes_and_supported_names(self):
        validation = CHAT / '.validation'
        validation.mkdir(exist_ok=True)
        directory = Path(tempfile.mkdtemp(prefix='packaging-', dir=validation)).resolve()
        self.assertTrue(directory.is_relative_to(validation.resolve()))
        target = directory / 'skill.zip'
        members = build.gemini_members({'SKILL.md': b'[license](LICENSE)', 'LICENSE': b'Full license',
                                       'CITATION.cff': b'cff-version: 1.2.0'})
        build.make_zip(target, members)
        with zipfile.ZipFile(target) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(set(archive.namelist()), set(members))
            for name, data in members.items():
                self.assertEqual(archive.read(name), data)

    def test_openai_packaging_keeps_canonical_names_and_bytes(self):
        validation = CHAT / '.validation'
        validation.mkdir(exist_ok=True)
        directory = Path(tempfile.mkdtemp(prefix='openai-packaging-', dir=validation)).resolve()
        self.assertTrue(directory.is_relative_to(validation.resolve()))
        citation = directory / 'CITATION.cff'
        citation.write_bytes(b'cff-version: 1.2.0\n')
        target = directory / 'plugin.zip'
        build.make_zip(target, {'plugin.json': b'{"name":"test"}', 'skills/test/CITATION.cff': citation})
        with zipfile.ZipFile(target) as archive:
            self.assertEqual(archive.read('skills/test/CITATION.cff'), citation.read_bytes())


if __name__ == '__main__':
    unittest.main(verbosity=2)
