# EVA Foton Chat preparation

## Authorized pre-release preparation

Prepare a GitHub pre-release in the existing `alexandredovale/eva-foton`
repository, based on local/core 2.0.3. Include both ZIPs and installation
instructions. Keep the stable main branch, local 2.0.3 and INSTALL.cmd intact.
Use a separate `codex/` branch and `chat-v2.0.3-rc.1` tag. Do not promote to
2.0.4 before real-host tests and explicit approvals. No image generation or
OpenAI/Gemini account installation is authorized by this publication step.

Completed for this candidate: installation/release notes, acceptance gates,
31 passing offline tests, regenerated/verified ZIPs and SHA-256 manifest.
Pending publication steps: source commit, remote asset upload and verification.
The publication result is recorded in ignored `.publication/result.json` and
on the GitHub pre-release page; it is not an approval of a live image workflow.

Current update: the public product is EVA Foton Chat, with version 2.0.3 stored
separately and distinct `eva-foton-chat` identity. Chat uses native generation
without API-key setup/storage and retains compatibility with previous attachment
checkpoints. All 31 offline tests pass. ZIP names are fixed without a version suffix.
Only `chat/` changes; local 2.0.3 and INSTALL.cmd are checked against their hashes.

Scope: a separate chat-attachment edition based on the working local 2.0.3.
All new files and validation artifacts stay under `chat/` (renamed by the user).

Completed:
- Read the local skill, deterministic core, evidence/audit contracts, and art direction.
- Confirmed that local desktop dependencies are separate from the skill runtime.

Completed implementation:
- Preserved a measured baseline of 67 original files and copied the core into an isolated package.
- Added chat intake, internal workspace handling, native reservation/return controls, and checkpoint export/restore.
- Documented capability blockers and chat delivery/resume without manual folders.
- Passed 31 offline synthetic transport tests; no model calls or private credentials.
- Added a portable OpenAI plugin manifest and an offline packaging/validation command.
- Verified parallel reservations consume exactly one attempt and exports share the native mutation lock.
- Verified resumed return recording preserves the original request under reconciled ownership transfer.
- Built and read back both release ZIPs; every archived file matches the source package.
- Rechecked all 67 original files against their initial hashes; local 2.0.3 is unchanged.
- Added a separate integrity baseline for the local INSTALL.cmd.
- Renamed the skill folder, invocation, public metadata, plugin and documentation to EVA Foton Chat.
- Kept version 2.0.3 and distribution revision in metadata, without version suffixes in public product or ZIP names.
- Preserved legacy checkpoint history and verified that the Chat transport refuses API contracts before credential access.

Local preparation is complete. Release hashes and package checks are in `BUILD-REPORT.json`.

Remaining platform validation:
- Import/install through the target account's supported Gemini/OpenAI mechanism.
- Verify the actual chat exposes the required native generator, source/result bytes,
  Python/Pillow, full-resolution vision and file delivery.
- Run a real-photo workflow and inspect both audit passes in that host.

The bundled upstream skill validator could not run because PyYAML is absent.
The build performs explicit standard-library checks for the package's frontmatter, interface, links, JSON and Python syntax without installing dependencies.

Live Gemini/Codex web import and image generation are not performed by this local build.
