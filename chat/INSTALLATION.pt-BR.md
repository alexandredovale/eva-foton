# Instalação da EVA Foton Chat

**Status:** pré-release para testes. **Versão do pacote e core:** 2.0.3.
Identificador desta pré-release: `chat-v2.0.3-rc.2`.

Esta edição recebe fotografias anexadas à conversa e utiliza o gerador nativo
disponível na plataforma, sem cadastro de chave de API. A versão local EVA Foton
2.0.3 e a configuração opcional de chave pelo seu `INSTALL.cmd` permanecem intactas.
A promoção para 2.0.4 depende de testes reais e aprovações explícitas.

## Downloads

Baixe os arquivos na [página desta pré-release](https://github.com/alexandredovale/eva-foton/releases/tag/chat-v2.0.3-rc.2).
Em Assets, escolha um pacote:

| Arquivo | Uso |
|---|---|
| `eva-foton-chat.zip` | Importação como skill, com `SKILL.md` na raiz, incluindo Gemini quando disponível. |
| `eva-foton-chat-openai.zip` | Pacote de plugin OpenAI, com `plugin.json` e `skills/eva-foton-chat/`. |
| `SHA256SUMS.txt` | Hashes dos dois ZIPs e destas instruções. |

Escolha o ZIP anexado em Assets. O arquivo automático **Source code (zip)** do
GitHub contém o repositório e tem outra estrutura. Cada instalação usa apenas o
pacote correspondente ao formato suportado pelo host.

## Gemini

A rc.2 corrige a rejeição de `CITATION.cff` relatada no upload da rc.1. O ZIP para
Gemini preserva citação, licença e aviso autoral como `CITATION.txt`, `LICENSE.txt`
e `NOTICE.txt`, com os links de documentação ajustados. O build verifica os tipos
de todos os arquivos internos. Os scripts de execução e as evidências mantêm seus
bytes; os originais do repositório e o formato do pacote OpenAI são preservados.
Baixe o ZIP desta candidata; o arquivo da rc.1 continua disponível apenas como
histórico do teste anterior.

Quando a sua conta oferecer importação de skills:

1. Abra [Gemini](https://gemini.google.com/).
2. Na barra lateral, abra **Personalizar / Customize**, depois **Skills**.
3. Escolha **Criar / Create**, depois **Upload**.
4. Selecione `eva-foton-chat.zip`, mantendo a estrutura completa do pacote.
5. Revise o nome **EVA Foton Chat** e conclua em **Criar / Create**.
6. Em uma conversa, use `/` ou `@`, conforme a interface, para selecionar a skill.
7. Anexe as fotos originais do mesmo produto e envie:

```text
Use EVA Foton Chat nas fotos anexadas.
```

A importação é feita no gerenciador de skills. Depois de instalada, a skill
recebe as fotos pela conversa; o usuário não precisa criar pastas de produto.

O Gemini documenta importação de um `SKILL.md`, pasta ou ZIP, mas scripts de
skills não podem fazer requisições externas. A edição Chat usa geração nativa.
Importar com sucesso não comprova que a conta disponibiliza todos os recursos de
execução e auditoria exigidos pela EVA Foton. Essa validação faz parte dos testes
desta pré-release. [Instruções oficiais](https://support.google.com/gemini/answer/17094296?hl=en).

## OpenAI / Codex / ChatGPT

`eva-foton-chat-openai.zip` é o pacote para distribuição como plugin. Esta
pré-release no GitHub **não publica nem instala o plugin no catálogo da OpenAI**.

Para testes, o responsável pela integração deve usar o fluxo de importação,
autoria ou distribuição de plugins disponível na sua conta/workspace e fornecer
esse ZIP. Quando houver apenas instalação por catálogo, será necessário preparar
a publicação ou disponibilização aprovada no workspace antes do teste no chat.
O nome dos menus e a disponibilidade dependem da superfície e das permissões.

Para publicação pública, o responsável envia o ZIP pelo painel de plugins,
resolve as verificações, solicita revisão e publica quando aprovado. Estas etapas
não foram executadas por esta pré-release. [Procedimento oficial](https://developers.openai.com/plugins/deploy/submission).

Depois de o plugin/skill estar instalado e disponível na conversa, anexe as
fotografias e peça:

```text
Use EVA Foton Chat nas fotos anexadas.
```

No Codex, a chamada da skill é `$eva-foton-chat` onde esse mecanismo de menção
estiver disponível. Instalar apenas no computador não sincroniza automaticamente
uma skill para outra sessão online. Não envie o ZIP em uma conversa comum
esperando que isso registre o plugin.

## Requisitos e comportamento esperado

O host precisa oferecer geração nativa com referências, inspeção visual, acesso
aos bytes completos dos anexos e resultados, Python 3.11+, Pillow, arquivos
internos e entrega de downloads. A skill verifica o que estiver realmente
disponível e informa bloqueios. Não instala dependências automaticamente, não
pede chave de API e não reduz os controles para simular compatibilidade.

O padrão é estúdio neutro, uma saída planejada por foto original, inicialmente
4K e 3:2. Escolhas explícitas e configurações identificáveis do gerador são
resolvidas antes do início. A dimensão real é medida; uma ferramenta incompatível
não autoriza redução automática nem upscale para aprovar a entrega.

Permanecem obrigatórios: descrições individuais e verdade global, preservação de
geometria e inscrições/logos, conciliação de vistas, congelamento, reservas
exclusivas, duas auditorias visuais, limite v00-v03 e bloqueio de chamadas com
desfecho incerto. As imagens aprovadas são entregues na conversa junto ao
checkpoint de auditoria quando o host permite downloads. Para retomar após perda
da sessão, anexe o último checkpoint; operações pendentes continuam exigindo
conciliação antes de qualquer nova geração.

## Atualização e avaliação

Uma nova release no GitHub não atualiza automaticamente as instalações. Importe
ou substitua o pacote pelo mecanismo suportado na plataforma e preserve os
checkpoints anteriores. No Gemini, a documentação orienta reenviar a skill
completa ao atualizar os arquivos.

Registre o host, tipo de conta, pacote/tag, etapas realizadas, bloqueios, bytes e
dimensões reais, resultados das duas auditorias e checkpoint. Relate falhas sem
anexar chaves, credenciais ou material não autorizado. Os testes offline são
sintéticos; não substituem uma avaliação real de fidelidade fotográfica.

Nenhuma aprovação de ambiente online, publicação no catálogo ou promoção para
2.0.4 deve ser presumida a partir deste download.
