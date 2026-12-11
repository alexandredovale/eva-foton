# Modo API — Integração Opcional com Gemini / Nano Banana

> **Módulo opcional:** executar `INSTALAR.cmd` (`scripts/instalar.py`) e configurar uma chave da API Gemini **não é obrigatório** para instalar ou usar o `eva-foton`. Por padrão, a skill funciona imediatamente com o gerador de imagem nativo/local do ambiente do usuário. Este documento aplica-se **somente** quando o usuário optar por configurar e utilizar chamadas diretas à API oficial Google (`gemini-nano-banana-3`).

Esta integração opcional usa a API oficial do Google, modelo `gemini-nano-banana-3`. Não usa serviços de terceiros que tenham “Nano Banana” no nome. A disponibilidade depende da conta e da cota. Não troca de modelo ou provedor em caso de falha quando o lote foi iniciado no Modo API.

## Instalação com entrada oculta

No Windows, execute `INSTALAR.cmd` na raiz do pacote extraído. Em terminal, de qualquer diretório:

```text
python CAMINHO_DO_PACOTE/scripts/instalar.py
```

O instalador pede a chave com entrada oculta, copia a skill para a pasta pessoal do Codex e grava a configuração em `~/.config/eva-foton/settings.json`, fora da skill. Não recebe a chave por argumento nem a imprime. Não lê `.env` de um projeto. O Windows protege o segredo com DPAPI do usuário; outros sistemas usam arquivo com permissão 0600 sem criptografia. Esse arquivo pessoal não deve ser anexado a chats ou pacotes.

Crie a chave no [Google AI Studio](https://aistudio.google.com/apikey). Nunca cole o segredo no chat. Criar ou instalar a configuração não testa o acesso por chamada paga. A instalação não precisa de PyYAML ou SDK externo.

Opções públicas:

```text
python CAMINHO_DO_PACOTE/scripts/instalar.py --resolucao 2K --proporcao 1:1
python CAMINHO_DO_PACOTE/scripts/instalar.py --destino DIRETORIO_DE_SKILLS/eva-foton
python CAMINHO_DA_SKILL/scripts/instalar.py --configurar
```

`--destino` identifica a pasta completa da skill, não seu diretório pai. A cópia é autossuficiente; o pacote original pode ser removido depois. O instalador não sobrescreve outra instalação; `--configurar` troca somente a configuração pessoal. Uma importação pela tela de skills do Codex ou Claude não executa scripts automaticamente: conclua essa etapa num terminal local que possa guardar o segredo. Em ambiente hospedado sem terminal pessoal ou armazenamento apropriado, use a configuração segura oferecida pelo ambiente e não peça a chave na conversa.

Para conferir somente campos públicos, sem chamada à API:

```text
python CAMINHO_DA_SKILL/scripts/gerar_imagem.py --check
```

## Resolução por pedido

Prioridade em lote novo: pedido explícito do usuário, depois padrão da instalação. O padrão inicial é 4K e 3:2. O pedido JSON deve transportar os valores; escrever apenas “2K” no prompt textual não configura a API. Valores aceitos: `1K`, `2K`, `4K`, `8K`, com K maiúsculo. Proporções suportadas pelo adaptador: `1:1`, `3:2`, `2:3`, `16:9`, `9:16`.

Exemplo: instalado com 4K, mas o usuário pede 1K. Crie um novo lote com `resolution="1K"`; o adaptador envia essa classe. Um pedido por 2K envia `"2K"`. Sem pedido, use o padrão pessoal. A resolução, proporção e modelo ficam congelados no mesmo lote após a primeira tentativa.

As classes do provedor dependem da proporção: 4K quadrado corresponde a 4096 × 4096; 4K 3:2 a 4992 × 3328. O adaptador guarda a tabela para as proporções aceitas e reprova uma saída abaixo do esperado em qualquer eixo. Mede os bytes recebidos e não aplica ampliação local. O serviço pode aplicar seu próprio processamento; a classe solicitada não é prova de geração nativa. 8K exige mais tempo/payload e tem disponibilidade/cobrança próprias.

## Uma tentativa de geração

Prepare inventário, JSONs, manifesto planejado e prompt antes da chamada. O adaptador exige `descritivos_conformes=true` em `SKU/sys/RUN/progress.json`, após a consolidação e auditoria dos descritivos. Reservas anteriores ainda pendentes ou com `outcome_unknown=true` bloqueiam novas versões até reconciliação. O diretório do SKU e os arquivos do pedido são relativos à raiz autorizada. Salve este pedido em `SKU/sys/RUN/pedidos/studio_001_v00.json`, substituindo os exemplos pelos dados reais:

```json
{
  "sku_dir": "SKU",
  "run": "RUN",
  "item_id": "studio_001",
  "version": 0,
  "prompt_file": "SKU/sys/RUN/prompts/studio_001_v00.txt",
  "references": ["SKU/frente.jpg"],
  "resolution": "2K",
  "aspect_ratio": "3:2"
}
```

Execute somente quando o uso da API estiver autorizado:

```text
python CAMINHO_DA_SKILL/scripts/gerar_imagem.py --raiz RAIZ_AUTORIZADA --request SKU/sys/RUN/pedidos/studio_001_v00.json
```

O adaptador envia o prompt e de uma a cinco referências PNG/JPEG/WEBP, total máximo de 20 MB, à API oficial. SVG deve ser convertido fielmente no suporte antes de anexar. Não anexe uma geração anterior como fonte da identidade. Artes oficiais devem ser explicitamente fornecidas como referências complementares dentro do SKU.

O script usa `x-goog-api-key` em header, endpoint oficial HTTPS, revisão `2026-05-20`, `response_format.image_size` e `aspect_ratio`. Não segue redirecionamentos nem registra headers, corpo de erro ou resposta bruta. Guarda o ID da operação quando disponível e consulta a mesma operação se assíncrona; nunca cria uma segunda chamada para “esperar”.

A saída fica em `SKU/img/RUN/studio_001_v00.png`; os metadados em `SKU/sys/RUN/tentativas/studio_001_v00.json`. O status será `generated_requires_visual_audit` ou `rejected_resolution`. Nenhum retorno é aprovação visual. Depois, abra a imagem, preencha a auditoria e atualize o manifesto conforme o contrato. Em erro, a reserva é preservada e a tentativa consumida. Sem resultado conhecido, reconcilie o ID e os arquivos antes de continuar; não reenvie.

## Fontes técnicas

Conferidas em 11 de dezembro de 2026: [geração de imagem](https://aistudio.google.com/docs/image-generation), [modelo Nano Banana 3](https://aistudio.google.com/docs/models/gemini-nano-banana-3), [Interactions API](https://aistudio.google.com/docs/interactions-overview) e [chaves da API](https://aistudio.google.com/docs/api-key). Verifique mudanças de disponibilidade/modelo antes de adaptar o código. Não presuma que os nomes comerciais de plataformas diferentes identifiquem a mesma API.
