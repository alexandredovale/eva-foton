"""Validate and package EVA Foton Chat without touching local 2.0.3."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import posixpath
import re
import secrets
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PACKAGE = HERE / 'eva-foton-chat'
VERSION = '2.0.3'
DISTRIBUTION_REVISION = 3
GEMINI_TEXT_NAMES = {'CITATION.cff': 'CITATION.txt', 'LICENSE': 'LICENSE.txt', 'NOTICE': 'NOTICE.txt'}
# File-upload types documented by Gemini; secrets remain refused by validate_files.
GEMINI_EXTENSIONS = frozenset({
    '.docx', '.pdf', '.rtf', '.tex', '.log', '.md', '.rst', '.txt', '.markdown', '.odt',
    '.csv', '.ods', '.xlsx', '.odp', '.pptx', '.jpg', '.png', '.svg', '.gif', '.heic',
    '.ico', '.jpeg', '.tif', '.webp', '.py', '.sh', '.ipynb', '.js', '.css', '.html',
    '.htm', '.json', '.toml', '.xml', '.yaml', '.yml',
})
OMITTED_SOURCE_FILES = frozenset({
    'README.md', 'README.pt-BR.md', 'scripts/install.py',
    'references/gemini-api.md', 'references/gemini-model-selection.md',
})
CHAT_ADAPTED_DOCUMENTS = frozenset({
    'SKILL.md', 'HOW_TO_USE.md', 'HOW_TO_USE.pt-BR.md',
    'references/execution-contract.md', 'references/fidelity-json.md',
    'references/art-direction.md', 'references/cross-view-consistency.md',
    'references/output-contract.md', 'references/scene-modes.md',
    'references/verifiable-audit.md',
})


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate_frontmatter() -> dict:
    # A deliberately limited parser for this package's known YAML subset. It is
    # not a replacement/general YAML library or a claim of upstream validation.
    text = (PACKAGE / 'SKILL.md').read_text(encoding='utf-8')
    match = re.match(r'^---\n(.*?)\n---\n', text, re.S)
    if not match:
        raise ValueError('Invalid skill frontmatter delimiters.')
    lines = match[1].splitlines()
    top = [line.split(':', 1)[0] for line in lines if line and not line.startswith(' ')]
    if top != ['name', 'license', 'metadata', 'description']:
        raise ValueError('Unexpected online skill metadata.')
    name = lines[0].removeprefix('name: ').strip()
    if name != 'eva-foton-chat' or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) or len(name) > 64:
        raise ValueError('Invalid online skill name.')
    description = ' '.join(line.strip() for line in match[1].split('description: >-\n', 1)[1].splitlines())
    if not 1 <= len(description) <= 1024 or '<' in description or '>' in description:
        raise ValueError('Invalid skill description.')
    if f'  version: "{VERSION}"' not in lines or '  core_version: "2.0.3"' not in lines:
        raise ValueError('Missing online/core version.')
    if '  edition: "chat"' not in lines or f'  distribution_revision: "{DISTRIBUTION_REVISION}"' not in lines:
        raise ValueError('Missing Chat edition/revision metadata.')
    if '[TODO:' in text:
        raise ValueError('Unfinished online scaffold.')
    interface = (PACKAGE / 'agents/openai.yaml').read_text(encoding='utf-8')
    values = {}
    for line in interface.splitlines():
        if line.startswith('  '):
            key, value = line.strip().split(': ', 1)
            values[key] = json.loads(value)
    if (values['display_name'] != 'EVA Foton Chat' or
            not 25 <= len(values['short_description']) <= 64 or '$eva-foton-chat' not in values['default_prompt']):
        raise ValueError('Invalid online interface metadata.')
    return {'name': name, 'description_length': len(description), 'validation': 'stdlib checks for the package YAML subset'}


def validate_local_baseline() -> dict:
    baseline = json.loads((HERE / 'SOURCE-BASELINE.json').read_text(encoding='utf-8'))
    installer = json.loads((HERE / 'LOCAL-INSTALL-BASELINE.json').read_text(encoding='utf-8'))
    if digest((ROOT / installer['file']).read_bytes()) != installer['sha256']:
        raise ValueError('The local INSTALL.cmd changed.')
    records = []
    adapted = {'scripts/generate_image.py', 'agents/openai.yaml'} | CHAT_ADAPTED_DOCUMENTS
    aliases = {'SKILL.md': 'CORE.md', 'README.md': 'LOCAL-README.md', 'README.pt-BR.md': 'LOCAL-README.pt-BR.md'}
    for name, entry in baseline['files'].items():
        source = (ROOT / name).read_bytes()
        if digest(source) != entry['sha256'] or len(source) != entry['bytes']:
            raise ValueError('The original 2.0.3 baseline changed: ' + name)
        packaged = aliases.get(name, name)
        if name in OMITTED_SOURCE_FILES:
            if (PACKAGE / packaged).exists():
                raise ValueError('Local-only instructions must not be shipped in Chat: ' + packaged)
            records.append({'source': name, 'source_sha256': entry['sha256'], 'packaged': None,
                'packaged_sha256': None, 'retained': False, 'adapted': False,
                'reason': 'Local-only user guide, API setup manual or installer; original retained in the local edition.'})
            continue
        current = (PACKAGE / packaged).read_bytes()
        if name not in adapted and current != source:
            raise ValueError('An unadapted core file changed: ' + name)
        if name == 'scripts/generate_image.py':
            expected = source.decode('utf-8').replace(
                'def resolve_job(root: Path, request_path: Path) -> dict:',
                'def resolve_job(root: Path, request_path: Path, *, native: bool = False) -> dict:').replace(
                '        if execution["generation_backend"] != "gemini_api":\n',
                '        if execution["generation_backend"] != ("native" if native else "gemini_api"):\n'
                '            if native:\n'
                '                raise ValueError("This operation requires the native backend selected at chat intake.")\n')
            if current.decode('utf-8').replace('\r\n', '\n') != expected.replace('\r\n', '\n'):
                raise ValueError('Unexpected change to the adapted core resolver.')
        records.append({'source': name, 'packaged': packaged, 'source_sha256': entry['sha256'],
                        'packaged_sha256': digest(current), 'adapted': name in adapted, 'retained': True})
    return {'product_name': 'EVA Foton Chat', 'core_version': '2.0.3', 'version': VERSION,
            'edition': 'chat', 'distribution_revision': DISTRIBUTION_REVISION, 'files': records,
            'adaptations': {'scripts/generate_image.py': 'Optional native resolver selector; API default/history/evidence code retained.',
                            'agents/openai.yaml': 'EVA Foton Chat display name and attachment invocation, with no version in the product name.',
                            'chat_documentation': 'Attachment-based user guides and native-only internal agent references; core fidelity/audit controls preserved.',
                            'omitted_local_only': sorted(OMITTED_SOURCE_FILES)}}


def validate_files() -> dict:
    files = sorted(path for path in PACKAGE.rglob('*') if path.is_file())
    scripts = json_files = 0
    for path in files:
        if path.is_symlink() or path.suffix.lower() in {'.pyc', '.pyo', '.exe', '.dll', '.cmd', '.key', '.pem'} or path.name in {'settings.json', '.env'}:
            raise ValueError('Unexpected binary/secret/runtime file in the skill: ' + path.name)
        data = path.read_bytes()
        if path.suffix == '.py':
            compile(data.decode('utf-8-sig'), str(path), 'exec')
            scripts += 1
        elif path.suffix == '.json':
            json.loads(data.decode('utf-8-sig'))
            json_files += 1
    new_docs = ['SKILL.md', 'CORE.md', 'README.md', 'README.pt-BR.md', 'HOW_TO_USE.md', 'HOW_TO_USE.pt-BR.md']
    new_docs += [p.relative_to(PACKAGE).as_posix() for p in (PACKAGE / 'references').glob('*.md')]
    for name in new_docs:
        path = PACKAGE / name
        text = path.read_text(encoding='utf-8')
        for target in re.findall(r'\]\(([^)]+)\)', text):
            if target.startswith(('https://', 'http://', '#')):
                continue
            target = target.split('#', 1)[0]
            if target and not (path.parent / target).is_file():
                raise ValueError('Broken online documentation link: ' + name + ': ' + target)
    return {'files': len(files), 'python_scripts_compiled': scripts, 'json_files_parsed': json_files,
            'new_document_links_checked': len(new_docs)}


def member_bytes(source: Path | bytes) -> bytes:
    return source if isinstance(source, bytes) else source.read_bytes()


def gemini_members(members: dict[str, Path | bytes], maximum_bytes: int = 100_000_000) -> dict[str, bytes]:
    """Only adapt documentation transport; runtime/evidence/image bytes stay intact."""
    result = {}
    for name, source in members.items():
        destination = GEMINI_TEXT_NAMES.get(name, name)
        if destination in result:
            raise ValueError('Gemini filename mapping would overwrite another file.')
        if Path(destination).suffix.lower() not in GEMINI_EXTENSIONS:
            raise ValueError('Unsupported Gemini upload type: ' + name)
        data = member_bytes(source)
        if name.endswith('.md'):
            def retarget(match):
                target = match[2]
                if target.startswith(('https:', 'http:', 'mailto:', '#', '//')):
                    return match[0]
                path, separator, fragment = target.partition('#')
                resolved = posixpath.normpath(posixpath.join(posixpath.dirname(name), path))
                if resolved not in GEMINI_TEXT_NAMES:
                    return match[0]
                mapped = posixpath.relpath(GEMINI_TEXT_NAMES[resolved], posixpath.dirname(name) or '.')
                return match[1] + mapped + (separator + fragment if separator else '') + match[3]
            data = re.sub(r'(\]\()([^\n)]+)(\))', retarget, data.decode('utf-8')).encode('utf-8')
        result[destination] = data
    if 'SKILL.md' not in result:
        raise ValueError('Gemini skill archive requires SKILL.md at its root.')
    if 'CORE-PROVENANCE.json' in result:
        provenance = json.loads(result['CORE-PROVENANCE.json'].decode('utf-8'))
        for record in provenance['files']:
            original = record['packaged']
            if original is None:
                continue
            packaged = GEMINI_TEXT_NAMES.get(original, original)
            packaged_hash = digest(result[packaged])
            if packaged_hash != record['packaged_sha256'] or packaged != original:
                record['distribution_transform'] = ('markdown_link_targets' if original.endswith('.md') else 'text_filename_only')
                record['adapted'] = True
            record.update(packaged=packaged, packaged_sha256=packaged_hash)
        provenance['distribution'] = {'profile': 'gemini', 'text_filename_mapping': GEMINI_TEXT_NAMES,
            'runtime_scripts_unchanged': True, 'original_source_files_unchanged': True}
        result['CORE-PROVENANCE.json'] = (json.dumps(provenance, indent=2) + '\n').encode('utf-8')
    if sum(map(len, result.values())) > maximum_bytes:
        raise ValueError('Gemini upload exceeds the supported total file size.')
    return result


def make_zip(target: Path, members: dict[str, Path | bytes]) -> dict:
    staging = target.with_name(target.name + '.' + secrets.token_hex(8) + '.tmp')
    try:
        with staging.open('xb') as stream:
            with zipfile.ZipFile(stream, 'w', zipfile.ZIP_DEFLATED) as archive:
                for name, source in sorted(members.items()):
                    info = zipfile.ZipInfo(name, date_time=(2026, 12, 22, 0, 0, 0))
                    info.compress_type = zipfile.ZIP_DEFLATED
                    info.external_attr = 0o100644 << 16
                    archive.writestr(info, member_bytes(source))
            stream.flush()
            os.fsync(stream.fileno())
        with zipfile.ZipFile(staging) as archive:
            if archive.testzip() is not None or set(archive.namelist()) != set(members):
                raise ValueError('Release ZIP integrity failure.')
            for name, source in members.items():
                if archive.read(name) != member_bytes(source):
                    raise ValueError('Release ZIP differs from package files.')
        os.replace(staging, target)
    finally:
        if staging.exists():
            staging.unlink()
    return {'file': target.relative_to(HERE).as_posix(), 'bytes': target.stat().st_size,
            'sha256': digest(target.read_bytes()), 'members': len(members)}


def build() -> dict:
    provenance = validate_local_baseline()
    (PACKAGE / 'CORE-PROVENANCE.json').write_text(json.dumps(provenance, indent=2) + '\n', encoding='utf-8', newline='\n')
    frontmatter = validate_frontmatter()
    files = validate_files()
    manifest = json.loads((HERE / 'plugin.json').read_text(encoding='utf-8'))
    if manifest['name'] != frontmatter['name'] or manifest['version'] != VERSION:
        raise ValueError('Plugin/skill identities differ.')
    releases = HERE / 'releases'
    releases.mkdir(exist_ok=True)
    members = {p.relative_to(PACKAGE).as_posix(): p for p in PACKAGE.rglob('*') if p.is_file()}
    gemini = gemini_members(members)
    outputs = [make_zip(releases / 'eva-foton-chat.zip', gemini)]
    plugin_members = {'plugin.json': HERE / 'plugin.json', 'LICENSE': PACKAGE / 'LICENSE', 'NOTICE': PACKAGE / 'NOTICE'}
    plugin_members.update({'skills/eva-foton-chat/' + name: path for name, path in members.items()})
    outputs.append(make_zip(releases / 'eva-foton-chat-openai.zip', plugin_members))
    report = {'product_name': 'EVA Foton Chat', 'version': VERSION, 'edition': 'chat',
        'distribution_revision': DISTRIBUTION_REVISION, 'local_baseline_unchanged': True,
        'local_installer_unchanged': True, 'original_files_verified': len(provenance['files']),
        'core_files_byte_identical': sum(entry['retained'] and not entry['adapted'] for entry in provenance['files']),
        'omitted_local_only_files': sorted(OMITTED_SOURCE_FILES),
        'frontmatter': frontmatter, 'package_checks': files, 'releases': outputs,
        'gemini_upload_profile': {'text_filename_mapping': GEMINI_TEXT_NAMES,
            'extensions': sorted({Path(name).suffix.lower() for name in gemini}),
            'uncompressed_bytes': sum(map(len, gemini.values())), 'runtime_scripts_unchanged': True,
            'markdown_links_retargeted': True},
        'validation_limits': ['The upstream quick_validate.py needs PyYAML, which is not installed; stdlib package checks were used.',
                              'No live Gemini/Codex web import or real image generation was performed.',
                              'Offline transport tests use synthetic images and do not certify photographic fidelity.']}
    (HERE / 'BUILD-REPORT.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n')
    return report


if __name__ == '__main__':
    lock = HERE / '.build.lock'
    with lock.open('x', encoding='ascii') as stream:
        stream.write(str(os.getpid()))
    try:
        print(json.dumps(build(), indent=2))
    finally:
        lock.unlink()
