# Caso 001: Fotografias originais para dois cenários personalizados

[English](README.md) · [Visão geral do projeto](../../../README.pt-BR.md)

Cinco fotografias originais fornecidas, dois briefings de cenário personalizados e duas tentativas raster registradas sob o protocolo **EVA Foton 2.0.2**. Ambos os cenários (`scene_001_v00` e `scene_002_v00`) foram aprovados na primeira tentativa após o Passe 1 de visão geral e o Passe 2 com recortes a 100% (`exact_mark_fidelity` e `mark_isolated_structure`). Os JPEGs abaixo são exportações de exibição; a geração e as auditorias originais referem-se aos arquivos PNG nativos em 8K.

<table>
  <tr><th>Fotografia original</th><th>Cenário 001 / v00</th><th>Cenário 002 / v00</th></tr>
  <tr>
    <td width="25%" align="center"><img src="DEMO_001/original_001.jpeg" alt="Original fornecida mostrando o exterior, emblema, microfone e cabo do objeto" width="180"></td>
    <td width="37%" align="center"><img src="DEMO_001/img/run_002/scene_001_v00.jpg" alt="Primeiro cenário selecionado sobre uma base arquitetônica de pedra escura" width="265"></td>
    <td width="38%" align="center"><img src="DEMO_001/img/run_002/scene_002_v00.jpg" alt="Segundo cenário selecionado sobre suporte de mesa com cabo saindo da concha do microfone" width="265"></td>
  </tr>
</table>

Esta é uma execução documentada, não uma taxa geral de sucesso nem uma certificação independente de cada detalhe gerado. O software permanece white label: `DEMO_001` é uma amostra demonstrativa autorizada, não uma marca, modelo, categoria ou produto padrão fixo.

## Solicitação e ambiente de execução

Executado no Antigravity com EVA Foton `2.0.2` usando a API Gemini (`--api`, `--nano3`, `8K`, `2:3`) no modo `advanced scene custom` (`scene.json`), com uma geração por caso e sem repetições.

| Configuração | Evidência |
|---|---|
| Perfil, modo, estratégia | `advanced scene custom` no contrato resolvido |
| Aplicativo agente | Antigravity (fluxo `2.0.2`) |
| Gerador raster | `gemini_api` (`input_ordering`: `references_before_prompt`) |
| Modelo raster | `gemini-nano-banana-3`, registrado em ambos os arquivos de tentativa |
| Entrega solicitada | Classe `8K`, proporção `2:3` |
| Dimensões PNG nativas medidas | `6656 × 9984` pixels em ambas as tentativas |
| Dimensões JPEG de exibição medidas | `6656 × 9984` pixels em ambas as exportações |
| Fontes do produto | Cinco fotografias JPEG, 199.215 bytes no total |
| Saídas de cenário planejadas / selecionadas | 2 / 2, conforme o manifesto final |
| Tentativas registradas | 2: uma chamada `v00` por cenário |
| Pesquisa externa do produto | Nenhuma registrada |
| Versão que contém este caso | 2.0.2 |

## Entradas e transformação permitida

O [briefing personalizado completo](DEMO_001/scene.json) define dois cenários sem pessoas ou mãos:

1. **Obsidian Acoustic Monolith:** palco arquitetônico em pedra escura, iluminação direcional controlada e discreto destaque carmesim na borda.
2. **Pro Esports Battlestation Desk:** mesa escura com suporte de alumínio separado e iluminação ambiente controlada ao fundo.

As cinco originais estabelecem a geometria visível puramente por topologia observada (sem nomeação comercial inferida de marca ou edição): conchas pares, carcaça angular com coluna arredondada alta, faixa vermelha entalhada brilhante, banda inferior preta brilhante, microfone articulado com cápsula retangular facetada, bota nervurada e cabo trançado saindo apenas da concha do microfone, blocos terminais da haste com nervuras transversais, sliders metálicos planos e tela interna oval com pontos vermelhos. O emblema angular branco em W é registrado como `surface_scoped_mark` confinado a `outer_face_mic_side_earcup` com `preserve_exact_mark_design=true`. Consulte [referências](DEMO_001/sys/run_002/references.md), [inventário](DEMO_001/sys/run_002/inventory.json) e [verdade global](DEMO_001/sys/run_002/product_truth.json).

**O briefing solicita explicitamente restauração cosmética.** As almofadas originais e o forro da haste apresentam desgaste/descamação; o cenário pede couro sintético cinza-escuro fosco íntegro sem alterar forma, tamanho ou posição das costuras.

| Original | Pixels | Evidência principal | Arquivo |
|---|---|---|---|
| 001 | 576 × 1280 | Exterior do lado do microfone, emblema, faixa vermelha, pivô, haste | [JPEG](DEMO_001/original_001.jpeg) |
| 002 | 576 × 1280 | Almofada interna oposta e tela com pontos vermelhos | [JPEG](DEMO_001/original_002.jpeg) |
| 003 | 576 × 1280 | Sliders pares, contagens frontais, saída única do cabo | [JPEG](DEMO_001/original_003.jpeg) |
| 004 | 576 × 1280 | Microfone rotacionado e geometria da cápsula | [JPEG](DEMO_001/original_004.jpeg) |
| 005 | 1280 × 576 | Bota nervurada do cabo, trançado, carcaça externa e fragmento do emblema | [JPEG](DEMO_001/original_005.jpeg) |

## Sequência operacional e resultados registrados

1. Inventariar as cinco originais e registrar hashes SHA-256 e dimensões medidas.
2. Inspecionar as cinco originais, salvar descrições puramente topológicas (`original_001.json`–`original_005.json`) e reconciliar nove atributos globais rastreáveis em `product_truth.json` (incluindo `surface_scoped_mark=true` em `mic_side_emblem`).
3. Concluir `description_audit.json` e definir `descriptions_conform=true` com `evidence_version=1`.
4. Salvar o contrato de execução, configurações congeladas, dois itens planejados e prompts em seis blocos validados via `scripts/evidence.py --prompt`.
5. Reservar e gerar `scene_001_v00` (`references_before_prompt`), extrair recortes nativos a 100% (`exact_mark_fidelity` + `mark_isolated_structure`) via `scripts/audit_regions.py --extract-crops`, auditar os dois passes e aprovar antes de iniciar `scene_002_v00`.
6. Reservar e gerar `scene_002_v00`, extrair recortes a 100%, auditar os dois passes (confirmando a saída do cabo na concha do microfone e a concha oposta limpa) e aprovar.

| Tentativa | Resultado registrado | Achado registrado | JPEG de exibição |
|---|---|---|---|
| `scene_001_v00` | Aprovada e selecionada | Ambos os passes e recortes a 100% conformes | [5.551.030 bytes](DEMO_001/img/run_002/scene_001_v00.jpg) |
| `scene_002_v00` | Aprovada e selecionada | Ambos os passes e recortes a 100% conformes (cabo no lado do microfone) | [6.465.255 bytes](DEMO_001/img/run_002/scene_002_v00.jpg) |

## Verificação e conteúdo do pacote

O [registro de verificação](verification.json) separa propriedades medidas dos julgamentos visuais registrados. Os intervalos medidos entre reserva e conclusão foram `52,837` e `57,007` segundos (`local_upscale_applied=false`, `native_resolution_verified=false`, `seed=null`). Os PNGs nativos pesados e os recortes PNG permanecem fora da distribuição Git; seus hashes e dimensões estão em `verification.json`.
