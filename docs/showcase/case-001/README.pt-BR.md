# Caso 001: Das fotografias originais a dois cenários personalizados

[English](README.md) · [Visão geral do projeto](../../../README.pt-BR.md)

Cinco fotografias originais fornecidas, dois cenários personalizados e três tentativas raster registradas. O lote selecionou o primeiro cenário em v00 e o segundo em v01, após rejeitar um defeito no posicionamento do cabo. Os JPEGs abaixo são as versões de exibição fornecidas pelo usuário; a geração e as auditorias originais referem-se aos arquivos PNG.

<table>
  <tr><th>Fotografia original</th><th>Cenário 001 / v00</th><th>Cenário 002 / v01</th></tr>
  <tr>
    <td width="25%" align="center"><img src="DEMO_001/original_001.jpeg" alt="Original fornecido mostrando a carcaça, o emblema, o microfone e o cabo" width="180"></td>
    <td width="37%" align="center"><img src="DEMO_001/img/run_001/scene_001_v00.jpg" alt="Primeiro cenário selecionado sobre uma base arquitetônica de pedra escura" width="265"></td>
    <td width="38%" align="center"><img src="DEMO_001/img/run_001/scene_002_v01.jpg" alt="Segundo cenário selecionado, após correção, sobre um suporte de mesa" width="265"></td>
  </tr>
</table>

Este é um caso documentado, não uma taxa geral de sucesso nem uma certificação independente de todos os detalhes gerados. O software permanece white label: `DEMO_001` é uma amostra demonstrativa autorizada, não uma marca, modelo, categoria ou produto padrão da ferramenta. As marcações visíveis pertencem ao objeto fotografado; sua presença não representa endosso comercial.

## Solicitação e ambiente de execução

O usuário informou ter executado esta chamada no Antigravity, usando **Gemini 4 Hydrogen Medium** como agente:

```text
/eva-foton advanced scene custom --api --scene "scene.json" --res 8K --ratio 2:3
```

O diretório do produto foi informado separadamente. Seu caminho absoluto privado foi removido desta edição pública. `/eva-foton` é a forma de acionamento usada naquele ambiente; a notação canônica da skill no projeto permanece `$eva-foton`. São acionamentos da skill em um assistente, não comandos independentes de terminal.

| Parâmetro | Evidência |
|---|---|
| Perfil, modo e estratégia | `advanced scene custom` no contrato resolvido |
| Aplicativo e modelo do agente | Antigravity / Gemini 4 Hydrogen Medium, conforme informação do usuário |
| Gerador raster | `gemini_api` |
| Modelo raster | `gemini-nano-banana-3`, registrado nas três tentativas |
| Entrega solicitada | Classe `8K` do adaptador, proporção `2:3` |
| Dimensões medidas dos PNGs nativos | `6656 × 9984` pixels nas três tentativas |
| Dimensões medidas dos JPEGs fornecidos | `6656 × 9984` pixels nas três exportações |
| Fotografias de origem | Cinco JPEGs, totalizando 199.215 bytes |
| Cenários planejados / selecionados | 2 / 2, conforme o manifesto final |
| Tentativas registradas | 3: duas chamadas v00 e uma correção v01 |
| Pesquisa externa sobre o produto | Nenhuma registrada |
| Versão que incorpora o caso | 2.0.1 |

O modelo do agente e o modelo raster cumprem funções diferentes. Os registros raster não identificam de forma independente o modelo do agente. Não foi registrado um identificador de versão/commit do executor; incorporar o caso à versão 2.0.1 não comprova a identidade exata do build usado na execução original.

## Entradas e transformação permitida

O [briefing personalizado completo](DEMO_001/scene.json) define dois cenários sem pessoas ou mãos:

1. **Obsidian Acoustic Monolith:** base arquitetônica de pedra escura, iluminação direcional controlada e um discreto contorno de luz carmesim.
2. **Pro Esports Battlestation Desk:** ambiente de mesa escuro, suporte separado e iluminação discreta ao fundo.

Os cinco originais estabelecem a geometria visível, os componentes em pares, as formas do emblema e dos detalhes coloridos, o microfone articulado, o percurso do cabo, os ajustes da haste e o padrão da malha interna. Os descritivos individuais e a evidência compartilhada mantêm seus vínculos com as fontes. Consulte os [papéis das referências](DEMO_001/sys/run_001/references.md), o [inventário](DEMO_001/sys/run_001/inventory.json) e a [verdade global](DEMO_001/sys/run_001/product_truth.json).

