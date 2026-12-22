# Como usar EVA Foton Chat

Versão: 2.0.3. Candidata: `chat-v2.0.3-rc.2`; homologação online pendente.

## Comece na conversa

Instale EVA Foton Chat pelo mecanismo de skills/plugins suportado pela plataforma. Em uma conversa, selecione a skill, anexe as fotografias originais do mesmo produto e envie:

```text
Use EVA Foton Chat nas fotos anexadas.
```

O agente organiza internamente evidências, geração, auditorias visuais e registros de continuidade. Você não precisa fornecer diretório de produto, criar pastas, executar terminal ou cadastrar chave de API. A geração usa a ferramenta nativa disponível naquela conversa. Produtos diferentes não compartilham evidências; quando o agrupamento não estiver claro, ele precisa ser esclarecido.

O estúdio standard é automático: fundo neutro, materiais fiéis, apresentação fotográfica premium e uma saída planejada por original selecionado. A entrega inicial é 4K e 3:2, salvo escolha explícita ou preferência configurada e identificável do gerador, resolvida antes do início. Detalhes confirmados se propagam entre superfícies correspondentes das vistas, sem revelar construção oculta.

## Descreva o resultado desejado

| Modo | Apresentação | Exemplo de pedido na conversa |
|---|---|---|
| Studio | Fundo neutro, sem cenário, adereços ou pessoas. | Use EVA Foton Chat nestas fotos em estúdio. |
| Advanced studio | Estúdio com sua direção de luz, câmera, enquadramento ou estilo, sustentada pelas fontes. | Use EVA Foton Chat em estúdio avançado, com luz suave direcional e enquadramento completo. |
| Scene | Produto em um ambiente, sem pessoas ou mãos. | Use EVA Foton Chat com um cenário editorial calmo, sem pessoas. |
| UGC | Linguagem natural, espontânea, semelhante à de celular; pessoas opcionais. | Use EVA Foton Chat e crie dois cenários UGC automáticos, sem pessoas. |
| Lifestyle | Fotografia profissional de uso, com interação humana sustentada pelas evidências. | Use EVA Foton Chat em lifestyle, mostrando uma interação compatível apenas com as mãos. |

Em `custom`, escreva o cenário na mensagem ou anexe seu JSON de cena junto às fotos. Identifique qual anexo contém o briefing. A descrição define cenário, estilo, câmera, enquadramento, ação e restrições; o agente preserva o original e resolve conflitos antes da geração. O JSON é opcional e não é solicitado um caminho no sistema de arquivos.

Em `auto`, delegue explicitamente a criação da quantidade desejada de cenários distintos. O agente os elabora após reconciliar as evidências do produto, respeita suas restrições parciais e mantém características não comprovadas como desconhecidas. A quantidade de casos conta cenários, não um novo orçamento de correções. Direção custom e autoria automática não são combinadas no mesmo caso.

Estilo, iluminação, direção de câmera sustentada pelas fontes, enquadramento, pessoas e ação podem ser descritos em linguagem natural. Uma vista nova não autoriza inventar o lado não observado. Estúdio mantém fundo neutro; ambientação pertence a scene, UGC ou Lifestyle. Scene não tem pessoas; UGC pode não ter pessoas; Lifestyle exige uso ou interação sustentados pelas fontes. A execução premium preserva a linguagem fotográfica de cada modo.

## Sintaxe opcional na conversa

Linguagem natural é suficiente. Onde houver menção à skill, estas formas opcionais são pedidos no chat, não comandos de terminal:

```text
$eva-foton-chat
$eva-foton-chat studio --res 4K --ratio 3:2
$eva-foton-chat advanced studio --lighting "Soft directional light"
$eva-foton-chat advanced ugc auto --cases 2 --ratio 9:16
$eva-foton-chat advanced lifestyle custom
Siga a descrição de cenário anexada a esta mensagem.
```

