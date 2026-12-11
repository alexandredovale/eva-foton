# Contrato de arquivos, auditoria e retomada

Este contrato conserva os campos usados pelo fluxo de evidência algorítmica do EVA Fóton e substitui dependências de modelo, ferramenta e caminho fixos por valores reais do ambiente. Não altera permissões nem autoriza um segundo executor sobre um lote ativo.

## Organização

Todos os caminhos nos documentos são relativos à pasta do SKU. Use um identificador RUN exclusivo, por exemplo data/hora mais identificador aleatório, sem separadores de caminho.

```text
SKU/
  frente.jpg
  detalhe.png
  img/RUN/
    studio_001_v00.png
    studio_001_v01.png           somente quando necessário
  sys/RUN/
    inventory.json
    image_settings.json
    json/original_001.json
    auditoria_descritivos.json
    verdade_produto.json
    prompts/studio_001_v00.txt
    tentativas/studio_001_v00.json
    auditoria/studio_001_v00.json
    progress.json
    referencias.md
    manifesto.json
    RELATORIO.md
```

Imagens rejeitadas também ficam em `img/RUN`. Recortes de conferência, conversões de artes, logs e suporte ficam em `sys/RUN`. Não altere `sys/status.json` nem arquivos do servidor durante uma execução independente. Não procure entradas em subpastas.

## Inventário e configurações

```json
{
  "sku": "MEU-SKU",
  "run": "RUN",
  "photos": [
    {"source": "frente.jpg", "sha256": "HASH_REAL", "bytes": 1234}
  ]
}
```

Substitua os valores de exemplo por dados efetivamente medidos. As listas de fotos devem ser ordenadas de forma estável. Inclua apenas fotos realmente fornecidas. Artes oficiais podem ser registradas adicionalmente, com seus hashes, sem misturá-las à contagem de fotografias originais.

`image_settings.json` registra `resolution`, `aspect_ratio` e `model`, sem credenciais. Num lote novo, o pedido explícito do usuário prevalece sobre o padrão da instalação. O adaptador aceita 1K/2K/4K/8K e mede as dimensões efetivas. Depois da primeira tentativa, conserve resolução, proporção e modelo no mesmo lote. Consulte api-gemini.md para a integração.

No modo documental, `sha256` e dimensões não mensuráveis são `null`, acompanhados da limitação. Não invente hashes. Esses documentos precisam de reconciliação com os bytes locais antes de servir à validação do aplicativo.

## Manifesto incremental

Crie todos os itens antes da primeira geração, inicialmente com `attempts=[]` e `selected=null`. Registre a correspondência `source` e `source_json` por item, além da lista de referências. Atualize após cada reserva, retorno e auditoria, sem perder o estado anterior.

Exemplo de uma tentativa finalizada e aprovada:

```json
{
  "sku": "MEU-SKU",
  "model": null,
  "reasoning_effort": null,
  "image_tool": null,
  "raster_model": null,
  "references": [
    {
      "source": "frente.jpg",
      "sha256": "HASH_REAL_DA_FONTE",
      "json": "sys/RUN/json/original_001.json"
    }
  ],
  "items": [
    {
      "id": "studio_001",
      "type": "studio",
      "source": "frente.jpg",
      "source_json": "sys/RUN/json/original_001.json",
      "status": "approved",
      "selected": "img/RUN/studio_001_v00.png",
      "attempts": [
        {
          "version": 0,
          "image": "img/RUN/studio_001_v00.png",
          "sha256": "HASH_REAL_DA_SAIDA",
          "width": 1248,
          "height": 832,
          "prompt": "sys/RUN/prompts/studio_001_v00.txt",
          "audit": "sys/RUN/auditoria/studio_001_v00.json",
          "status": "approved"
        }
      ]
    }
  ]
}
```

Preencha modelo analítico, esforço e modelo raster somente quando identificáveis; `null` é preferível a supor uma versão. A escolha do modelo não é fixa na skill. Registre provedor, modelo e ID real da chamada também por tentativa, porque pendências podem usar outra configuração posteriormente autorizada.