**O briefing solicita restauração cosmética explicitamente.** As almofadas e o revestimento originais apresentam desgaste e descascamento; o cenário solicita acabamento limpo e íntegro, preservando a forma. Assim, o exemplo combina identidade do produto baseada em evidências com uma alteração de apresentação expressamente solicitada. Ele não deve ser descrito como preservação do estado físico original nem como prova de reprodução exata das texturas. Essa restauração não é uma autorização padrão para outros produtos.

Todas as fotografias originais estão incluídas com bytes inalterados e nomes neutros:

| Original | Pixels | Evidência principal | Arquivo |
|---|---|---|---|
| 001 | 576 × 1280 | Lateral externa, emblema, detalhe colorido, microfone e haste | [JPEG](DEMO_001/original_001.jpeg) |
| 002 | 576 × 1280 | Almofada interna oposta e malha com padrão pontilhado | [JPEG](DEMO_001/original_002.jpeg) |
| 003 | 576 × 1280 | Ajustes em pares, construção frontal e cabo | [JPEG](DEMO_001/original_003.jpeg) |
| 004 | 576 × 1280 | Estado alternativo da articulação do microfone | [JPEG](DEMO_001/original_004.jpeg) |
| 005 | 1280 × 576 | Saída e trama do cabo, grafismo externo e revestimento | [JPEG](DEMO_001/original_005.jpeg) |

## Sequência operacional e resultados registrados

1. Inventariar os originais e registrar hashes e dimensões medidas.
2. Inspecionar os cinco originais, salvar um descritivo por fonte e reconciliar sete atributos globais rastreáveis.
3. Concluir a auditoria dos descritivos e registrar `descriptions_conform=true` e `evidence_version=1`.
4. Salvar o contrato resolvido, as configurações congeladas, os dois itens planejados e os prompts em seis blocos, com cinco anexos originais em ordem explícita.
5. Reservar e gerar a primeira versão de cada cenário pela API.
6. Inspecionar os resultados completos e as regiões de detalhe; rejeitar o posicionamento inicial do cabo no segundo cenário.
7. Preservar a tentativa rejeitada, executar a correção v01 fundamentada nas evidências e registrar as seleções e o relatório final.

| Tentativa | Resultado registrado na auditoria e no manifesto | Constatação registrada | JPEG fornecido |
|---|---|---|---|
| `scene_001_v00` | Aprovada e selecionada | Dois passes de auditoria registrados como concluídos | [4.625.554 bytes](DEMO_001/img/run_001/scene_001_v00.jpg) |
| `scene_002_v00` | Rejeitada | Cabo e proteção de saída conectados ao componente oposto | [4.866.608 bytes](DEMO_001/img/run_001/scene_002_v00.jpg) |
| `scene_002_v01` | Aprovada e selecionada | Posicionamento do cabo corrigido, segundo a auditoria | [5.236.655 bytes](DEMO_001/img/run_001/scene_002_v01.jpg) |

Na primeira tentativa houve um cenário aprovado e um rejeitado. Ao final, foram selecionados dois cenários após uma correção, em três tentativas raster registradas. A versão rejeitada foi mantida para permitir examinar o ciclo real de correção, além dos resultados selecionados.

### O que mudou na correção

A evidência posiciona a proteção de saída e o cabo trançado no mesmo componente que contém o emblema e o microfone articulado. A [auditoria da v00](DEMO_001/sys/run_001/audit/scene_002_v00.json) registra que o gerador conectou o cabo ao outro componente e classifica o defeito como `orientation_mismatch`.

O [prompt da v01](DEMO_001/sys/run_001/prompts/scene_002_v01.txt) preserva os seis blocos completos e vincula explicitamente a saída do cabo ao componente do emblema/microfone, exigindo ausência de cabo e proteção no componente oposto. A [auditoria da v01](DEMO_001/sys/run_001/audit/scene_002_v01.json) registra a correção como conforme. O caso demonstra uma restrição negativa baseada em evidência e uma relação explícita de conexão entre peças.

<table>
  <tr><th>v00 rejeitada</th><th>v01 selecionada</th></tr>
  <tr>
    <td width="50%"><img src="DEMO_001/img/run_001/scene_002_v00.jpg" alt="Versão rejeitada: o cabo sai do componente oposto" width="360"></td>
    <td width="50%"><img src="DEMO_001/img/run_001/scene_002_v01.jpg" alt="Versão corrigida: o cabo sai do componente com emblema e microfone" width="360"></td>
  </tr>
</table>

## Verificações realizadas para esta documentação

O [registro de verificação](verification.json) separa propriedades medidas dos arquivos dos julgamentos visuais registrados na execução:

- Os hashes dos cinco originais correspondem ao inventário. O validador de evidências informa conformidade documental.
- Os três PNGs nativos passaram pelas verificações locais de chunks/CRC e dimensões; seus hashes correspondem ao manifesto e às auditorias.
- Os três JPEGs fornecidos foram decodificados com sucesso e medem 6656 × 9984 pixels. Foram copiados sem recodificação. A correspondência JPEG/PNG baseia-se nos nomes de item/versão fornecidos, nas dimensões e na comparação visual geral; os bytes e hashes são diferentes.
- As três auditorias atendem aos requisitos documentais de conclusão. `audit_ready` retorna verdadeiro para as duas tentativas selecionadas e falso para a rejeitada. Essas verificações não realizam nem comprovam interpretação visual.
- Foi realizada uma comparação visual geral para a documentação. A execução original registra os dois passes visuais e a inspeção de recortes em resolução integral; esta revisão documental não declara nova auditoria exaustiva de pixels a 100% nem certificação independente e cega.

Os campos registrados pelo adaptador indicam `local_upscale_applied=false` e `native_resolution_verified=false`. Portanto, a medição sustenta as dimensões entregues, sem comprovar síntese nativa do provedor nesse tamanho. Seed consta como não suportada/nula e a reprodução exata não é garantida.

Os intervalos registrados entre reserva e conclusão são 102,968, 82,788 e 93,928 segundos, totalizando 279,684 segundos nas três tentativas. Esses valores descrevem somente as operações registradas, não o fluxo completo de análise e auditoria, um benchmark geral de velocidade ou o faturamento. Não há custo monetário verificado.

## Conteúdo do pacote e proveniência

A edição pública inclui os 27 artefatos textuais do briefing e do lote, os cinco JPEGs originais e os três JPEGs de resultados fornecidos. Preserva descritivos, auditoria de reconciliação, verdade global, contrato e configurações congeladas, inventário, manifesto, progresso, relatório, papéis das referências, prompts, solicitações de operação, registros de tentativas e auditorias visuais.

| Local | Conteúdo |
|---|---|
| [`DEMO_001/scene.json`](DEMO_001/scene.json) | Dois briefings personalizados completos |
| [`DEMO_001/sys/run_001/json/`](DEMO_001/sys/run_001/json/) | Cinco descritivos de origem |
| [`DEMO_001/sys/run_001/prompts/`](DEMO_001/sys/run_001/prompts/) | Três prompts raster completos |
| [`DEMO_001/sys/run_001/requests/`](DEMO_001/sys/run_001/requests/) | Solicitações de operação sanitizadas |
| [`DEMO_001/sys/run_001/attempts/`](DEMO_001/sys/run_001/attempts/) | Parâmetros de chamada, horários, hashes e metadados de entrega |
| [`DEMO_001/sys/run_001/audit/`](DEMO_001/sys/run_001/audit/) | Duas aprovações e a rejeição |
| [`DEMO_001/sys/run_001/manifest.json`](DEMO_001/sys/run_001/manifest.json) | Histórico completo e seleções dos resultados nativos |
| [`DEMO_001/sys/run_001/REPORT.md`](DEMO_001/sys/run_001/REPORT.md) | Edição normalizada do relatório original |
| [`artifact-provenance.json`](artifact-provenance.json) | Política de normalização e hashes dos textos originais/publicados |
| [`CHECKSUMS.json`](CHECKSUMS.json) | Hashes e tamanhos dos arquivos distribuídos, exceto o próprio arquivo de checksums |

Os PNGs nativos pesados e os três recortes PNG de detalhe permanecem no lote privado de origem. Seus hashes, tamanhos e dimensões medidos estão documentados em `verification.json`. As três saídas nativas totalizam 251.278.856 bytes; as três exportações JPEG totalizam 14.728.817 bytes, aproximadamente 94,1% menos. Os hashes PNG nas auditorias históricas referem-se aos arquivos nativos, não aos JPEGs incluídos. Os JPEGs servem à demonstração e não substituem a evidência nativa de auditoria.

**Esta é uma edição arquivística normalizada, não um diretório de execução retomável.** Identificadores de produto/lote, nomes de fontes, caminhos absolutos e identificadores de sessão foram normalizados; IDs de operações do provedor foram removidos. Os hashes históricos da execução e dos documentos foram preservados como registros históricos; o texto normalizado tem bytes diferentes e novos hashes em `artifact-provenance.json` e `CHECKSUMS.json`. Caminhos PNG sem binário correspondente são referências históricas intencionais, não indicações de que esses arquivos estejam distribuídos. Nenhuma migração, chamada de API ou reinício de tentativas foi realizado para criar este caso.

Não foram incluídos chave de API, cabeçalho de autenticação, arquivo de credenciais/configuração pessoal, segredo de ambiente ou email do visitante. Esta preparação documental não realizou chamada de API de geração nem publicou conteúdo no GitHub. O diretório original do produto permanece inalterado.
