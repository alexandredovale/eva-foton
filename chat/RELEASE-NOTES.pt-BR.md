# EVA Foton Chat

**Pré-release para testes**, baseada no core 2.0.3. Identificador: `chat-v2.0.3-rc.1`.

A EVA Foton Chat recebe fotografias originais anexadas à conversa e organiza as
evidências e auditorias internamente, usando o gerador nativo disponibilizado
pelo host. Não oferece cadastro ou armazenamento de chaves de API.

A versão local EVA Foton 2.0.3, seu `INSTALL.cmd`, a branch estável `main` e a
release `v2.0.3` permanecem preservados. Esta pré-release pertence a uma branch
separada e não é a versão 2.0.4.

## Downloads e instalação

- [Skill para importação, incluindo Gemini quando disponível](https://github.com/alexandredovale/eva-foton/releases/download/chat-v2.0.3-rc.1/eva-foton-chat.zip)
- [Pacote de plugin OpenAI/Codex](https://github.com/alexandredovale/eva-foton/releases/download/chat-v2.0.3-rc.1/eva-foton-chat-openai.zip)
- [Instruções de instalação](https://github.com/alexandredovale/eva-foton/releases/download/chat-v2.0.3-rc.1/INSTALLATION.pt-BR.md)
- [Hashes SHA-256](https://github.com/alexandredovale/eva-foton/releases/download/chat-v2.0.3-rc.1/SHA256SUMS.txt)

Use o ZIP correspondente ao formato suportado pela plataforma. Os arquivos
automáticos **Source code** do GitHub contêm o repositório e não substituem os
pacotes anexados em Assets.

No Gemini, quando disponível: **Personalizar / Customize → Skills → Criar /
Create → Upload**, selecione `eva-foton-chat.zip`, revise e conclua. Depois,
selecione a skill na conversa, anexe as fotografias e peça:

```text
Use EVA Foton Chat nas fotos anexadas.
```

O pacote OpenAI precisa do mecanismo de instalação/distribuição de plugins
suportado na conta ou workspace. Publicar este ZIP no GitHub não registra o
plugin no catálogo OpenAI. A importação/publicação e a homologação online ainda
estão pendentes. Consulte as instruções completas acima.

## Controles preservados

Descrições por original, verdade global, conciliação entre vistas, inscrições e
logos preservados em suas superfícies, prompts em seis blocos, congelamento de
evidências e parâmetros, reservas exclusivas, duas auditorias visuais, v00-v03,
hashes medidos e checkpoints com histórico. Chamadas incertas não são reenviadas
automaticamente. A edição reconhece checkpoints da adaptação anterior de anexos.

## Validação e limitações

- 31 testes offline de transporte passaram, sem geração real ou acesso a credenciais de imagem.
- O build verifica a estrutura dos ZIPs, lê os arquivos arquivados de volta e confere os hashes da base local e do `INSTALL.cmd`.
- Os testes são sintéticos e não comprovam fidelidade fotográfica ou compatibilidade de uma conta online.
- O host precisa oferecer geração nativa, visão, bytes completos, Python 3.11+, Pillow, arquivos internos e entrega de downloads. Recursos ausentes produzem bloqueio explícito.
- O validador upstream da skill depende de PyYAML, ausente no ambiente local; foram aplicadas as verificações documentadas de metadados, links, JSON e sintaxe Python sem instalar dependências.

O [plano de aceitação](https://github.com/alexandredovale/eva-foton/blob/chat-v2.0.3-rc.1/chat/ACCEPTANCE.md)
lista os testes e aprovações pendentes. **A promoção para 2.0.4 ocorrerá somente
depois dos testes reais, resolução dos achados e respectivas aprovações explícitas.**