Os exemplos não representam aprovação concedida. Em uma tentativa rejeitada, use `rejected` e mantenha a imagem; em erro sem arquivo, `image`, hash e dimensões ficam `null`, com `status=error`. Toda tentativa chamada/reservada deve ter registro, inclusive erro. Versões finalizadas seguem inteiros contíguos de 0 a no máximo 3; nomes usam v00–v03. Não selecione um item pendente ou com erro.

## Auditoria por tentativa

```json
{
  "visually_inspected": false,
  "verificacao_dupla": {
    "passe_1_vista_e_estrutura": false,
    "passe_2_microdetalhes_e_invariantes_sku": false
  },
  "status": "rejected",
  "defects": ["Conferência visual ainda não realizada."],
  "unverified": [],
  "checks": []
}
```

Este é um estado inicial, não uma auditoria concluída. Após abrir e comparar a saída, registre `visually_inspected=true`, os critérios examinados e suas evidências. Cada entrada de `checks` contém `criterio`, `fonte_evidencia` e `resultado`. Use resultados claros: `conforme`, `divergente` ou `nao_verificado`. Para contagens, registre o valor esperado e observado por instância; para resolução, as duas dimensões pedidas e recebidas.

Confira estrutura, orientação funcional, planos, proporções, todos os conjuntos repetidos, peças, fixações visíveis, texturas, cores, textos, símbolos e logotipo em **verificação dupla de conformidade**:
- **Passe 1 (`passe_1_vista_e_estrutura`):** confira vista, ângulo, proporções globais, gabinete, portas e limpeza de fundo contra a foto original daquele item.
- **Passe 2 (`passe_2_microdetalhes_e_invariantes_sku`):** confira com ampliação cada peça secundária ou interna visível (como dobras na borda de encaixe de grades, perfil geométrico e espaçadores de puxadores/pegadores, apoios, dobradiças, rebites, ranhuras e inscrições) considerando **o descritivo individual da própria imagem + o global (`verdade_produto.json`)** e comparando contra **todas** as fotos originais do mesmo SKU que confirmam esses detalhes, garantindo que nenhum invariante do SKU tenha sido simplificado ou trocado (ex.: barra retangular virar cilindro).

A comparação precisa usar fotos originais, nunca apenas o prompt ou uma versão anterior gerada.

`approved` exige `visually_inspected=true`, ambos os passes da `verificacao_dupla` marcados como `true`, `defects=[]`, evidências não vazias, arquivo íntegro e resolução suficiente. Detalhes genuinamente ocultos podem permanecer em `unverified`; um critério obrigatório visível mas ambíguo, como a contagem de um conjunto completo, impede aprovação. Se o ambiente não permitir inspeção, registre a pendência e mantenha `selected=null`.

Erro de geração usa `status=error`, `visually_inspected=false` e descrição técnica sem chaves, headers ou corpos sensíveis. Caso um arquivo parcial exista, preserve-o e documente seu estado, sem selecioná-lo.

## Exclusão mútua e reserva de chamadas

Um executor independente deve adquirir uma trava por SKU em `SKU/sys/eva-foton.skill.lock` usando criação exclusiva, por exemplo `open(caminho, "x")` em Python. Registre apenas dono/ID de sessão, RUN e horário, sem dados secretos. Verifique antes que não haja trabalho do servidor sobre o SKU: a trava da skill não é compartilhada com a fila do aplicativo. Se não puder verificar, não processe sobre as mesmas pastas.

A trava fica durante todo o trabalho do executor. Ao terminar normalmente ou suspender sem chamada ativa, libere somente a trava que lhe pertence. Após falha abrupta, não apague uma trava apenas por idade: confirme que o executor parou e reconcilie eventual chamada externa antes de recuperar o lote. Sem essa confirmação, acompanhe ou registre o impedimento.

Antes de cada chamada raster:

