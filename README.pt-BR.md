# EVA Foton: Evidência Algorítmica para Imagens

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25129443.svg)](https://doi.org/10.5281/zenodo.25129443)

**Versão:** 3.0.1. **Licença:** [Apache 2.0](LICENSE). **Ecossistema:** [EVA: Evidence Algorithm](https://github.com/alexandredovale/eva).

EVA Foton é um aplicativo e uma skill white label para extrair, reconciliar e auditar evidências de produtos entre fotografias originais. As fotografias definem o objeto; o gerador cria os pixels em um fluxo de trabalho baseado em evidências. A skill operacional não possui marca, modelo ou categoria fixa. Uma amostra documental autorizada está incluída separadamente; não há credenciais incorporadas.

**Veja o fluxo antes de instalar: fotografias originais e dois cenários personalizados auditados.**

<table>
  <tr><th>Fotografia original</th><th>Cenário 001 / v00</th><th>Cenário 002 / v00</th></tr>
  <tr>
    <td width="25%" align="center"><a href="docs/showcase/case-001/README.pt-BR.md"><img src="docs/showcase/case-001/DEMO_001/original_001.jpeg" alt="Uma das cinco fotografias originais fornecidas" width="180"></a></td>
    <td width="37%" align="center"><a href="docs/showcase/case-001/README.pt-BR.md"><img src="docs/showcase/case-001/DEMO_001/img/run_002/scene_001_v00.jpg" alt="Cenário personalizado selecionado sobre uma base arquitetônica de pedra" width="265"></a></td>
    <td width="38%" align="center"><a href="docs/showcase/case-001/README.pt-BR.md"><img src="docs/showcase/case-001/DEMO_001/img/run_002/scene_002_v00.jpg" alt="Cenário personalizado selecionado sobre suporte de mesa com cabo saindo da concha do microfone" width="265"></a></td>
  </tr>
</table>

Cinco originais. Dois cenários selecionados na primeira tentativa (`v00`). JPEGs de exibição: **6656 × 9984 pixels**. O briefing também solicita restauração cosmética do revestimento desgastado. [Leia o caso completo e examine as evidências](docs/showcase/case-001/README.pt-BR.md), incluindo todos os prompts, atributos `surface_scoped_mark`, auditorias com recortes a 100%, arquivos medidos e limitações. Este caso isolado não representa uma taxa geral de sucesso.

## Operação standard automática

**Qualidade recomendada:** Para obter a qualidade esperada do EVA Foton, prefira **2K ou maior usando sua chave de API** (`--api` para Gemini ou `--openai` para OpenAI). O padrão permanece em **1K** para geração nativa direta no Antigravity/Codex, quando houver ferramenta de imagem disponível. Exemplo: `$eva-foton studio --api --res 2K --ratio 3:2`. O aviso não ativa chamadas de API nem altera solicitações explícitas automaticamente.

Acione `$eva-foton` com o diretório do produto ou as fotografias originais. O processamento standard de estúdio é executado automaticamente, sem seleção de modo, configuração JSON, instalador ou chave de API. Seu equivalente explícito é:

```text
$eva-foton studio --res 1K --ratio 3:2
```

Sem `--api` ou `--openai`, use o gerador de imagens nativo do ambiente, mesmo quando uma chave de API estiver salva. Para a [integração opcional com a API Gemini](references/gemini-api.md), configure a chave uma vez com `INSTALL.cmd` ou `scripts/install.py` e depois acione:

```text
$eva-foton studio --api --res 4K --ratio 3:2
```

`--api` seleciona e autoriza a API Gemini configurada para aquela solicitação; não são necessárias uma frase adicional de autorização nem a execução manual de comandos. Funciona no standard e em todos os modos Advanced, incluindo as estratégias auto/custom. Os padrões iniciais de entrega são 1K e 3:2; solicitações explícitas de execução têm prioridade. Preferências salvas da API não substituem o padrão nativo. A resolução solicitada é verificada nos bytes reais da saída.

## Escolha do modelo de imagens Gemini

`--api` usa **`--nano3`** automaticamente. Escolha `--nano2.1`, outro atalho do catálogo editável ou `--model ID_OFICIAL` quando necessário:

```text
$eva-foton studio --api --nano3 --res 8K --ratio 2:3
$eva-foton studio --api --nano2.1 --res 4K --ratio 2:3
$eva-foton studio --api --model gemini-3-pro-image --res 4K
```

O modelo fica fixo durante o lote. Combinações conhecidas como incompatíveis são recusadas, sem troca de modelo nem redução de resolução. O [catálogo editável e o guia de modelos](references/gemini-model-selection.md) explicam os IDs oficiais, as classes aceitas e como acrescentar modelos futuros compatíveis sem editar Python. As opções de modelo exigem `--api` e funcionam no standard e em todos os modos Advanced.

## API de imagens da OpenAI

`--openai` seleciona e autoriza a API de imagens da OpenAI configurada, com a sua própria chave da OpenAI, como alternativa separada ao `--api`. Configure a chave uma vez com `python scripts/install.py --configure --provider openai`; ela fica guardada separada da chave do Gemini. O modelo automático é `gpt-image-2.6-sunburst`; `--gpt2.6-flare`, `--gpt2.5-sunburst`, `--gpt2.5-flare` ou `--model ID_OFICIAL` escolhem outro:

```text
$eva-foton studio --openai --res 2K --ratio 3:2
$eva-foton advanced ugc auto --openai --gpt2.6-flare --cases 2 --res 4K --ratio 9:16
```

A OpenAI oferece 1K, 2K e 4K com tamanhos exatos em pixels, sem 8K. As mesmas regras de evidência, reserva, auditoria e v00-v03 valem. Veja [OpenAI API](references/openai-api.md).

## Execução Advanced

Uma única skill aceita opções estruturadas, JSON editável, linguagem natural ou uma combinação dessas formas:

```text
$eva-foton advanced studio --api --res 4K --ratio 1:1 --lighting "Soft directional studio light"
$eva-foton advanced ugc custom --config "request.json" --ratio 9:16
$eva-foton advanced ugc auto --api --res 4K --ratio 9:16 --cases 3
```

`studio` preserva a apresentação de estúdio. `scene` insere o produto em um ambiente sem pessoas. `ugc` oferece linguagem UGC natural e espontânea, com execução publicitária premium; `lifestyle` mostra uso ou interação humana com produção profissional. Nos modos scene, UGC e Lifestyle, `custom` segue a direção do usuário, enquanto `auto` delega à IA o planejamento criativo do cenário com base nas evidências auditadas do produto. Em seguida, a IA executa os casos solicitados dentro do escopo de geração autorizado. O planejamento automático de cenários não inventa atributos, alegações, capacidades ou depoimentos sobre o produto.

As classes de resolução aceitas são `1K`, `2K`, `4K`, `8K`; as proporções aceitas pelo adaptador são `1:1`, `3:2`, `2:3`, `16:9`, `9:16`. Descrições de cenário não exigem dimensões de entrega. Consulte [HOW_TO_USE.md](HOW_TO_USE.md) para conhecer todas as famílias de comandos, opções, combinações de entrega e regras de conflito aceitas; consulte o [contrato de execução](references/execution-contract.md) para conhecer o esquema normalizado.

Arquivos de cena custom são usados diretamente, preservando os bytes, o caminho e as decisões criativas originais sob o congelamento por hash de direção. As diretrizes de materiais, iluminação e câmera atuam dentro do briefing fornecido. Consulte [direção de arquivos de cena custom](references/execution-contract.md#custom-scene-file-direction).

## Usuários de diferentes idiomas; inscrições do produto preservadas

A skill compreende solicitações no idioma do usuário e preserva sua redação original. Antes da execução, o agente prepara e revisa uma camada operacional equivalente em inglês. Essa tradução aplica-se às instruções, nunca às inscrições do produto: etiquetas, escalas, logotipos, avisos e outros textos das fontes mantêm o idioma, a grafia, o desenho gráfico exato e o posicionamento originais inalterados, enquanto logotipos ou marcas reconhecíveis ficam estritamente confinados às suas superfícies físicas de destino para que priors externos pré-treinados de marca ou edição nunca alterem a geometria estrutural fotografada. Assim, uma solicitação em português ou espanhol pode orientar um prompt operacional em inglês enquanto o texto e os emblemas do produto fotografado permanecem exatamente como demonstrado pelas evidências.

## Fluxo de evidências

```text
Original photographs and measured hashes
  -> individual source descriptions (pure topology, no inferred brand/edition class nouns)
  -> product_truth.json with traceable shared attributes and surface_scoped_mark anchors
  -> description_audit.json and descriptions_conform=true
  -> adaptive surface/material analysis and contextual optical/lighting selection
  -> cross-view detail references, six-block prompt, and anti-prior / exact-logo check
  -> reserved native generation, or a visual-first Gemini or OpenAI API call
  -> two-pass visual audit (exact_mark_fidelity + mark_isolated_structure 100% crops)
  -> incremental manifest selection and REPORT.md
```

Preserve contagens por conjunto e por instância visível, geometria, articulações, materiais, texturas, inscrições, símbolos e grafismos. Todo logotipo, emblema e inscrição original permanece 100% inalterado em seu desenho gráfico na superfície física correspondente, ao mesmo tempo em que é estritamente desacoplado de priors pré-treinados de marca ou edições históricas nos demais subconjuntos estruturais do objeto (`prior_variant_drift` bloqueia aprovação). Um close mais nítido pode definir conteúdo e desenho em uma superfície visível correspondente de uma vista mais ampla. Os papéis das referências e a ordem real dos anexos são explícitos; a vista de destino mantém perspectiva, posicionamento, oclusões e estado dos elementos móveis. Consulte [consistência entre vistas](references/cross-view-consistency.md).

Toda saída exige inspeção visual. A v00 permite até três correções, v01-v03, com histórico completo. Reservas e erros consomem tentativas. JSON válido, uma indicação de alta resolução, hashes correspondentes ou uma prévia convincente não comprovam isoladamente a fidelidade do produto.

A direção adaptativa de materiais seleciona diretrizes compatíveis de iluminação e câmera a partir das observações de superfície aprovadas antes da composição do prompt. Distingue materiais confirmados de aparência observada e propriedades desconhecidas, selecionando apenas diretrizes úteis e compatíveis de luz e câmera — inclusive nenhuma quando adequado — sem alterar fundos, cenários ou estilo. Standard e Advanced studio mantêm fundo neutro, sem cenário, adereços ou pessoas. Termos de renderização orientam a aparência; não comprovam a execução de um motor ou simulação. Consulte a [direção de arte](references/art-direction.md#adaptive-material-optical-and-photographic-intelligence).

## Caso white label documentado

A [demonstração Case 001](docs/showcase/case-001/README.pt-BR.md) contém cinco fotografias originais, dois briefings personalizados, dois resultados JPEG `v00` e uma edição normalizada de todos os artefatos textuais do lote `run_002`. Tanto `scene_001_v00` quanto `scene_002_v00` foram aprovadas na primeira tentativa após o Passe 1 de visão geral e o Passe 2 com recortes a 100% (`exact_mark_fidelity` + `mark_isolated_structure`). Os PNGs nativos pesados e os recortes PNG ficam fora da distribuição. Os identificadores públicos são neutros, caminhos locais e IDs de sessão foram normalizados, e IDs de operações do provedor foram removidos. As imagens demonstrativas não se tornam evidência padrão de outros produtos.

## Auditoria de geração e metadados das imagens

Cada geração grava uma auditoria `ITEM_vNN.md` ao lado do PNG em `SKU/img/RUN/`, com nomes dos arquivos gerados, descrição do comando, configuração resolvida completa (incluindo cenas custom), gerador/modelo, horários, dimensões medidas, resolução/proporção solicitadas e SHA-256 final da imagem. Os PNGs incorporam copyright `EVA Foton - Evidence Algorithm` e a mesma configuração em metadados UTF-8 iTXt antes da medição do hash e da auditoria visual; pixels e metadados existentes do provedor são preservados. Os PNGs também levam EXIF e XMP. Como o Windows documenta as propriedades de título, autor e direitos para JPEG e TIFF, mas não para PNG, cada PNG recebe uma cópia `ITEM_vNN.jpg` com título, assunto, marcas, comentários, autores, data, programa e direitos autorais: clique nela com o botão direito e abra **Propriedades > Detalhes**. A cópia precisa do Pillow; sem ele a geração termina normalmente e a auditoria registra o motivo. O PNG continua sendo o original auditado. O agente nativo executa `scripts/generation_artifacts.py` no arquivo entregue pelo gerador, em PNG, JPEG ou WEBP; a API finaliza automaticamente. Esse registro não concede aprovação visual nem inventa DPI ou dados de câmera física. Consulte [artefatos de geração](references/output-contract.md#per-generation-markdown-and-embedded-metadata).

## Pacote e verificação

- [SKILL.md](SKILL.md): instruções completas da skill e encaminhamento automático para o modo standard.
- [HOW_TO_USE.md](HOW_TO_USE.md): combinações de comandos e referência das opções.
- [Contrato de execução](references/execution-contract.md): Advanced, tradução e planejamento autônomo.
- [JSON de fidelidade](references/fidelity-json.md), [direção de arte](references/art-direction.md), [contrato de saídas](references/output-contract.md) e [auditoria verificável](references/verifiable-audit.md): requisitos de evidência, geração, auditoria e retomada.
- `scripts/request_contract.py`: normalização local de parâmetros; não traduz por IA, não cria cenários nem realiza chamadas de geração.
- `scripts/inspect_files.py`, `scripts/evidence.py`: inventário, integridade, validação anti-prior de marcas/prompts e validação de evidências somente para leitura, usando a biblioteca padrão do Python 3.11+.
- `scripts/generate_image.py`, `scripts/configuration.py`, `scripts/install.py`: integração opcional com a API Gemini (ancorando os pixels de referência antes do texto do prompt), integração opcional com a API de imagens da OpenAI e configuração pessoal protegida.
- `scripts/audit_regions.py`, `scripts/benchmark.py`: comparação opcional de regiões com Pillow, extração atômica de recortes comparativos 100% isolados em `sys/RUN/` e verificações de sete casos sintéticos. Sem instalação automática de dependências, OCR ou C2PA.
- `examples/`: modelos de solicitações Advanced em inglês. Seus campos criativos nulos são intencionalmente editáveis.
- [Demonstração documentada](docs/showcase/case-001/README.pt-BR.md): JPEGs autorizados de originais/resultados, registros completos normalizados, verificações de arquivos e histórico de correção; documentação, não um lote retomável.

As verificações de regressão dos mantenedores são executadas localmente com diretórios isolados, chamadas simuladas e nenhuma credencial pessoal ou API externa; seu diretório de testes é excluído da versão publicada. O benchmark do comparador sintético disponível ao usuário não mede desempenho em fotografias reais. A referência de avaliação descreve casos com fotos reais, auditorias repetidas sem identificação da condição de geração, cobertura, falsos positivos e negativos e concordância.

O pacote canônico, os contratos públicos, os nomes de arquivos e a documentação operacional estão em inglês; as edições de leitura em português brasileiro [README.pt-BR.md](README.pt-BR.md) e [HOW_TO_USE.pt-BR.md](HOW_TO_USE.pt-BR.md) espelham README e HOW_TO_USE, preservando os comandos executáveis. Os textos literais do produto e as entradas originais do usuário em diferentes idiomas permanecem inalterados como evidência.

## Custos, resultados e responsabilidade

- **Custos de API:** os custos de uma chave de API do Gemini ou da OpenAI são de responsabilidade do usuário. O Google ou a OpenAI cobram na conta da chave usada; acompanhe os gastos no painel da sua chave de API.
- **Mais de uma imagem por execução:** o EVA Foton pode gerar mais de uma imagem durante a execução. Cada imagem planejada recebe uma primeira versão, `v00`, e pode receber até três correções, de `v01` a `v03`. Cada tentativa é uma geração e pode ser cobrada, inclusive uma tentativa que termina em erro.
- **Possíveis erros:** o EVA Foton é uma inteligência artificial e pode cometer erros. Confira cada imagem gerada na pasta do projeto antes de usá-la.
- **Tamanhos com o gerador nativo:** sem `--api` ou `--openai`, só 1K é garantido. Antes de pedir 2K, 4K ou 8K com o gerador nativo, verifique se o gerador nativo do Antigravity ou do Codex cria esse tamanho no próprio provedor; essa escolha é de responsabilidade do usuário. O tamanho entregue é medido e registrado.
- **Correções no objeto precisam ser explícitas:** a skill segue as fotografias originais. Uma correção no objeto só acontece quando a solicitação pede essa correção antes de o comando ser gerado. Exemplo: se as fotografias originais mostram um fone de ouvido com a almofada rasgada, escreva na direção da cena, ou no texto do pedido em `--config`, que a almofada deve aparecer inteira e corrigida. Sem essa solicitação explícita, o modelo não tem a instrução para entregar essa correção.

## Privacidade e uso de IA

- **Fotos e imagens:** ficam na pasta do seu projeto. A skill não tem cadastro nem coleta dados de uso.
- **Antigravity ou Codex:** o agente que executa a skill lê as fotos da pasta para criar as imagens. O uso desses dados segue as regras de cada um deles.
- **API do Gemini:** com `--api`, as fotos de referência e o pedido também são enviados ao Google. **API da OpenAI:** com `--openai`, eles são enviados à OpenAI. Sem nenhuma das duas opções, os scripts da skill não enviam nada.
- **Chaves de API:** ficam fora da skill, em `~/.config/eva-foton/settings.json` (Gemini) e `~/.config/eva-foton/openai-settings.json` (OpenAI). No Windows, são criptografadas para o seu usuário (DPAPI); em outros sistemas, os arquivos só podem ser lidos pelo dono, mas não são criptografados. Para remover uma chave, apague o arquivo dela. Para cancelá-la também no fornecedor, exclua-a no Google AI Studio ou no painel da API da OpenAI.
- **Metadados:** as imagens criadas levam o comando e as opções usadas, inclusive o texto que você escreveu para a cena. Lembre disso ao compartilhar.

Este software foi desenvolvido com auxílio de inteligência artificial e foi supervisionado pelo autor em todas as camadas. A inteligência artificial pode cometer erros. Acompanhe procedimentos e confira os resultados após cada geração de imagens na pasta de projetos, consumos de tokens e gastos do seu painel de chave API. Resultados com melhor acurácia são encontrados a partir de fontes de imagem com resolução 2K ou superior, com qualidade de definição e menos artefatos de compressão.

## Licença

Distribuído sob a [Apache License 2.0](LICENSE). Copyright (c) 2026 Alexandre do Vale Brostel. Consulte [NOTICE](NOTICE). Os metadados de citação estão em [CITATION.cff](CITATION.cff).
