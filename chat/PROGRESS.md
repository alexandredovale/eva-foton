# EVA Foton Chat preparation

## Current candidate: chat-v2.0.3-rc.2

Package/core version remains 2.0.3. The local edition, INSTALL.cmd, stable main
and v2.0.3 release are preserved. Promotion to 2.0.4 is blocked pending actual
host tests and explicit user approval. Only chat/ changes belong to this work.
Unrelated sales/ files are outside scope.

The user reported an actual rc.1 Gemini import failure: CITATION.cff was refused.
HOST-TESTS.json records that failure and leaves rc.2 import/generation pending.
The rc.1 release and its assets remain historical records, not overwritten.

Completed corrections:
- Gemini ZIP maps citation/license/notice to supported .txt filenames without
  changing their text; Markdown targets and provenance follow the mapping.
- Upload types, root SKILL.md, expanded size, mapping collisions and ZIP bytes
  are checked. The OpenAI wrapper retains canonical filenames and structure.
- Both user guides and package READMEs use attached photos, conversational
  direction, chat delivery and checkpoint reattachment without user directories.
- CORE and references explicitly assign paths/JSON/locks/helper calls to the
  internal agent runtime. Active execution uses native reservation/return only.
- Local-only guides, installer and API-setup manuals are omitted from Chat;
  original local files and shared validation algorithms remain intact.
- Evidence, material-aware authorship, exact marks/topology, six-block prompts,
  source coverage, double visual audits, v00-v03, unknown outcomes, ownership,
  frozen settings and checkpoint controls are retained.
- All 41 offline tests passed (31 transport, 10 packaging); hashes of tested
  sources are in TEST-REPORT.json. No real image generation or image credentials.
- Build checked 67 original source files and the local installer baseline,
  compiled Python, parsed JSON, checked active documentation links and read both
  generated ZIPs back. No local source changes or dependency installation.

Publication uses the existing codex/chat-prerelease-2.0.3 branch, a new rc.2 tag,
both ZIPs, installation instructions and SHA256SUMS.txt. Candidate source is
ready for commit/publication. Durable publication stages and the final remote
verification are recorded in ignored .publication/result-rc2.json, with the
published state independently visible on GitHub. Do not infer publication from
this preparation log alone.

## Earlier work

The attachment edition was isolated from the measured 67-file local 2.0.3 base.
It introduced internal attachment staging, native reservation/recording, exact
return preservation and a core-compatible PNG carrier, export/restore, ownership
transfer reconciliation, and 31 offline transport tests. The public product was
renamed EVA Foton Chat; the user renamed its parent directory to chat/.

The rc.1 prerelease was published from commit
32cb2925ae553e90843532d012b4add344fd6240 on the separate codex branch. Four release
assets were downloaded anonymously and hash-verified. The subsequent user import
failure is the reason for rc.2. Original publication details remain in ignored
.publication/result.json and the rc.1 GitHub release.

## Remaining acceptance

- Re-import rc.2 through the actual Gemini account's supported interface.
- Validate OpenAI installation/distribution through a supported account workflow;
  GitHub publication does not register a catalog plugin.
- Check native generation, source/result bytes, Python/Pillow, full-resolution
  inspection and file delivery in each host claimed to work.
- Process authorized real photos and inspect both visual passes; evaluate modes,
  corrections and checkpoint continuation before claiming compatibility.
- Obtain explicit functional approval and separate authorization for 2.0.4.

The upstream validator needs PyYAML, absent locally; documented stdlib checks
were used without installing dependencies. Offline fixtures do not establish
photographic fidelity or online compatibility. Missing host capabilities remain
blockers rather than permission to weaken controls.
