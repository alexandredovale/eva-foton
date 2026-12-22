# EVA Foton Chat

**Pré-release para testes**, baseada no core 2.0.3. Identificador: `chat-v2.0.3-rc.2`.

A EVA Foton Chat recebe fotografias originais anexadas à conversa e organiza as
evidências e auditorias internamente, usando o gerador nativo disponibilizado
pelo host. Não oferece cadastro ou armazenamento de chaves de API.

A versão local EVA Foton 2.0.3, seu `INSTALL.cmd`, a branch estável `main` e a
release `v2.0.3` permanecem preservados. Esta pré-release pertence a uma branch
separada e não é a versão 2.0.4.

## Correção do upload no Gemini

O teste real da rc.1 foi bloqueado pelo Gemini: "Não foi possível enviar
\"CITATION.cff\". Tente usar outro tipo de arquivo." A rc.2 corrige o formato do
pacote de importação, preservando o conteúdo da citação, licença e aviso autoral
em arquivos `.txt`. Os links Markdown são ajustados, todos os tipos de arquivo e
o limite total são verificados pelo build, preservando scripts operacionais,
evidências e imagens. O ZIP OpenAI mantém sua estrutura e
os nomes canônicos. A rc.1 é mantida como histórico; a importação da rc.2 ainda
precisa ser testada pelo usuário.

## Documentação adequada ao chat

Os guias em português e inglês agora partem das fotos anexadas, pedidos na
conversa e entrega de imagens/checkpoint no próprio chat. O core e os contratos
identificam caminhos, arquivos e comandos como operações internas do agente.
Foram retirados do pacote Chat os manuais de API, o instalador e os guias
exclusivos da edição local; seus originais permanecem intactos. Os controles de
evidência, autoria, auditoria e continuidade foram mantidos.

## Downloads e instalação

- [Skill para importação, incluindo Gemini quando disponível](https://github.com/alexandredovale/eva-foton/releases/download/chat-v2.0.3-rc.2/eva-foton-chat.zip)
- [Pacote de plugin OpenAI/Codex](https://github.com/alexandredovale/eva-foton/releases/download/chat-v2.0.3-rc.2/eva-foton-chat-openai.zip)
- [Instruções de instalação](https://github.com/alexandredovale/eva-foton/releases/download/chat-v2.0.3-rc.2/INSTALLATION.pt-BR.md)
- [Hashes SHA-256](https://github.com/alexandredovale/eva-foton/releases/download/chat-v2.0.3-rc.2/SHA256SUMS.txt)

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

- Passaram 41 testes offline: 31 de transporte e 10 de tipos, nomes, links, integridade, colisões e tamanho do pacote Gemini; o resultado está em `chat/TEST-REPORT.json`.
- O build verifica a estrutura dos ZIPs, lê os arquivos arquivados de volta e confere os hashes da base local e do `INSTALL.cmd`.
- Os testes são sintéticos e não comprovam fidelidade fotográfica ou compatibilidade de uma conta online.
- O host precisa oferecer geração nativa, visão, bytes completos, Python 3.11+, Pillow, arquivos internos e entrega de downloads. Recursos ausentes produzem bloqueio explícito.
- O validador upstream da skill depende de PyYAML, ausente no ambiente local; foram aplicadas as verificações documentadas de metadados, links, JSON e sintaxe Python sem instalar dependências.

O [plano de aceitação](https://github.com/alexandredovale/eva-foton/blob/chat-v2.0.3-rc.2/chat/ACCEPTANCE.md)
lista os testes e aprovações pendentes. **A promoção para 2.0.4 ocorrerá somente
depois dos testes reais, resolução dos achados e respectivas aprovações explícitas.**