A plataforma pode usar `/` ou `@` para selecionar a mesma skill. `standard` e `advanced` são perfis; `studio`, `scene`, `ugc` e `lifestyle` são modos. Auto/custom pertencem aos modos com cenário. Omitir a estratégia de cenário significa custom, salvo delegação explícita de autoria. Standard aceita escolhas de entrega; direção criativa de estúdio pertence a Advanced. Contradições permanecem pendentes, sem uma escolha silenciosa entre instruções conflitantes.

## Escolhas de entrega

Você pode pedir na mensagem uma classe de resolução (`1K`, `2K`, `4K`, `8K`) e uma proporção (`1:1`, `3:2`, `2:3`, `16:9`, `9:16`). São contratos de entrega do core, não uma garantia de que toda ferramenta nativa aceite cada combinação. Os bytes reais recebidos são medidos. Combinações sabidamente incompatíveis bloqueiam a geração; não há redução silenciosa, troca de modelo ou upscale para alegar conformidade.

| Proporção | Mínimo 1K | Mínimo 2K | Mínimo 4K | Mínimo 8K |
|---|---|---|---|---|
| 1:1 | 1024 x 1024 | 2048 x 2048 | 4096 x 4096 | 8192 x 8192 |
| 3:2 | 1248 x 832 | 2496 x 1664 | 4992 x 3328 | 9984 x 6656 |
| 2:3 | 832 x 1248 | 1664 x 2496 | 3328 x 4992 | 6656 x 9984 |
| 16:9 | 1344 x 756 | 2720 x 1530 | 5440 x 3060 | 10880 x 6120 |
| 9:16 | 756 x 1344 | 1530 x 2720 | 3060 x 5440 | 6120 x 10880 |

A solicitação de execução controla a entrega. O texto do cenário não substitui silenciosamente essas definições. Mudanças após o início exigem um novo processamento explicitamente solicitado, sem reiniciar ou ocultar uma tentativa pendente.

## Evidências, correções e o que você recebe

O agente inspeciona todos os originais selecionados, reconcilia fatos comuns e incertezas e prepara critérios rastreáveis antes da geração. Sua redação é preservada, e as instruções operacionais equivalentes são revisadas em inglês. Inscrições, logotipos e grafismos originais do produto mantêm exatamente o desenho, o idioma e as superfícies demonstrados pelas fotos. Familiaridade com a marca não pode substituir a revisão estrutural do objeto.

Cada resultado exige auditoria da imagem inteira e auditoria de detalhes e identidade. Textos finos, marcas e estruturas que definem a revisão são inspecionados em regiões da resolução integral. Uma prévia convincente ou um JSON válido não concede aprovação. Evidência obrigatória ausente ou detalhe exigido ilegível bloqueia a seleção.

Cada saída planejada permite uma versão inicial v00 e até três correções, v01-v03. Chamadas/reservas que falham ou têm desfecho incerto contam; resultados desconhecidos são conciliados antes de nova geração. Saídas aprovadas não são geradas novamente. Uma correção revisa a imagem inteira e todas as invariantes.

Você recebe as fotografias aprovadas na conversa, contagens aprovadas/planejadas, dimensões medidas e limitações, além de um checkpoint de auditoria e continuidade para download quando o host permitir. Resultados rejeitados ou não verificados não são contabilizados como aprovados. O agente mantém travas, prompts e histórico internamente; não pede que você organize pastas de produto.

## Continue depois

Na mesma conversa, peça para continuar. Se a sessão perder os arquivos internos, anexe o último checkpoint e peça a retomada. O agente verifica fontes, contratos originais, tentativas consumidas, aprovações e resultados pendentes antes de prosseguir. A memória da conversa não substitui evidências ausentes. O checkpoint anterior permanece rastreável; a mudança de nome não reinicia o histórico.

Se o host não oferecer geração nativa, bytes completos dos anexos/resultados, inspeção visual em resolução integral, Python/Pillow ou armazenamento interno, a skill informa o bloqueio concreto. Ela não pede a instalação de um ambiente local de desenvolvimento, nem inventa verificações ou reduz os controles de fidelidade. A configuração de API da edição local permanece separada da edição Chat.
