# EVA Foton Chat

**Versão:** 2.0.3. Distribuição separada para fotos anexadas à conversa. O nome público é apenas EVA Foton Chat; a revisão técnica fica nos metadados internos. A versão local 2.0.3 e seu `INSTALL.cmd` permanecem intactos.

**Canal:** pré-release `chat-v2.0.3-rc.1`, para testes e aprovações. A promoção para 2.0.4 está pendente e não é automática. [Instalação](INSTALLATION.pt-BR.md), [notas da pré-release](RELEASE-NOTES.pt-BR.md) e [plano de aceitação](ACCEPTANCE.md).

- `eva-foton-chat/`: skill completa para instalação em um host compatível, com chamada `$eva-foton-chat`.
- `releases/eva-foton-chat.zip`: pacote com `SKILL.md` na raiz, destinado à importação de skill, incluindo Gemini quando disponível.
- `releases/eva-foton-chat-openai.zip`: plugin portátil com `plugin.json` e `skills/eva-foton-chat/`, para os mecanismos de distribuição OpenAI compatíveis.
- `SOURCE-BASELINE.json` e `BUILD-REPORT.json`: hashes da base local e verificações do pacote.
- `tests/`: testes offline com arquivos isolados em `.validation/`; não entram nos ZIPs.

Os ZIPs atuais têm nomes fixos, sem versão no nome. A versão 2.0.3 é registrada nos metadados e nas informações da release; a revisão do pacote é interna. `releases/archive/` conserva os pacotes anteriores apenas para histórico.

Após instalar pelo mecanismo suportado na plataforma, anexe as fotos e escreva:

```text
Use EVA Foton Chat nas fotos anexadas.
```

As pastas, travas, descrições e auditorias são internas à execução. O usuário recebe as imagens e um checkpoint para download. Não há instalação de software local para esse caminho.

Chat usa o gerador nativo disponibilizado pela plataforma e não oferece cadastro/armazenamento de chaves nem execução por API externa. A configuração de chave por `INSTALL.cmd` continua exclusiva do fluxo da versão local 2.0.3. A mudança de nome não reduz evidências, auditorias, congelamento, limite v00-v03 ou proteção contra reenvios incertos. Checkpoints da edição anterior de anexos continuam reconhecidos e não são reescritos na restauração.

O host precisa fornecer gerador nativo, visão, bytes completos dos anexos/resultados, Python 3.11+, Pillow e armazenamento interno. Se faltar algum recurso, a skill informa o bloqueio sem reduzir os controles. Importar um ZIP não concede ferramentas ausentes. O plugin não foi publicado no catálogo nem instalado em uma conta online.

Os contratos, referências e algoritmos da 2.0.3 foram copiados. A única adaptação ao script original `generate_image.py` é permitir que o transporte nativo reutilize o resolvedor; o comportamento do código legado e os gates de histórico/evidências continuam preservados. A interface recebe o nome próprio EVA Foton Chat. Documentação e helpers legados de API permanecem como parte do core preservado, sem serem oferecidos como execução da edição Chat. O manifesto `CORE-PROVENANCE.json` registra as diferenças. [Instruções de uso](eva-foton-chat/README.pt-BR.md).

Verificações locais:

```text
python -B -m unittest discover -s chat/tests -v
python -B chat/build.py
```

Esses comandos são de manutenção, executados na raiz deste projeto. Não são etapas do usuário final. A validação real de importação, anexos, geração e auditoria no Gemini/Codex web deve ocorrer na conta de destino; os testes locais não substituem essa homologação.