1. Salve prompt e fontes, verifique o próximo número cumulativo e os caminhos de saída.
2. Crie `tentativas/studio_NNN_vNN.json` de forma exclusiva com `status=reserved`, ID do item, versão, provedor, prompt e referências. Essa reserva consome a versão e impede o mesmo envio por outro executor.
3. Chame uma única vez o gerador e guarde o ID da operação quando disponível. Consultas de status devem acompanhar esse ID, não criar novas operações.
4. Preserve o arquivo recebido sem sobrescrever outra versão. Registre suas dimensões, hash e o resultado da auditoria.
5. Grave o estado de tentativa e manifesto por temporário único no mesmo diretório seguido de substituição atômica. Histórico é cumulativo; não altere o conteúdo de tentativas já finalizadas. Se precisar corrigir uma auditoria, preserve a anterior e registre a revisão com motivo.

Timeout não prova que o provedor deixou de gerar. Reconcilie pelo ID e pelos arquivos existentes; nunca reenvie a mesma reserva. Se não puder determinar o resultado, registre a incerteza como tentativa consumida e mantenha a etapa bloqueada até decidir a continuação dentro das permissões do pedido. Não consuma automaticamente todas as versões ao detectar falha de serviço.

## Prosseguir

Conserve o mesmo SKU, RUN, resolução e IDs. Prefira o lote interrompido com trabalho útil salvo, sem confundi-lo com um lote concluído. Não inicie outro lote para esconder pendências.

- Confira inventário e hashes de fotos e artes oficiais fornecidas. Se as fontes mudaram, interrompa a retomada e informe a divergência; não altere o inventário para fazê-lo passar.
- Salve um checkpoint dos hashes de artefatos anteriores e do manifesto no suporte antes de novas escritas. Verifique sua preservação ao encerrar a retomada; arquivos mutáveis de progresso/manifesto/relatório devem conservar o histórico e as seleções.
- Reutilize JSONs, prompts, pesquisa e derivados. Arquivo salvo sem auditoria deve ser reconciliado primeiro, sem nova chamada.
- Conte versões a partir do manifesto, arquivos de saída, auditorias, reservas e metadados. Use a maior versão consumida mais um, até v03. Prompt ou pedido apenas preparado, sem reserva nem chamada, não consome tentativa.
- Preserve o prefixo de tentativas já finalizadas e toda seleção aprovada. Reconcilie registros interrompidos sem apagar o fato da reserva e da chamada.
- Não gere novamente aprovadas. Não gere v04. Itens no limite permanecem `rejeitado_no_limite` e `selected=null`.
- Ambientadas antigas ficam intactas no histórico, fora de geração e das métricas de estúdio.

## Conferência de arquivos e entrega

Valide JSONs, caminhos dentro do SKU, hashes, uma análise por original, uma imagem planejada por original, auditorias por tentativa, limite de versões e seleção aprovada. Confira integridade PNG e dimensões reais; abra a imagem para verificação visual. O auxiliar de inspeção verifica chunks/CRC, mas não substitui decodificação visual nem certifica geometria.

`referencias.md` informa pesquisa realmente feita ou sua ausência. `auditoria_descritivos.json` e `verdade_produto.json` registram a auditoria cruzada entre os JSONs individuais e o merge consolidado da verdade do SKU antes da geração. `progress.json` contém `stage` com a etapa real e `descritivos_conformes` (`true` exigido antes de gerar). `RELATORIO.md` deve informar SKU/RUN, modelos conhecidos, fontes, aprovadas/planejadas, seleção, resolução medida, limitações e próxima ação para pendências. Não descreva como feita uma ação apenas planejada.

Resultado completo requer todos os itens aprovados e todos os arquivos verificados. Havendo rejeições, entregue resultado parcial. Sem ferramenta, acesso ou permissão suficiente, registre bloqueio específico e entregue as etapas possíveis. Documentos preparados sem raster ou com hashes nulos não satisfazem o validador final do aplicativo local.
