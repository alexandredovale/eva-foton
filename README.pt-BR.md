# EVA Foton: Evidência Algorítmica para Imagens

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25129444.svg)](https://doi.org/10.5281/zenodo.25129444)

**Versão:** 2.0.1. **Licença:** [Apache 2.0](LICENSE). **Ecossistema:** [EVA: Evidence Algorithm](https://github.com/alexandredovale/eva).

EVA Foton é um aplicativo e uma skill white label para extrair, reconciliar e auditar evidências de produtos entre fotografias originais. As fotografias definem o objeto; o gerador cria os pixels em um fluxo de trabalho baseado em evidências. A skill operacional não possui marca, modelo ou categoria fixa. Uma amostra documental autorizada está incluída separadamente; não há credenciais incorporadas.

**Veja o fluxo antes de instalar: fotografias originais, cenários personalizados e uma correção documentada.**

<table>
  <tr><th>Fotografia original</th><th>Cenário 001 / v00</th><th>Cenário 002 / v01</th></tr>
  <tr>
    <td width="25%" align="center"><a href="docs/showcase/case-001/README.pt-BR.md"><img src="docs/showcase/case-001/DEMO_001/original_001.jpeg" alt="Uma das cinco fotografias originais fornecidas" width="180"></a></td>
    <td width="37%" align="center"><a href="docs/showcase/case-001/README.pt-BR.md"><img src="docs/showcase/case-001/DEMO_001/img/run_001/scene_001_v00.jpg" alt="Cenário personalizado selecionado sobre uma base arquitetônica de pedra" width="265"></a></td>
    <td width="38%" align="center"><a href="docs/showcase/case-001/README.pt-BR.md"><img src="docs/showcase/case-001/DEMO_001/img/run_001/scene_002_v01.jpg" alt="Cenário personalizado selecionado sobre um suporte de mesa após corrigir a posição do cabo" width="265"></a></td>
  </tr>
</table>

Cinco originais. Dois cenários selecionados. Três tentativas registradas, incluindo uma versão rejeitada e sua correção. JPEGs de exibição: **6656 × 9984 pixels**. O briefing também solicita restauração cosmética do revestimento desgastado. [Leia o caso completo e examine as evidências](docs/showcase/case-001/README.pt-BR.md), incluindo o resultado rejeitado, todos os prompts e auditorias, os arquivos medidos e as limitações. Este caso isolado não representa uma taxa geral de sucesso.

## Operação standard automática

Acione `$eva-foton` com o diretório do produto ou as fotografias originais. O processamento standard de estúdio é executado automaticamente, sem seleção de modo, configuração JSON, instalador ou chave de API. Seu equivalente explícito é:

```text
$eva-foton studio --res 4K --ratio 3:2
```

Sem `--api`, use o gerador de imagens nativo do ambiente, mesmo quando uma chave de API estiver salva. Para a [integração opcional com a API Gemini](references/gemini-api.md), configure a chave uma vez com `INSTALL.cmd` ou `scripts/install.py` e depois acione:

```text
$eva-foton studio --api --res 4K --ratio 3:2
```

`--api` seleciona e autoriza a API Gemini configurada para aquela solicitação; não são necessárias uma frase adicional de autorização nem a execução manual de comandos. Funciona no standard e em todos os modos Advanced, incluindo as estratégias auto/custom. Os padrões iniciais de entrega são 4K e 3:2; solicitações explícitas e configurações do gerador têm prioridade. A resolução solicitada é verificada nos bytes reais da saída.

## Escolha do modelo de imagens Gemini

`--api` usa **`--nano3`** automaticamente. Escolha `--nano2.1`, outro atalho do catálogo editável ou `--model ID_OFICIAL` quando necessário:

```text
$eva-foton studio --api --nano3 --res 8K --ratio 2:3
$eva-foton studio --api --nano2.1 --res 4K --ratio 2:3
$eva-foton studio --api --model gemini-3-pro-image --res 4K
```

O modelo fica fixo durante o lote. Combinações conhecidas como incompatíveis são recusadas, sem troca de modelo nem redução de resolução. O [catálogo editável e o guia de modelos](references/gemini-model-selection.md) explicam os IDs oficiais, as classes aceitas e como acrescentar modelos futuros compatíveis sem editar Python. As opções de modelo exigem `--api` e funcionam no standard e em todos os modos Advanced.

## Execução Advanced

Uma única skill aceita opções estruturadas, JSON editável, linguagem natural ou uma combinação dessas formas:

```text
$eva-foton advanced studio --res 4K --ratio 1:1 --lighting "Soft directional studio light"
$eva-foton advanced ugc custom --config "request.json" --ratio 9:16
$eva-foton advanced ugc auto --res 4K --ratio 9:16 --cases 3
```

`studio` preserva a apresentação de estúdio. `scene` insere o produto em um ambiente sem pessoas. `ugc` oferece linguagem UGC natural e espontânea, com execução publicitária premium; `lifestyle` mostra uso ou interação humana com produção profissional. Nos modos scene, UGC e Lifestyle, `custom` segue a direção do usuário, enquanto `auto` delega à IA o planejamento criativo do cenário com base nas evidências auditadas do produto. Em seguida, a IA executa os casos solicitados dentro do escopo de geração autorizado. O planejamento automático de cenários não inventa atributos, alegações, capacidades ou depoimentos sobre o produto.

As classes de resolução aceitas são `1K`, `2K`, `4K`, `8K`; as proporções aceitas pelo adaptador são `1:1`, `3:2`, `2:3`, `16:9`, `9:16`. Descrições de cenário não exigem dimensões de entrega. Consulte [HOW_TO_USE.md](HOW_TO_USE.md) para conhecer todas as famílias de comandos, opções, combinações de entrega e regras de conflito aceitas; consulte o [contrato de execução](references/execution-contract.md) para conhecer o esquema normalizado.

## Usuários de diferentes idiomas; inscrições do produto preservadas

A skill compreende solicitações no idioma do usuário e preserva sua redação original. Antes da execução, o agente prepara e revisa uma camada operacional equivalente em inglês. Essa tradução aplica-se às instruções, nunca às inscrições do produto: etiquetas, escalas, logotipos, avisos e outros textos das fontes mantêm o idioma, a grafia, o desenho e o posicionamento originais. Assim, uma solicitação em português ou espanhol pode orientar um prompt operacional em inglês enquanto o texto do produto fotografado permanece exatamente como demonstrado pelas evidências.

## Fluxo de evidências

```text
Original photographs and measured hashes
  -> individual source descriptions
  -> product_truth.json with traceable shared attributes
  -> description_audit.json and descriptions_conform=true
  -> cross-view detail references and a six-block prompt
  -> reserved native generation or explicitly authorized Gemini API call
  -> two-pass visual audit and full-resolution region inspection
  -> incremental manifest selection and REPORT.md
```

Preserve contagens por conjunto e por instância visível, geometria, articulações, materiais, texturas, inscrições, símbolos e grafismos. Um close mais nítido pode definir conteúdo e desenho em uma superfície visível correspondente de uma vista mais ampla. Os papéis das referências e a ordem real dos anexos são explícitos; a vista de destino mantém perspectiva, posicionamento, oclusões e estado dos elementos móveis. Consulte [consistência entre vistas](references/cross-view-consistency.md).

Toda saída exige inspeção visual. A v00 permite até três correções, v01-v03, com histórico completo. Reservas e erros consomem tentativas. JSON válido, uma indicação de alta resolução, hashes correspondentes ou uma prévia convincente não comprovam isoladamente a fidelidade do produto.

## Caso white label documentado

A [demonstração da versão 2.0.1](docs/showcase/case-001/README.pt-BR.md) contém cinco fotografias originais, dois briefings personalizados, três resultados JPEG e uma edição normalizada de todos os artefatos textuais do lote. O manifesto final seleciona `scene_001_v00` e `scene_002_v01`; `scene_002_v00` foi rejeitada pelo posicionamento do cabo. Os hashes e as dimensões dos PNGs nativos foram verificados localmente; os PNGs pesados ficam fora da distribuição. A documentação distingue o modelo do agente informado pelo usuário, o modelo raster registrado, a restauração solicitada, os JPEGs derivados e os julgamentos históricos das auditorias. Os identificadores públicos são neutros, caminhos locais e IDs de sessão foram normalizados, e IDs de operações do provedor foram removidos. As imagens demonstrativas não se tornam evidência padrão de outros produtos.

## Pacote e verificação

- [SKILL.md](SKILL.md): instruções completas da skill e encaminhamento automático para o modo standard.
- [HOW_TO_USE.md](HOW_TO_USE.md): combinações de comandos e referência das opções.
- [Contrato de execução](references/execution-contract.md): Advanced, tradução e planejamento autônomo.
- [JSON de fidelidade](references/fidelity-json.md), [direção de arte](references/art-direction.md), [contrato de saídas](references/output-contract.md) e [auditoria verificável](references/verifiable-audit.md): requisitos de evidência, geração, auditoria e retomada.
- `scripts/request_contract.py`: normalização local de parâmetros; não traduz por IA, não cria cenários nem realiza chamadas de geração.
- `scripts/inspect_files.py`, `scripts/evidence.py`: inventário, integridade e validação de evidências somente para leitura, usando a biblioteca padrão do Python 3.11+.
- `scripts/generate_image.py`, `scripts/configuration.py`, `scripts/install.py`: integração opcional com a API Gemini e configuração pessoal protegida.
- `scripts/audit_regions.py`, `scripts/benchmark.py`: comparação opcional de regiões com Pillow e verificações de sete casos sintéticos. Sem instalação automática de dependências, OCR ou C2PA.
- `examples/`: modelos de solicitações Advanced em inglês. Seus campos criativos nulos são intencionalmente editáveis.
- [Demonstração documentada](docs/showcase/case-001/README.pt-BR.md): JPEGs autorizados de originais/resultados, registros completos normalizados, verificações de arquivos e histórico de correção; documentação, não um lote retomável.

As verificações de regressão dos mantenedores são executadas localmente com diretórios isolados, chamadas simuladas e nenhuma credencial pessoal ou API externa; seu diretório de testes é excluído da versão publicada. O benchmark do comparador sintético disponível ao usuário não mede desempenho em fotografias reais. A referência de avaliação descreve casos com fotos reais, auditorias repetidas sem identificação da condição de geração, cobertura, falsos positivos e negativos e concordância.

O pacote canônico, os contratos públicos, os nomes de arquivos e a documentação operacional estão em inglês; as edições de leitura em português brasileiro [README.pt-BR.md](README.pt-BR.md) e [HOW_TO_USE.pt-BR.md](HOW_TO_USE.pt-BR.md) espelham README e HOW_TO_USE, preservando os comandos executáveis. Os textos literais do produto e as entradas originais do usuário em diferentes idiomas permanecem inalterados como evidência. Esta versão aplica-se somente a novos lotes e não inclui camada de compatibilidade ou migração de formatos anteriores.

## Licença

Distribuído sob a [Apache License 2.0](LICENSE). Copyright (c) 2026 Alexandre do Vale Brostel. Consulte [NOTICE](NOTICE). Os metadados de citação estão em [CITATION.cff](CITATION.cff).
