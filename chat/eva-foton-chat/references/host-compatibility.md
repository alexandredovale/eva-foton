# Host compatibility

EVA Foton Chat is the attachment-based edition, version 2.0.3, not a claim of live platform certification. It uses only the host's native generator and offers no API-key setup or storage. Public documentation was consulted during preparation; features depend on account, runtime and tool exposure. Validate the actual host session before generating.

## Gemini Apps

Gemini documents importing a `SKILL.md`, folder or ZIP with supported reference files, including Python scripts. Scripts requiring internet access/external requests are not supported. This edition uses the host's native generator, not a script that calls Gemini's API. Import success does not prove that the skill can invoke generation, access exact attachment/result bytes, run Python/Pillow or inspect 100% crops. Those capabilities must be available in the actual chat; otherwise report a blocker without claiming the complete pipeline works.

Official references:
- [Create and manage skills](https://support.google.com/gemini/answer/17094296?hl=en)
- [Skill feature compatibility](https://support.google.com/gemini/answer/18560919?hl=en)

## Codex and ChatGPT

OpenAI documents image references and native image generation in supported conversational surfaces. Availability, tools and limits vary by surface and workspace. Standalone local skills are not automatically synced into a cloud chat. For installable distribution across supported OpenAI web surfaces, the documented distribution route is a plugin containing skills; packaging a skill ZIP alone does not register it in a catalog or grant tools. The repository build also provides a separate OpenAI plugin wrapper; install/import it through the host's supported plugin workflow. No online installation/publication is performed by the local build.

Official references:
- [Build skills and distribution](https://learn.chatgpt.com/docs/build-skills)
- [Plugin package format](https://developers.openai.com/plugins/build/plugins)
- [Image input](https://learn.chatgpt.com/docs/image-inputs)
- [Image generation](https://learn.chatgpt.com/docs/image-generation)
- [Cloud runtime capabilities](https://learn.chatgpt.com/docs/environments/cloud-environments)

## Required controls

| Capability | If unavailable |
|---|---|
| Full source bytes and visual inspection | Block evidence approval; never invent hashes or infer unreadable content. |
| Python 3.11+ / Pillow / internal writable files | Block the full controlled workflow; do not ask the user to create folders or install a local IDE. |
| Native generator accepting required references | Preserve feasible evidence work and report the exact generation blocker. |
| Required native resolution/ratio | Do not spend an attempt when incompatibility is known; never silently downgrade/upscale. |
| Full output bytes and detail inspection | Preserve reservation/return and block selection or new calls until reconciled. |
| Durable files / checkpoint delivery | Explain continuation limitations; chat memory does not replace retained history. |

Source evidence, double audit, exact original marks, anti-prior geometry, v00-v03, frozen settings and honest status are identical requirements on every host. There is no automatic reduced-control mode.
