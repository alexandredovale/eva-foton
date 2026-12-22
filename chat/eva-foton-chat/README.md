# EVA Foton Chat

**Version:** 2.0.3. Based on the preserved EVA Foton 2.0.3 core.

**Status:** pre-release for evaluation (`chat-v2.0.3-rc.2`). Real-host tests and explicit approvals are required before any promotion to 2.0.4. [Installation instructions](https://github.com/alexandredovale/eva-foton/blob/chat-v2.0.3-rc.2/chat/INSTALLATION.pt-BR.md).

Install the skill using your chat platform's supported skill/plugin interface. Attach the original product photographs in a conversation and ask:

```text
Use EVA Foton Chat on these attached photos.
```

The agent handles evidence, generation, audits and internal files. You do not create product folders, run commands or install an IDE. Results are delivered in the conversation with a downloadable audit/checkpoint when the host supports file delivery.

You may also request a supported Advanced mode in ordinary language:

```text
Use EVA Foton Chat to create two automatic UGC scenes from these photos, without people.
Use EVA Foton Chat with these photos and the attached custom scene JSON.
```

The standard is neutral studio, one planned output per original. Initial delivery is 4K/3:2 unless explicit choices or identifiable generator configuration resolves otherwise. Exact source inscriptions/logos, structural identity, two visual audit passes, v00-v03, source/output hashes, frozen settings, pending-outcome protection and checkpoints remain required.

Chat uses the native generator available in the conversation, without API-key setup, storage or external API execution. The separate local EVA Foton 2.0.3 edition keeps its existing optional API configuration through `INSTALL.cmd`. Local-only user guides, the installer and API-setup manuals are omitted from Chat. Shared core validators remain for the native transport; its internal contracts are adapted to attachments and chat delivery.

The package does not include an image model or grant platform tools. The active chat must provide native generation, access to full attachment/result bytes, visual inspection, Python 3.11+, Pillow and internal files. Unsupported hosts report the missing capability without faking controls. Online import/generation still needs validation in the intended account. See [host compatibility](references/host-compatibility.md).

For Gemini, the skill ZIP has `SKILL.md` at its root. For supported OpenAI web distribution, use the separate plugin wrapper provided alongside the skill ZIP and the platform's supported installation workflow; a ZIP is not automatic catalog publication. The local application and local skill are not modified or reconfigured.

The Gemini upload profile carries citation, license and copyright notice in supported `.txt` files with matching documentation links. Their text and all operational scripts, evidence and images are preserved. The source repository and OpenAI package retain canonical filenames. This packaging correction still requires a new import test in the actual Gemini account.

[Portuguese instructions](README.pt-BR.md). [Chat workflow](references/chat-workflow.md). [Internal 2.0.3 controls adapted to Chat](CORE.md). [Core license](LICENSE).
