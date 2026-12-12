# EVA Foton — Evidência Algorítmica para Imagens

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25129444.svg)](https://doi.org/10.5281/zenodo.25129444)

**Licença:** [Apache 2.0](LICENSE) · **Ecossistema:** [EVA — Evidence Algorithm](https://github.com/alexandredovale/eva)

O **EVA Foton** (`eva-foton`) é um aplicativo e skill white label de **evidência algorítmica aplicada a imagens**. Assim como o [EVA](https://github.com/alexandredovale/eva) constrói memória cognitiva documental verificável sobre textos — controlando como o contexto primário é estruturado, selecionado e comprovado —, o **EVA Foton** aplica o mesmo rigor probatório à fotografia e à síntese visual em estúdio: **a fotografia original é tratada como evidência primária literal**, e nenhuma saída é aprovada sem comprovação contra as fontes físicas do objeto.

> **Uso imediato (sem chave de API e sem `INSTALAR.cmd`):** basta copiar ou importar a pasta `eva-foton` para o diretório de skills do seu assistente/IDE e usar na hora com o **gerador de imagem local/nativo do seu próprio ambiente**. O executável `INSTALAR.cmd` (`scripts/instalar.py`) **não é obrigatório** — ele é um recurso opcional (**Modo API**) apenas para quem desejar conectar uma chave da API Gemini / Nano Banana (`1K` a `8K`).

## Por que EVA Fóton

Geradores de imagem convencionais operam por aproximação estatística de prompt: simplificam geometrias construtivas (como dobras de encaixe em grades ou o perfil plano de um puxador), inventam logotipos em superfícies inexistentes, truncam escalas numéricas e misturam características de produtos similares. Quando uma característica aparece nítida em apenas uma foto do conjunto, abordagens isoladas por imagem perdem esse vínculo nas demais vistas.

O **EVA Foton** resolve essa vulnerabilidade desacoplando a **extração e reconciliação da evidência visual** da **inferência generativa raster**:

```text
Fotografias originais (evidência primária literal, SHA-256)
  → JSON descritivo individual por vista (original_NNN.json)
  → mescla global única sem redundância (verdade_produto.json)
  → confronto factual e consolidação separada (auditoria_descritivos.json → descritivos_conformes=true)
  → síntese controlada de estúdio (gerador nativo do ambiente por padrão | API Gemini Nano Banana opcional)
  → auditoria visual em verificação dupla (Passe 1: vista/estrutura | Passe 2: microdetalhes/invariantes)
  → seleção comprovada no manifesto incremental
```

Enquanto o gerador produz os pixels, o **EVA Foton** governa **como a evidência visual do objeto é formada, reconciliada entre vistas e auditada após cada tentativa**.

## Como o EVA Fóton funciona

- **Funciona de imediato com o gerador local/nativo do usuário:** não exige `INSTALAR.cmd` nem chave de API para instalar ou operar. Por padrão, utiliza o gerador/editor de imagem disponível no próprio ambiente do usuário.
- **Evidência primária imutável:** apenas fotografias originais na raiz do SKU são lidas como entradas, preservadas byte a byte com verificação SHA-256 (`inventory.json`). Saídas geradas nunca se tornam fonte da verdade.
- **Descritivo individual + global sem redundância:** cada foto gera seu `original_NNN.json`; em seguida, `verdade_produto.json` consolida uma única vez os parâmetros comuns reais do objeto e suas regras de visibilidade por estado (ex.: peças ou logotipos visíveis apenas com tampa/porta fechada vs. aberta).
- **Confronto factual e trava pré-geração:** cada descritivo individual é confrontado com o global (`auditoria_descritivos.json`) e consolidado separadamente sem duplicar o global. Nenhuma geração começa antes de `descritivos_conformes=true`.
- **Verificação dupla de conformidade:** toda imagem gerada passa por dois passes obrigatórios de auditoria visual (`passe_1_vista_e_estrutura` e `passe_2_microdetalhes_e_invariantes_sku`), com limite estrito de até três refações (`v01`–`v03`) além da `v00`, preservando todo o histórico para rastreabilidade.
- **Modo API — Gemini / Nano Banana (`1K` a `8K`):** opcionalmente, quem desejar chamadas diretas em `1K`, `2K`, `4K` ou `8K` (`1:1`, `3:2`, `2:3`, `16:9`, `9:16`) à API oficial `gemini-nano-banana-3` pode executar `INSTALAR.cmd` / `scripts/instalar.py`. A chave fica armazenada fora da skill (`~/.config/eva-foton/settings.json`), protegida por DPAPI no Windows ou permissão `0600` em sistemas Unix, exigindo apenas Python 3.11+ (biblioteca padrão).

## Como Instalar e Usar

### 1. Modo Padrão (imediato, sem API e sem `INSTALAR.cmd`)

Copie ou importe a pasta `eva-foton` para o diretório de skills do seu agente/IDE e acione a skill diretamente (`/eva-foton` ou `$eva-foton`):

```text
Execute /eva-foton para C:\caminho\do\MEU-SKU
```

O agente executará todo o funil de evidência algorítmica e gerará as imagens de estúdio com o gerador nativo do seu ambiente.

### 2. Modo API — Habilitar Gemini / Nano Banana (opcional)

Somente se você **quiser** gerar lotes diretamente pela API oficial Gemini / Nano Banana (por exemplo, em `2K`, `4K` ou `8K`), execute o configurador com entrada oculta de chave:

- **Windows:** dê duplo clique em `INSTALAR.cmd`
- **Terminal interativo (qualquer SO):**
  ```bash
  python scripts/instalar.py
  # ou apontando para um diretório específico de skills:
  python scripts/instalar.py --destino CAMINHO_DE_SKILLS/eva-foton
  ```

Consulte [`COMO_USAR.md`](COMO_USAR.md) para exemplos detalhados dos dois modos e instruções de retomada de lotes.

## Estrutura do Repositório

- [`SKILL.md`](SKILL.md) — Especificação operacional completa da skill.
- [`COMO_USAR.md`](COMO_USAR.md) — Guia prático do modo padrão (sem API) e do Modo API (opcional).
- `scripts/inspecionar_arquivos.py` — Inspetor somente leitura de fontes, SHA-256 e chunks/CRC de PNG.
- `INSTALAR.cmd` / `scripts/instalar.py` — Configurador opcional para quem optar por usar chave da API Gemini.
- `scripts/gerar_imagem.py` / `scripts/configuracao.py` — Adaptador opcional de chamada única reservada à API oficial e persistência segura de credencial fora da skill.
- `references/` — Contratos detalhados de [fidelidade e JSON](references/fidelidade-json.md), [direção de arte](references/direcao-arte.md), [saídas e retomada](references/contrato-saidas.md) e [integração opcional API](references/api-gemini.md).
- `agents/openai.yaml` — Metadados de interface do pacote.

## Relação com o projeto EVA

- **[EVA (`alexandredovale/eva`)](https://github.com/alexandredovale/eva):** arquitetura de evidência algorítmica para memória cognitiva documental e RAG rastreável sobre documentos textuais.
- **EVA Fóton (`eva-foton`):** arquitetura de evidência algorítmica para extração descritiva, reconciliação multi-vista e síntese fotográfica verificável sobre imagens.

## Licença

Distribuído sob a [Apache License 2.0](LICENSE). Copyright (c) 2026 Alexandre do Vale Brostel. Consulte [`NOTICE`](NOTICE).
