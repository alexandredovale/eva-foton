# EVA Fóton (`eva-foton`) — Guia de Uso

Aplicativo e skill white label de **evidência algorítmica para imagens**, derivado conceitualmente do [EVA — Evidence Algorithm](https://github.com/alexandredovale/eva). Enquanto o EVA governa como a evidência documental textual é formada, selecionada e comprovada, o **EVA Fóton** governa como a evidência visual primária de um objeto real é extraída em JSON, reconciliada globalmente sem redundância e auditada após a geração raster para impedir alucinações visuais.

Sem marca fixa, logotipos embutidos, fotos de clientes ou credenciais no pacote. Exige apenas Python 3.11+ (biblioteca padrão) para os utilitários locais de inspeção.

---

## 1. Modo Padrão — Uso Imediato (sem `INSTALAR.cmd` e sem chave de API)

**Usar o `INSTALAR.cmd` não é obrigatório.** Para usar o EVA Fóton normalmente com o gerador de imagem local/nativo do seu próprio ambiente (assistente/IDE):

1. Copie ou importe a pasta `eva-foton` diretamente para o diretório de skills do seu ambiente.
2. Envie o pedido acionando a skill (`/eva-foton` ou `$eva-foton`):

```text
Use $eva-foton com as fotos originais do SKU MEU-SKU.
Preserve a identidade física usando o gerador de imagem do ambiente e audite cada saída.
Não faça pesquisa online adicional.
```

Nesse modo padrão, toda a cadeia de evidência algorítmica funciona integralmente (inventário SHA-256, JSONs individuais, JSON global sem redundância `verdade_produto.json`, trava `descritivos_conformes=true`, auditoria visual dupla, `manifesto.json` e `RELATORIO.md`), sem solicitar chave de API.

---

## 2. Modo API — Configurar e Usar Gemini / Nano Banana (Opcional)

A chave da API Gemini habilita o **Modo API**, necessário **somente se você quiser** disparar chamadas diretas à API oficial `gemini-nano-banana-3` (por exemplo, para controlar classes dedicadas `1K`, `2K`, `4K` ou `8K` via `scripts/gerar_imagem.py`).

### Como habilitar o Modo API

- **No Windows:** abra `eva-foton/INSTALAR.cmd`.
- **Em qualquer sistema (terminal interativo):** execute `python eva-foton/scripts/instalar.py` (ou `python scripts/instalar.py --destino CAMINHO/eva-foton`, ou `--configurar` se a pasta da skill já estiver no destino).

O configurador solicita a chave da API Gemini com entrada oculta e a armazena fora da skill (`~/.config/eva-foton/settings.json`), protegida por DPAPI no Windows ou permissão `0600` nos demais sistemas. Nunca envie a chave no chat. Ele não realiza chamada paga ao salvar a chave.

### Como pedir geração no Modo API

```text
Use $eva-foton com as fotos originais do SKU MEU-SKU.
Gere uma foto de estúdio por original em 2K, proporção 3:2,
usando a API Gemini configurada. Autorizo o envio das referências
e o uso dessa API neste lote. Preserve a identidade física e audite cada saída.
Não faça pesquisa online adicional.
```

No Modo API, um pedido explícito por `1K`, `2K`, `4K` ou `8K` prevalece sobre o padrão configurado (`4K`, `3:2`). A resolução efetivamente entregue sempre é medida nos bytes gerados e registrada sem ampliação local.

---

## Retomada de Lotes

Para retomar um lote interrompido, informe `SKU` e `RUN` e peça “Prosseguir”. O lote mantém o modo de geração, resolução, proporção, modelo, seleções aprovadas e o limite cumulativo de tentativas (`v00`–`v03`). Mudança de modo ou resolução requer um novo lote explicitamente solicitado, preservando o anterior.

## Cadeia de Evidência Verificável

- Fotografias originais preservadas byte a byte (`inventory.json` com SHA-256).
- Descritivo JSON individual por foto (`original_NNN.json`) + descritivo global único sem redundância (`verdade_produto.json`).
- Confronto pré-geração (`auditoria_descritivos.json`) com trava explícita `descritivos_conformes=true` antes de liberar prompts e geração.
- Prompts integrais em seis blocos consumindo o par `individual + global`, reservas por tentativa, imagens preservadas, dimensões e hashes medidos.
- Auditoria visual em **verificação dupla de conformidade** (Passe 1: vista, estrutura e fundo; Passe 2: microdetalhes e invariantes globais do objeto), `manifesto.json` incremental e `RELATORIO.md`.
