# EVA Foton: Evidência Algorítmica para Imagens

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25129444.svg)](https://doi.org/10.5281/zenodo.25129444)

**Versão:** 2.0.0. **Licença:** [Apache 2.0](LICENSE). **Ecossistema:** [EVA: Evidence Algorithm](https://github.com/alexandredovale/eva).

EVA Foton é um aplicativo e uma skill white label para extrair, reconciliar e auditar evidências de produtos entre fotografias originais. As fotografias definem o objeto; o gerador cria os pixels em um fluxo de trabalho baseado em evidências. O pacote não contém marca ou modelo fixo de produto, fotografias de clientes ou credenciais incorporadas.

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

## Observação de cenário white label

Um objeto auditado foi inserido em um cenário orientado por JSON, com interação humana e linguagem fotográfica UGC. Seu relatório de execução registra uma saída aprovada em v00, na classe 4K e proporção 2:3; as dimensões do PNG foram verificadas de forma independente como 3328 x 4992 pixels. Esse é um resultado observado naquele caso, não uma taxa geral de sucesso. A comparação com as fontes não foi repetida durante a revisão da documentação. Consulte [cenários e UGC](references/scene-modes.md). O registro público não inclui categoria, marca, modelo, caminho identificável ou data de execução do produto.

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

As verificações de regressão dos mantenedores são executadas localmente com diretórios isolados, chamadas simuladas e nenhuma credencial pessoal ou API externa; seu diretório de testes é excluído da versão publicada. O benchmark do comparador sintético disponível ao usuário não mede desempenho em fotografias reais. A referência de avaliação descreve casos com fotos reais, auditorias repetidas sem identificação da condição de geração, cobertura, falsos positivos e negativos e concordância.

O pacote canônico, os contratos públicos, os nomes de arquivos e a documentação operacional estão em inglês; as edições de leitura em português brasileiro [README.pt-BR.md](README.pt-BR.md) e [HOW_TO_USE.pt-BR.md](HOW_TO_USE.pt-BR.md) espelham README e HOW_TO_USE, preservando os comandos executáveis. Os textos literais do produto e as entradas originais do usuário em diferentes idiomas permanecem inalterados como evidência. Esta versão aplica-se somente a novos lotes e não inclui camada de compatibilidade ou migração de formatos anteriores.

## Licença

Distribuído sob a [Apache License 2.0](LICENSE). Copyright (c) 2026 Alexandre do Vale Brostel. Consulte [NOTICE](NOTICE). Os metadados de citação estão em [CITATION.cff](CITATION.cff).
