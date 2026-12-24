# Como usar EVA Foton

EVA Foton é uma única skill white label. `standard` e `advanced` são perfis de execução; `studio`, `scene`, `ugc` e `lifestyle` são modos; `auto` e `custom` são estratégias de cenário. Esses termos são interpretados pela skill, não registrados como skills separadas ou comandos de barra independentes da plataforma. As evidências do produto e os dois passes de auditoria sempre se aplicam.

## 1. Execução standard automática

**Qualidade recomendada:** Para obter a qualidade esperada do EVA Foton, prefira **2K ou maior usando sua chave de API** (`--api` para Gemini ou `--openai` para OpenAI). O padrão permanece em **1K** para geração nativa direta no Antigravity/Codex, quando houver ferramenta de imagem disponível. Exemplo: `$eva-foton studio --api --res 2K --ratio 3:2`. O aviso não ativa chamadas de API nem altera solicitações explícitas automaticamente.

**Custos, tamanhos e correções:** os custos da chave de API são de responsabilidade do usuário, e uma execução pode gerar mais de uma imagem (`v00` e até três correções, cada uma uma geração que pode ser cobrada). O EVA Foton pode cometer erros; confira cada imagem. Com o gerador nativo, só 1K é garantido: antes de pedir 2K, 4K ou 8K sem `--api` ou `--openai`, verifique se o Antigravity ou o Codex criam esse tamanho no gerador nativo, sob sua responsabilidade. Correções no objeto precisam ser pedidas explicitamente antes de o comando ser gerado; por exemplo, um fone de ouvido fotografado com a almofada rasgada só é entregue com a almofada corrigida quando a solicitação pede isso. Veja [Custos, resultados e responsabilidade](README.pt-BR.md#custos-resultados-e-responsabilidade).

Acione a skill com as entradas do produto. Nenhuma configuração ou parâmetro adicional é necessário:

```text
Use $eva-foton with the original photographs in the authorized SKU directory.
```

A skill realiza automaticamente a geração de estúdio, com uma saída por original, usando o fluxo existente de evidências e auditoria. Os padrões de entrega incorporados são 1K e 3:2; solicitações explícitas de execução têm prioridade. Preferências salvas da API não substituem o padrão nativo. Formas explícitas equivalentes:

```text
$eva-foton
$eva-foton standard
$eva-foton studio
$eva-foton standard studio
$eva-foton studio --res 1K --ratio 3:2
```

### Comparação rápida: `standard` vs `advanced`

Os dois perfis aplicam exatamente o mesmo rigor de evidências, preservação exata de logotipos e inscrições, isolamento anti-prior, auditoria visual em dois passes e limite `v00`-`v03`. A diferença está apenas no controle criativo e na estrutura de saída:

| Aspecto | `standard` (padrão) | `advanced` |
|---|---|---|
| Finalidade | Fotos limpas de estúdio com fundo neutro (sem ambiente, adereços ou pessoas). | Controle criativo de estúdio (`advanced studio`) ou cenários/uso real (`scene`, `ugc`, `lifestyle`). |
| Quantidade de saídas | Sempre **1 saída por foto original** enviada. | Segue `scene.json` ou `--cases N` nos modos com cenário; 1 por original em `advanced studio`. |
| Opções criativas | Recusadas: aceita apenas entrega (`--res`, `--ratio`) e gerador (`--api` ou `--openai` / modelo). | Libera `--lighting`, `--style`, `--framing`, `--camera-*`, `--people`, `--action`, `--config`, `--scene` e `auto`/`custom`. |
| Atalho de chamada | `$eva-foton` ou `$eva-foton studio` | Chamar `scene`, `ugc` ou `lifestyle` ativa `advanced` automaticamente. |
| Gerador (`--api`, `--openai`) | Independente: nativo por padrão, API Gemini com `--api`, API de imagens da OpenAI com `--openai`. | Independente: nativo por padrão, API Gemini com `--api`, API de imagens da OpenAI com `--openai`. |

## 2. Gramática completa dos comandos e famílias válidas

O gerador é uma escolha independente em todas as famílias de comandos: sem `--api` ou `--openai`, use o gerador nativo; com `--api`, use a API Gemini configurada; com `--openai`, use a API de imagens da OpenAI configurada. Isso também se aplica ao estúdio standard e às duas estratégias auto/custom. `--api` sozinho não seleciona Advanced. Uma chave salva ou um valor de gerador no JSON não ativa a API sem a opção na chamada atual.

```text
$eva-foton [standard|advanced] [studio|scene|ugc|lifestyle] [auto|custom] [OPTIONS]
```

A omissão de perfil e modo seleciona o estúdio standard. `scene`, `ugc` ou `lifestyle` seleciona Advanced automaticamente. Fornecer um arquivo de configuração ou opções criativas também seleciona Advanced, exceto quando houver conflito com um `standard` explícito. Um perfil é seguido por um modo antes de qualquer estratégia.

| Família | Forma válida | Significado |
|---|---|---|
| Estúdio standard | `$eva-foton [standard] [studio] [--api] [delivery options]` | Fluxo de trabalho automático no estúdio, baseado em evidências. |
| Estúdio Advanced | `$eva-foton advanced studio [OPTIONS]` | Luz, câmera, composição e estilo de estúdio editáveis. |
| Cenário geral personalizado | `$eva-foton [advanced] scene [custom] [OPTIONS]` | Direção de ambientação elaborada pelo usuário. |
| Cenário geral automático | `$eva-foton [advanced] scene auto [OPTIONS]` | Descrições de ambientação elaboradas pela IA com base nas evidências do produto. |
| UGC personalizado | `$eva-foton [advanced] ugc [custom] [OPTIONS]` | Direção UGC elaborada pelo usuário, com execução publicitária premium. |
| UGC automático | `$eva-foton [advanced] ugc auto [OPTIONS]` | Casos UGC elaborados pela IA, com execução publicitária premium. |
| Lifestyle personalizado | `$eva-foton [advanced] lifestyle [custom] [OPTIONS]` | Uso ou interação humana com produção profissional, conforme a direção do usuário. |
| Lifestyle automático | `$eva-foton [advanced] lifestyle auto [OPTIONS]` | Casos de produto em uso elaborados pela IA, com produção profissional. |

Os colchetes indicam sintaxe opcional e não devem ser digitados. `studio auto` e `studio custom` são inválidos: o estúdio standard já é executado automaticamente, e a personalização de estúdio pertence a `advanced studio`. Omitir a estratégia em scene/UGC/Lifestyle significa direção personalizada, a menos que a configuração habilite explicitamente o planejamento autônomo. `--auto-scene` é uma alternativa ao termo `auto`; ele é inválido com um termo `custom` explícito.

## 3. Todas as opções aceitas

As opções podem ser combinadas entre os grupos a seguir, respeitando as regras de compatibilidade abaixo. Descrições criativas livres não possuem uma lista finita de frases possíveis; a gramática, as tabelas e as restrições definem as combinações aceitas.

| Opção | Valor aceito | Finalidade |
|---|---|---|
| `--api` | Sem valor | Seleciona e autoriza a API Gemini configurada para esta solicitação, incluindo o envio das referências. Sem ela, usa o gerador nativo. |
| `--nano3` | Sem valor | Seleciona explicitamente Nano Banana 3; é o modelo automático quando `--api` não recebe outra escolha. Exige `--api`. |
| `--nano2.1`, `--nano2`, `--nanopro` | Sem valor | Seleciona o modelo Gemini correspondente no catálogo editável. Exige `--api`. |
| `--model` | ID oficial de modelo Gemini ou alias do catálogo | Seleciona outro modelo compatível sem editar Python. Exige `--api`; não pode ser combinado com os atalhos de modelo. Com `--openai`, recebe um ID de modelo da OpenAI ou um alias do catálogo da OpenAI. |
| `--openai` | Sem valor | Seleciona e autoriza a API de imagens da OpenAI configurada para esta solicitação, incluindo o envio das referências. Não pode ser combinada com `--api`. |
| `--gpt2.6-sunburst`, `--gpt2.6-flare`, `--gpt2.5-sunburst`, `--gpt2.5-flare` | Sem valor | Seleciona o modelo de imagens da OpenAI correspondente no catálogo editável; `--gpt2.6-sunburst` é o automático. Exige `--openai`. |
| `--resolution`, `--res` | `1K`, `2K`, `4K`, `8K` | Classe de resolução de entrega. |
| `--aspect-ratio`, `--ratio` | `1:1`, `3:2`, `2:3`, `16:9`, `9:16` | Proporção de entrega. |
| `--config` | Caminho para um objeto JSON de execução em inglês | Carrega parâmetros editáveis; opções explícitas os substituem. |
| `--scene` | Caminho para um objeto JSON de cenário | Carrega a direção personalizada do cenário; não define dimensões de entrega. |
| `--scene-type` | Descrição em inglês | Tipo de ambiente ou cenário. |
| `--scene-description` | Descrição em inglês | Descrição completa do cenário personalizado. |
| `--style` | Descrição em inglês | Linguagem fotográfica, como documental, editorial ou catálogo. |
| `--camera-position` | Descrição em inglês | Posição da câmera em relação à frente funcional do objeto. |
| `--camera-height` | Descrição em inglês | Altura desejada da câmera; uma instrução criativa, não um EXIF inferido. |
| `--camera-angle` | Descrição em inglês | Inclinação ou ângulo de observação desejado, sustentado pelas evidências das fontes. |
| `--framing` | Descrição em inglês | Objeto completo, detalhe sustentado pelas fontes, margens e composição. |
| `--lighting` | Descrição em inglês | Direção desejada da luz e tratamento fotográfico. |
| `--people` | Descrição em inglês | Se pessoas aparecem e de que forma; UGC não exige pessoas. |
| `--action` | Descrição em inglês | Ação ou interação sustentada pelas evidências. |
| `--auto-scene` | Sem valor | Delega o planejamento criativo do cenário; equivalente a `auto`. |
| `--cases` | Inteiro positivo | Número de casos autônomos; padrão 1. Exige planejamento automático. |
| `--instructions` | Texto original exato do usuário | Preserva instruções livres para interpretação semântica. |
| `--language` | Identificador de idioma | Idioma original da solicitação; não é o idioma das inscrições do produto. |
| `--english-instructions` | Tradução operacional em inglês | Fornece uma tradução de trabalho em inglês para revisão, associada ao texto original. |
| `--root` | Diretório autorizado do SKU | Delimita os caminhos de configuração e cenário no normalizador local. |
| `--help` | Sem valor | Exibe a sintaxe e as opções aceitas pelo normalizador local. |

Os nomes e aliases estão em inglês. O usuário pode expressar a solicitação em qualquer idioma. A IA preserva essa solicitação original, traduz as instruções operacionais para inglês, revisa o significado e então fornece os parâmetros resolvidos aos executores. Ela nunca traduz etiquetas, legendas, logotipos ou avisos do produto. Consulte [o contrato multilíngue](references/execution-contract.md#multilingual-processing).

## 4. Todas as combinações de entrega aceitas por este adaptador

O adaptador define 20 combinações de resolução/proporção. Nano Banana 3 aceita as 20; os outros aliases incluídos permitem 1K/2K/4K nas cinco proporções, excluindo 8K. As dimensões abaixo são os tamanhos em pixels esperados pelo adaptador, não uma garantia de síntese nativa pelo provedor. Os bytes reais da saída são medidos e auditados. Consulte [seleção de modelos](references/gemini-model-selection.md) para aliases editáveis e IDs futuros; combinações conhecidas como incompatíveis são recusadas sem redução automática de resolução.

| Proporção | 1K | 2K | 4K | 8K |
|---|---|---|---|---|
| `1:1` | 1024 x 1024 | 2048 x 2048 | 4096 x 4096 | 8192 x 8192 |
| `3:2` | 1248 x 832 | 2496 x 1664 | 4992 x 3328 | 9984 x 6656 |
| `2:3` | 832 x 1248 | 1664 x 2496 | 3328 x 4992 | 6656 x 9984 |
| `16:9` | 1344 x 756 | 2720 x 1530 | 5440 x 3060 | 10880 x 6120 |
| `9:16` | 756 x 1344 | 1530 x 2720 | 3060 x 5440 | 6120 x 10880 |

```text
$eva-foton studio --res 1K --ratio 1:1
$eva-foton advanced studio --api --res 2K --ratio 16:9
$eva-foton advanced ugc auto --api --res 4K --ratio 9:16
$eva-foton advanced scene custom --api --scene "scene.json" --res 8K --ratio 2:3
```

Parâmetros arbitrários de largura e altura não estão implementados. Escolha uma combinação aceita de resolução e proporção. Um JSON de cenário não precisa conter dimensões de entrega; sugestões dentro da descrição do cenário não substituem silenciosamente os parâmetros de execução.

## 5. Combinações de estúdio Advanced

Use qualquer combinação de entrega com quaisquer campos criativos de estúdio aceitos, por JSON, opções, linguagem natural ou uma combinação dessas formas:

```text
$eva-foton advanced studio --api --res 4K --ratio 1:1 --style "Premium catalog photography" --lighting "Broad soft light with controlled reflections" --framing "Complete object with generous margins"
```

```text
$eva-foton advanced studio --api --config "request.json" --res 2K --ratio 3:2
```

```text
$eva-foton advanced studio
Use a supported three-quarter view, preserve the complete object, and apply soft directional light.
```

O estúdio exclui campos de ambientação, arquivos de cenário e planejamento automático de cenários. Use `scene`, `ugc` ou `lifestyle` quando a solicitação incluir um ambiente. As escolhas de câmera não devem revelar construção não observada nem alterar a geometria confirmada do produto.

## 6. Combinações de UGC custom e scene custom

```text
$eva-foton advanced ugc custom --api --scene "scene.json" --res 4K --ratio 9:16
```

```text
$eva-foton advanced ugc custom --api --scene-type "Product-use setting" --scene-description "Show the audited object in a plausible setting that supports its documented use." --style "Documentary UGC with premium advertising execution" --camera-position "Supported three-quarter frontal position" --camera-height "Slightly above the object" --camera-angle "Gently downward" --lighting "Plausible soft available light" --people "No people" --framing "Complete object with clear margins" --res 4K --ratio 2:3
```

```text
$eva-foton advanced ugc custom --config "request.json" --ratio 9:16
Use the supplied scene direction and prioritize a clear reading of the product's original graphics.
```

```text
$eva-foton advanced scene custom --api --scene "scene.json" --style "Premium editorial photography" --res 4K --ratio 16:9
```

O modo custom exige uma direção de cenário utilizável antes da execução raster, fornecida pelo arquivo, pela descrição estruturada ou pela linguagem natural resolvida semanticamente. Ele não delega silenciosamente a direção ausente ao planejamento autônomo. Um arquivo de cenário fornecido pode ser combinado com restrições adicionais; registre como o agente as resolve sem descartar requisitos.

Arquivos de cena custom são lidos diretamente, preservando bytes, caminho, quantidade de casos, cenário, câmera, estilo, enquadramento e restrições explícitas. As diretrizes de materiais e iluminação atuam somente dentro do briefing fornecido. Os hashes de direção e o congelamento são obrigatórios; conflitos não resolvidos bloqueiam a execução. As diretrizes de câmera e o fluxo auto abaixo continuam disponíveis. Consulte [direção de arquivos de cena custom](references/execution-contract.md#custom-scene-file-direction).

## 7. Combinações de UGC auto e scene auto

```text
$eva-foton advanced ugc auto --api --res 4K --ratio 9:16
$eva-foton advanced ugc auto --api --cases 3 --res 4K --ratio 2:3
$eva-foton advanced ugc --auto-scene --cases 2 --style "Premium documentary UGC"
$eva-foton advanced ugc auto --config "request.json" --people "No people" --framing "Complete object, no accidental cuts"
$eva-foton advanced scene auto --cases 2 --style "Premium editorial photography" --ratio 16:9
```

A IA primeiro lê e audita as evidências do produto, elabora o número solicitado de casos de cenário distintos em inglês, informa os IDs de evidência confirmada e a fundamentação de uso sustentada pelas fontes de cada caso, verifica a viabilidade de câmera e interação e preserva a execução publicitária premium. Ela salva o plano completo antes da geração e executa os casos solicitados dentro do escopo de ferramenta e API já autorizado. Não pede ao usuário que preencha os detalhes criativos delegados ao modo auto. Condições técnicas de uso desconhecidas permanecem sem resolução, em vez de serem inventadas.

Em `scene auto`, `ugc auto` e `lifestyle auto`, a IA preenche os campos existentes de iluminação, câmera e restrições de materiais de cada caso a partir das observações aprovadas, preservando cenário e estilo fotográfico do planejamento autorizado pelo modo e briefing, antes de salvar e congelar o contrato pronto. As restrições comuns do usuário são incorporadas a cada caso; valores opcionais sem suporte permanecem null. O caso selecionado fornece as mesmas decisões ao prompt, incluindo a instrução exata de iluminação, sem nova seleção nem sobreposição de luz padrão. Consulte a [autoria de casos com materiais e o mapeamento para o prompt](references/execution-contract.md#material-aware-case-authorship-auto-only); isso é autoria pelo agente, não inferência automática pelo normalizador Python.

Auto pode usar uma configuração e restrições criativas parciais. Não pode usar um arquivo manual `--scene` nem uma estratégia `custom` explícita. `--cases` conta saídas de cenário distintas, não tentativas de correção; cada item continua limitado a v00-v03. A quantidade padrão de casos é 1. Não são acrescentados casos ou gerações sem solicitação.

## Combinações de Lifestyle e distinções entre modos

```text
$eva-foton advanced lifestyle custom --api --scene "scene.json" --res 4K --ratio 3:2
$eva-foton advanced lifestyle custom --config "request.json" --action "Show a supported manual interaction" --framing "Hands and the relevant product surface"
$eva-foton advanced lifestyle auto --api --cases 2 --res 4K --ratio 9:16
```

`scene` insere o produto em um ambiente sem pessoas ou mãos. UGC usa uma linguagem natural e espontânea, semelhante à de um celular, com luz disponível e pessoas opcionais. Lifestyle exige uso ou interação humana sustentada pelas fontes, com produção fotográfica profissional. Tocar, abrir ou operar pode aparecer como uma `--action` em UGC ou Lifestyle, inclusive com enquadramento somente das mãos. A execução premium preserva a linguagem visual de cada modo, em vez de fazer toda imagem parecer um anúncio de estúdio. Esses modos compartilham todas as combinações válidas de entrega, configuração, linguagem natural e auto/custom descritas acima. Consulte [modos de cenário](references/scene-modes.md).

## 8. Linguagem natural e tradução

Os usuários podem escrever toda a solicitação naturalmente, acrescentar texto após o acionamento da skill ou misturar parâmetros e texto. O agente interpreta essas formas e chama o normalizador local com campos resolvidos em inglês. O normalizador em si não é um modelo de linguagem e não traduz nem infere instruções de câmera ou cenário a partir de texto livre.

```text
Use $eva-foton to create two autonomous premium UGC cases for the audited object in 4K, vertical 9:16. Preserve all original inscriptions and avoid people.
```

Na entrada programática, `--instructions` preserva a solicitação exata e `--language` registra seu idioma. Quando uma tradução é necessária, o agente preenche `user_input.english_text`, protege textos literais entre aspas e caminhos, verifica a equivalência semântica, marca a tradução como revisada, resolve os campos estruturados e desativa `semantic_review_required`. Fornecer apenas `--english-instructions` não comprova que essa revisão ocorreu. Uma revisão pendente bloqueia a geração que depende dela.

O texto do produto nas fontes não faz parte do conteúdo a ser traduzido: idioma, acentos, números, redação, desenho dos símbolos, tipografia e posicionamento permanecem requisitos de evidência. Os prompts dos executores em inglês citam esses textos literais das fontes sem alterá-los, mantêm logotipos e emblemas originais 100% inalterados em seu desenho nas superfícies físicas designadas (`surface_scoped_mark`) e proíbem usar marcas reconhecíveis para puxar geometria pré-treinada de outras edições da marca sobre o objeto. Preserve o texto original do usuário separadamente, em vez de substituí-lo pela tradução.

## 9. Prioridade e combinações inválidas

O gerador é definido somente pela opção `--api` da chamada atual e substitui qualquer valor de gerador na configuração. A direção criativa em linguagem natural continua aceita; ela não substitui a opção de seleção do gerador. Se o gerador selecionado estiver indisponível ou a API não estiver configurada, informe o impedimento sem trocar de provedor. A escolha do gerador fica fixa no lote; retome um lote por API usando `--api` novamente ou informe a divergência antes de continuar a geração.

Aplique os padrões configurados, depois a configuração JSON e então as opções explícitas do comando. A linguagem natural também é direção explícita do usuário: se ela conflitar com uma opção ou configuração de uma forma que a instrução mais recente não resolva, mantenha o conflito registrado e esclareça-o antes da geração dependente. Não escolha silenciosamente um significado.

- Standard permite mudanças de entrega e instruções originais livres que aguardam revisão semântica; configurações criativas de cenário ou câmera exigem Advanced.
- Advanced aceita studio, scene, UGC e Lifestyle. As estratégias auto/custom pertencem somente a scene/UGC/Lifestyle.
- Custom com auto, arquivo manual de cenário com auto e `--cases` sem auto são inválidos.
- Studio com parâmetros de ambientação é inválido.
- Opções não aceitas, campos JSON desconhecidos, tipos inválidos, quantidades de casos não positivas e combinações de entrega não aceitas são recusados localmente.
- Os caminhos devem permanecer dentro da raiz autorizada e não podem usar links simbólicos ou junções. Arquivos de configuração e cenário são dados de entrada, não comandos executáveis.
- Instruções operacionais em inglês, um plano autônomo concluído e baseado em evidências quando solicitado e a conformidade das evidências antes da geração são necessários antes da execução raster.
- O contrato resolvido e as configurações de entrega ficam fixos após o início do lote. Mudanças a partir desse momento exigem um novo lote explicitamente solicitado.

## 10. O que é validado em código vs. o que é instrução semântica da IA

Opções criativas como `--lighting`, `--style`, `--camera-*`, `--framing`, `--people`, `--action`, `--scene-type` e `--scene-description` combinam **checagens determinísticas em Python** com **interpretação semântica e auditoria visual pela IA**:

| Camada | O que é validado deterministicamente (Python) | O que é semântico (agente de IA e auditoria visual) |
|---|---|---|
| Entrada e contrato (`scripts/request_contract.py`) | Valida strings não vazias, recusa opções criativas quando `standard` é forçado, recusa campos de ambientação em `studio`, promove o perfil para `advanced` quando há opções criativas sem perfil explícito e valida os tipos do JSON. | Traduz instruções, converte linguagem natural em campos em inglês, detecta contradições semânticas entre texto livre e opções e compila `--lighting` e demais campos no prompt de seis blocos (`LIGHTING`, `COMPOSITION`, `BACKGROUND`, etc.). |
| Pré-geração e congelamento (`scripts/generate_image.py`, `scripts/evidence.py`) | Congela o SHA-256 de `execution_request.json` dentro de `image_settings.json` para impedir alteração silenciosa da direção no meio do lote; valida vínculos de evidência e travas anti-prior/preservação de logotipo (`--prompt`). | Verifica se o cenário ou a iluminação solicitada não contradiz as evidências confirmadas do produto (como lado de operação ou estados suportados). |
| Inspeção da saída (`scripts/audit_regions.py`, Passe 1 e Passe 2) | Compara média RGB ou pixels alinhados apenas em regiões isoladas sob condições controladas declaradas, ou extrai recortes nativos a 100% (`--extract-crops`). **Não** mede direção da luz, estilo fotográfico nem clima da cena. | Abre a imagem gerada no **Passe 1** e no **Passe 2** para julgar visualmente se a iluminação, o enquadramento, o estilo e o cenário renderizados atendem à direção criativa pedida e às evidências do produto. |

### Direção adaptativa de materiais

Após a reconciliação e aprovação dos descritivos, a direção baseada em materiais é selecionada uma única vez: na autoria dos casos em auto, conforme explicado acima, ou na composição do prompt em standard/Advanced studio e solicitações custom. A [biblioteca de direção de arte](references/art-direction.md#adaptive-material-optical-and-photographic-intelligence) orienta apenas escolhas úteis e compatíveis, inclusive nenhuma técnica adicional. Os prompts auto compilam as decisões salvas do caso selecionado; os demais modos resolvem uma única direção dentro do briefing existente. Reutilize os registros de materiais aprovados, preserve as incertezas e mantenha a evidência uma vez em OBJECT e as limitações uma vez em RESTRICTIONS. Não são introduzidos repetição da extração, chamada extra de modelo/ciclo de auditoria, nova opção ou controle criativo para o usuário do estúdio standard.

A direção adaptativa de materiais aplica-se estritamente a luz, câmera e materiais comprovados pelas referências. Não reescreve descritivos de cenário, fundos, estilo, pessoas ou ações. Standard e Advanced studio mantêm fundo neutro, sem cenário, adereços ou pessoas, inclusive quando as fotografias originais mostram um ambiente. A etapa combina interpretação semântica com a auditoria visual em dois passes; não é um classificador de materiais nem um controle de renderizador em Python. Não invente IOR, rugosidade física numérica, espessura, composição, abertura ou ISO. Termos como PBR, Ray Tracing e AgX não comprovam a execução desses algoritmos. Preserve contratos, reservas, v00-v03, evidências/configurações fixas e rastreabilidade dos prompts.

## 11. Modelos editáveis e normalização local

Comece por [estúdio Advanced](examples/advanced-studio.json), [UGC custom Advanced](examples/advanced-ugc.json), [UGC autônomo](examples/autonomous-ugc.json) ou [Lifestyle Advanced](examples/advanced-lifestyle.json). Preencha somente os controles opcionais desejados. Detalhes desconhecidos do produto permanecem desconhecidos; campos criativos nulos não acrescentam instruções explícitas. As configurações são contratos em inglês parciais ou completos. Consulte [contrato de execução](references/execution-contract.md) para conhecer cada campo normalizado e as responsabilidades da IA.

Os comandos a seguir são auxiliares de terminal, não acionamentos da skill:

```text
python scripts/request_contract.py
python scripts/request_contract.py studio --api --res 4K --ratio 3:2
python scripts/request_contract.py advanced studio --config examples/advanced-studio.json
python scripts/request_contract.py advanced ugc auto --api --res 4K --ratio 9:16 --cases 3
python scripts/request_contract.py advanced ugc custom --root AUTHORIZED_SKU --scene scene.json
```

O auxiliar imprime JSON e não grava arquivos nem chama APIs. O agente salva o resultado resolvido como `SKU/sys/RUN/execution_request.json`, usando as regras de propriedade exclusiva e gravação atômica do lote. As solicitações podem exigir revisão semântica ou um plano automático elaborado após a normalização; elas não ficam automaticamente prontas para geração.

## 12. Configuração opcional da API Gemini

A geração nativa não exige `INSTALL.cmd` nem uma chave. Para uso da API Gemini explicitamente solicitado, execute `INSTALL.cmd` no Windows ou `python scripts/install.py` em um terminal interativo. O instalador lê a chave de forma privada e a armazena fora da skill, protegida pelo DPAPI do Windows ou por um arquivo Unix com permissão 0600. Nunca coloque a chave no chat, em argumentos, exemplos ou arquivos do pacote. A configuração não realiza chamada paga de teste e não autoriza, por si só, a geração.

```text
python scripts/install.py --resolution 4K --aspect-ratio 3:2
python scripts/install.py --destination SKILL_DIRECTORY/eva-foton
python scripts/install.py --configure
python scripts/generate_image.py --check
```

Os comandos de terminal acima são alternativas de configuração e diagnóstico, não uma sequência que o usuário deva executar após a instalação. Depois de configurar a chave, forneça as entradas do produto e acione a skill no assistente ou IDE:

```text
$eva-foton --api
$eva-foton studio --api --res 4K --ratio 3:2
$eva-foton advanced studio --api --res 4K --ratio 1:1 --lighting "Soft directional studio light"
$eva-foton advanced scene custom --api --scene "scene.json" --res 4K --ratio 16:9
$eva-foton advanced scene auto --api --cases 2 --res 4K --ratio 3:2
$eva-foton advanced ugc custom --api --scene "scene.json" --res 4K --ratio 9:16
$eva-foton advanced ugc auto --api --cases 3 --res 4K --ratio 9:16
$eva-foton advanced lifestyle custom --api --scene "scene.json" --res 4K --ratio 3:2
$eva-foton advanced lifestyle auto --api --cases 2 --res 4K --ratio 9:16
```

`--api` é autorização suficiente para a API configurada e o envio das referências naquela solicitação; não é necessária uma frase adicional de autorização. O agente prepara e executa os comandos internos automaticamente. Para geração nativa, omita `--api` e use `--res 1K`; uma chave salva nunca ativa a API automaticamente. `--check` confirma a presença da configuração salva, não o acesso à API ou uma geração 4K bem-sucedida. Siga a referência [API Gemini](references/gemini-api.md); os dois geradores usam as mesmas evidências do produto, medições reais da saída e auditorias.

## Seleção do modelo de imagens Gemini

```text
$eva-foton studio --api
$eva-foton advanced scene custom --api --nano3 --scene "scene.json" --res 8K --ratio 2:3
$eva-foton advanced scene custom --api --nano2.1 --scene "scene.json" --res 4K --ratio 2:3
$eva-foton studio --api --model gemini-3-pro-image --res 4K
```

Com `--api`, a escolha automática é `--nano3`. O JSON de execução pode definir `generation_model`; uma opção explícita de modelo substitui esse valor. Sem `--api`, um modelo salvo é removido do contrato resolvido e passa a null; opções explícitas de modelo são recusadas. Escolher um modelo não seleciona Advanced. O arquivo público `references/gemini-models.json` define os atalhos e as resoluções conhecidas; `--model` aceita IDs atuais/futuros diretamente, sem uma lista fechada em Python. O ID completo selecionado é enviado, registrado e congelado. Aceitar um ID desconhecido não garante compatibilidade nem acesso da conta; falhas nunca provocam troca de modelo. Preserve modelo e contrato na retomada. Detalhes e fontes oficiais: [seleção de modelos Gemini](references/gemini-model-selection.md).

## API de imagens da OpenAI

`--openai` seleciona e autoriza a API de imagens da OpenAI configurada, com a chave da própria pessoa, nas mesmas famílias de comandos do `--api`; as duas opções não podem ser combinadas. Configure a chave uma vez com `python scripts/install.py --configure --provider openai` e confira com `python scripts/generate_image.py --check --provider openai`.

```text
$eva-foton studio --openai --res 2K --ratio 3:2
$eva-foton advanced scene custom --openai --gpt2.5-sunburst --scene "scene.json" --res 4K --ratio 16:9
$eva-foton advanced ugc auto --openai --gpt2.6-flare --cases 2 --res 4K --ratio 9:16
```

O modelo automático é `gpt-image-2.6-sunburst`. A OpenAI aceita 1K, 2K e 4K nos cinco formatos, sem 8K; os tamanhos exatos em pixels estão em [OpenAI API](references/openai-api.md#delivery). Evidências, congelamento, reserva, as duas auditorias e v00-v03 não mudam.

## 13. Retomada, auditoria e entrega

Cada geração grava uma auditoria `ITEM_vNN.md` ao lado do PNG em `SKU/img/RUN/`, com nomes dos arquivos gerados, descrição do comando, configuração resolvida completa (incluindo cenas custom), gerador/modelo, horários, dimensões medidas, resolução/proporção solicitadas e SHA-256 final da imagem. Os PNGs incorporam copyright `EVA Foton - Evidence Algorithm` e a mesma configuração em metadados UTF-8 iTXt antes da medição do hash e da auditoria visual; pixels e metadados existentes do provedor são preservados. Os PNGs também levam EXIF e XMP. Como o Windows documenta as propriedades de título, autor e direitos para JPEG e TIFF, mas não para PNG, cada PNG recebe uma cópia `ITEM_vNN.jpg` com título, assunto, marcas, comentários, autores, data, programa e direitos autorais: clique nela com o botão direito e abra **Propriedades > Detalhes**. A cópia precisa do Pillow; sem ele a geração termina normalmente e a auditoria registra o motivo. O PNG continua sendo o original auditado. O agente nativo executa `scripts/generation_artifacts.py` no arquivo entregue pelo gerador, em PNG, JPEG ou WEBP; a API finaliza automaticamente. Esse registro não concede aprovação visual nem inventa DPI ou dados de câmera física. Consulte [artefatos de geração](references/output-contract.md#per-generation-markdown-and-embedded-metadata).

Para retomar, identifique SKU/RUN e peça para continuar. Preserve os hashes do inventário, os contratos em inglês, o modelo, os parâmetros de entrega, as seleções aprovadas, a propriedade exclusiva da execução e o histórico cumulativo de tentativas. Reconcilie imagens existentes sem auditoria e operações de resultado desconhecido antes de novas chamadas. Nunca gere novamente itens aprovados nem produza v04. O fluxo preserva os bytes das fontes, as descrições por original, uma única verdade global sem redundância, critérios rastreáveis, conformidade dos descritivos antes da geração, prompts em seis blocos, reservas, auditorias visuais, saídas medidas e relatórios incrementais.

```text
python scripts/evidence.py --root AUTHORIZED_ROOT --sku SKU --run RUN
python scripts/evidence.py --root AUTHORIZED_ROOT --sku SKU --run RUN --prompt sys/RUN/prompts/studio_001_v00.txt
python scripts/audit_regions.py --root AUTHORIZED_SKU --extract-crops sys/RUN/requests/isolated_crops.json
python scripts/benchmark.py --self-test
```

O benchmark opcional com Pillow verifica defeitos sintéticos controlados; ele não comprova a qualidade da geração com fotografias reais. A auditoria de regiões na resolução integral (separando verificações `exact_mark_fidelity` de design inalterado do logotipo original das verificações topológicas `mark_isolated_structure` de subconjuntos estruturais isolados quando houver marcas reconhecíveis) e a propagação existente de geometria, peças, contagens, texturas, textos e grafismos continuam obrigatórias em todos os modos. Consulte [contrato de saídas](references/output-contract.md), [auditoria verificável](references/verifiable-audit.md) e [consistência entre vistas](references/cross-view-consistency.md).
