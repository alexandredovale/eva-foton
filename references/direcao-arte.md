# Direção de arte para fotografia fiel de produto

Direcao de arte para ensaios de qualquer marca. Somente estudio, sem ambientacoes ou video.

## Atalhos semânticos

Os atalhos são abreviações de linguagem natural, não funções oficiais de um fornecedor. Sempre expanda seu significado no prompt, pois outra IA pode não conhecê-los.

| Atalho | Aplicação neste fluxo |
|---|---|
| `/studio` | Fundo neutro, luz de estúdio e sombras plausíveis. |
| `/softbox` | Luz ampla e difusa, reflexos suaves, volume legível. |
| `/catalog` ou `/packshot` | Apresentação limpa, produto e proporções fiéis. |
| `/preserve` | Preservar geometria, peças, textos, logotipo, cor e acabamento. |
| `/nodistortion` | Preservar planos e linhas, sem deformar estrutura ou grafismos. |
| `/photoreal` | Física de luz plausível, materiais e sombras coerentes. |
| `/macroshot` ou `/macro` | Detalhe de textura ou encaixe quando a referência já for de detalhe. |
| `/texture` | Preservar granulação, rugosidade, relevo, escovado e escala observáveis. |
| `/premium` | Precisão de luz, limpeza e acabamento fotográfico; não substituir materiais. |
| `/heroreveal` | Valorizar a leitura do produto por luz e enquadramento já sustentados pela fonte; sem movimento, nova vista ou monumentalidade. |

`/macroshot`, `/texture`, `/premium` e `/heroreveal` são expansões descritivas para esta skill, compatíveis com as orientações do projeto; não são chamadas executáveis. Não aplicar todos os códigos indiscriminadamente.

Evite hacks de levitação, respingos, vista explodida, raio X, campanha urbana, casa em uso, troca de cor e grande angular. Não aplique uma vista frontal/superior se a foto original não a sustentar. Não inclua áreas para título ou CTA neste ensaio.

## Óptica e composição

Preserve a vista da referência, as proporções e a orientação funcional. Mantenha o produto inteiro com respiro nas vistas completas e o recorte relevante nas fotos de detalhe. O fundo deve ter contraste suficiente para ler bordas sem apagar peças claras ou escuras.

Linguagem de lente normal ou tele curta pode orientar perspectiva natural; macro pode orientar a representação de detalhes. São decisões de direção fotográfica, não medições da câmera original. Não atribua EXIF, distância focal, abertura, distância ou dimensões físicas inferidos da aparência. Não desfoque peças ou inscrições que precisem ser conferidas.

Superfícies planas continuam planas; vidro não vira metal, metal escovado não vira cromado, plástico não vira porcelana. A iluminação deve revelar acabamento sem o substituir. Não eliminar grafismos físicos ao remover distrações do ambiente de captura.

## Prompt reutilizável

```text
/studio /softbox /preserve /nodistortion /photoreal /premium

OBJETO
Produto {SKU}, exclusivamente conforme as referências originais {FONTES}.
Descritivo individual consolidado desta vista: {JSON_DA_FOTO}.
Descritivo global consolidado do SKU (sem redundância): {JSON_GLOBAL}.
Características obrigatórias confirmadas, por peça e instância: {CRITERIOS}.
Invariantes geométricos do global aplicáveis às peças visíveis nesta vista: {INVARIANTES_DO_SKU}.

TRANSFORMAÇÃO
Produzir UMA nova fotografia profissional de estúdio da vista original.
Preservar geometria, montagem, orientação, cor física, texturas e grafismos.

COMPOSIÇÃO
Manter vista e proporções observadas. {VISTA_COMPLETA_OU_DETALHE}.
Não criar partes ocultas nem alterar posição funcional dos comandos.
Dimensões mínimas solicitadas: {LARGURA} por {ALTURA} pixels.

ILUMINAÇÃO
Luz suave de softbox, sombras de contato e reflexos fisicamente plausíveis.
Evidenciar os acabamentos reais sem suavizar ou inventar textura.

FUNDO
Estúdio neutro e limpo, sem pessoas, mãos, objetos adicionados ou ambientação.

RESTRIÇÕES
Manter cada contagem por conjunto em TODAS as instâncias verificáveis.
Preservar inscrições legíveis, símbolos, logotipo e superfície de aplicação.
Não criar slogans, funcionalidades, variantes, acessórios ou medidas.
Não deformar planos, fundir peças ou trocar materiais por conveniência estética.
As limitações das fontes são: {LIMITACOES}.
Arte oficial, quando aplicável: {ARTE_E_RELACAO_COM_A_FOTO}.
Correções da versão anterior: {DEFEITOS_OU_NENHUMA_NA_V00}.
```

Preencha as variáveis com evidência. Quando um campo não se aplicar, declare isso sem criar um atributo. Após refação, reavalie todos os critérios e não apenas os defeitos apontados antes.
