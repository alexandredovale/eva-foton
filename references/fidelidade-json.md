# Prompt white label: fotografia de produto para JSON de fidelidade

Referência adaptada do protocolo de evidência algorítmica visual do EVA Fóton, versão 1.1 de 2 de dezembro de 2026. Aplicável a qualquer produto, categoria, marca ou variante.

A análise depende de acesso visual às fotos. SHA-256 e dimensões só podem ser preenchidos quando medidos. No modo documental sem bytes acessíveis, use null e registre a limitação; não declare o arquivo validado. Base64 é opcional neste fluxo e não substitui a referência original anexada.

Este comando transforma fotos originais, inclusive de celular, em registros verificáveis para geração fiel de imagens. O JSON deve registrar as características particulares do produto, não somente uma descrição genérica de sua categoria.

Não fixar no comando universal uma quantidade de apoios, botões, dobradiças ou peças. Extrair os valores confirmados das fontes de cada produto e de cada conjunto.

## Comando reutilizável

```text
TAREFA: ANALISAR FOTOGRAFIAS ORIGINAIS E GERAR JSONS DE FIDELIDADE DO PRODUTO

ENTRADAS
Identificador do produto: {PRODUTO_ID}
Fotografias originais: {FOTOS_ORIGINAIS}
Artes oficiais opcionais: {ARTES_OFICIAIS}
Informacoes expressamente confirmadas pelo usuario: {CONFIRMACOES}
Destino local dos JSONs: {DIRETORIO_SAIDA}

OBJETIVO
Criar um JSON por fotografia, com correspondencia inequívoca ao arquivo
original. Registrar as caracteristicas individuais e verificaveis do produto
para que uma geracao posterior reproduza suas pecas, proporcoes, interfaces,
logotipo, iconografia, inscricoes e acabamento sem simplificar seu design.

1. LEITURA E RASTREABILIDADE
Leia cada fotografia inteira e examine detalhes ampliados quando necessario.
Leia os dados pertinentes das outras fontes fornecidas. Preserve os originais. Registre ID, nome, caminho relativo, dimensoes
em pixels, formato, tamanho em bytes e SHA-256. Quando o JSON for autocontido,
inclua o arquivo original em Base64 e valide que sua decodificacao recupera
exatamente os mesmos bytes e hash. Nao altere nem recomprima a fonte.

2. PRECEDENCIA DAS FONTES
As fotografias originais sao a fonte da verdade para a estrutura observavel:
geometria, quantidades, posicoes, proporcoes, secoes, encaixes e articulacoes.
Tambem controlam cores, texturas, acabamento, inscricoes, logotipo e iconografia,
complementadas por artes oficiais quando disponiveis. Registre a foto que
sustenta cada caracteristica. Nunca use uma imagem gerada como fonte da verdade.
Quando um componente visivel em uma foto (por exemplo, grade interna vista atraves
do vidro ou puxador/pegador da porta) tiver sua geometria ou detalhe construtivo
(como dobras de encaixe nas bordas da grade, perfil retangular vs. cilindrico do
pegador, espacadores, apoios ou fixacoes) confirmado com clareza em outra fotografia
original do mesmo SKU, os JSONs do mesmo SKU devem **permutar essas caracteristicas
entre si** antes da geracao: propague esse detalhe em `invariantes_herdados_do_sku`
e nos `caracteristicas_criticas` de todas as fotos do SKU onde esse componente apareca,
citando ambas as fotos em `fonte`. Nao invente partes nao observaveis em nenhuma fonte.
Se nao houver evidencia suficiente em nenhuma fonte, use null e registre
a limitacao. Nao transforme ausencia de evidencia em uma caracteristica.

3. INVENTARIO POR PECA E POR CONJUNTO
Identifique o produto, seus conjuntos, cada instancia visivel e suas pecas.
Atribua IDs estaveis e relacoes pai-filho quando a correspondencia for clara.
Para componentes repetidos, registre SEPARADAMENTE:
- quantidade total confirmada no produto;
- quantidade confirmada por conjunto ou instancia;
- quantidade visivel completa nesta foto;
- quantidade visivel parcialmente;
- quantidade oculta, somente quando confirmada por outra fonte;
- fonte de cada quantidade e se a contagem e verificavel nesta foto.
Nao use apenas uma quantidade agregada que esconda erros em um conjunto.
Identifique TODAS as instancias verificaveis na mesma foto. Registre os
elementos constituintes de cada peca ou conjunto e suas quantidades, nao
somente o numero de conjuntos. Mantenha diferencas reais documentadas entre
eles. Nao substitua a contagem por instancia por uma media ou soma global.
Nao conte reflexos, sombras, aneis de ligacao ou pecas fundidas como unidades.
Nao classifique como ausente uma peca apenas ocluida. Nao confirme uma contagem
se a imagem nao permitir distinguir as unidades e nao existir outra fonte.

4. CARACTERISTICAS ESPECIFICAS
Para cada peca ou conjunto observado, registrar o que for verificavel:
- forma, contorno, planos, linearidade, curvaturas e raios aparentes;
- proporcoes relativas, espessuras, secoes, recortes, furos e ranhuras;
- posicao no produto e em relacao a outras pecas, alinhamento, espacamento
  e orientacao;
- pontos de contato, apoios, conexoes, fixacoes e continuidade entre pecas;
- estado aberto ou fechado, articulacao e posicao visiveis;
- cor observada, brilho, textura, reflexos e acabamento;
- superficie onde a textura ocorre, granulacao, rugosidade aparente, relevos,
  escovado e sua direcao, padroes e sua escala relativa quando verificaveis;
- diferencas relevantes entre pecas semelhantes.
Registre essas observacoes em superficies_e_texturas, associadas a IDs de
superficies ou componentes, fontes e limitacoes. Diferencie textura fisica
de reflexo, sombra e ruido da captura. A geracao deve reconstruir essas
texturas preservando suas caracteristicas, sem alisar, inventar padroes
ou trocar acabamentos por conveniencia estetica.
Esses atributos sao criterios de observacao, nao uma lista de pecas que todo
produto necessariamente possui. Nao invente um componente para preencher
o esquema. Nao atribua funcao tecnica ou material industrial sem evidencia.
Medidas fisicas e unidades so podem ser preenchidas quando explicitamente
documentadas nas fontes fornecidas; registre a origem de cada valor. Proporcoes visuais nao sao medidas
calibradas. Nao estime numericamente lente, distancia, azimute ou dimensoes
reais apenas pela aparencia da foto.

5. PAINEIS, CONTROLES E IDENTIDADE
Mapeie paineis, botoes, manipulos, interfaces, logotipos, textos e iconografia
quando existirem. Relacione cada elemento a peca ou superficie onde aparece.
Registre a frente funcional do produto e o lado destinado a quem opera os
comandos, se confirmados pelas fotos ou manual. Nao confunda o lado da
camera com o lado do operador. Em cenas futuras, os comandos devem ficar
voltados para a pessoa que os usa, nunca na lateral ou no lado oposto.
Registre posicao relativa e ancoras verificaveis; nao invente coordenadas.
Transcreva literalmente o texto legivel, incluindo numeros, unidades,
acentuacao e ordem de escalas. Indique se esta completo, parcial ou ilegivel.
Nao complete um texto cortado sem outra fonte identificada.
Descreva a forma de simbolos, quantidade de pontas, orientacao, contorno,
preenchimento e cor quando visiveis. Nao substitua um simbolo parecido por
outro. Nao deduza a familia tipografica de um logotipo sem identificacao.
Inscricoes e artes pertencem a superficies especificas; registre essa relacao.
Em grafismos_originais, registre tambem os elementos constituintes e a
quantidade confirmada de simbolos, tracos, ondas, marcas de escala e
repeticoes, com forma, disposicao, superficie, fonte e limitacoes. Separe
quantidade total confirmada e quantidade visivel na foto. Nao complete
grafismos parcialmente cortados por analogia com outra peca.

6. CRITERIOS OBRIGATORIOS PARA A GERACAO POSTERIOR
Crie o campo caracteristicas_criticas com as caracteristicas confirmadas que
NAO PODEM ser alteradas: contagens por conjunto, desenho de pecas, secoes,
posicoes, alinhamentos, recortes, articulacoes, textos, iconografia e acabamento.
Inclua texturas de superficies e quantidades de elementos de pecas e grafismos
originais como criterios obrigatorios, identificados por superficie e instancia.
Para cada criterio, registrar:
  id, atributo, valor_esperado, escopo_componente_ou_conjunto,
  unidade_ou_base_da_contagem, fonte, verificavel_nesta_foto,
  condicao_de_reprovacao e observacoes.
Um valor confirmado e especifico deve virar requisito explicito, nao sugestao.
Na etapa de geracao, quantidade divergente, desenho simplificado, pecas
ausentes, duplicadas, fundidas ou desconectadas, logotipo ou texto alterado
e simbolo substituido exigem reprovacao do criterio correspondente.
Uma contagem ambigua em conjunto completo nao pode ser aprovada.
Conjuntos confirmados iguais devem manter as quantidades em TODAS as
instancias na MESMA imagem. Um conjunto correto nao aprova outro divergente,
e uma soma global correta nao compensa falta ou excesso numa instancia.
Textura confirmada apagada, inventada ou substituida e grafismo simplificado,
duplicado ou incompleto tambem exigem reprovacao do criterio correspondente.
Detalhes ocultos ou nao verificaveis devem manter essa condicao; nao simule
uma confirmacao apenas para liberar a imagem.

7. LIMITACOES E DIVERGENCIAS
Separe caracteristicas do produto de reflexos de celular, fotografo,
luminarias, objetos do ambiente, sujeira ou etiquetas externas.
Registre o que estiver cortado, desfocado, ocluido, distorcido pela captura
ou com leitura incerta. Diferencie perspectiva de deformidade fisica.
Se houver conflito de variante ou revisao entre fontes, registre-o sem
fundir produtos diferentes e sem escolher silenciosamente uma caracteristica.

8. SAIDA E CONFERENCIA DO JSON
Produza JSON valido em UTF-8, sem comentarios e sem caracteres corrompidos.
Valide sintaxe, correspondencia com a foto, hashes e Base64 quando existente.
Revise novamente inventario, contagens por conjunto, textos, simbolos e
caracteristicas_criticas contra as fontes originais. Um JSON gramaticalmente
valido pode conter observacoes erradas: nao confunda as duas validacoes.
Revise texturas por superficie, elementos dos grafismos e todas as instancias
verificaveis, com fonte e quantidade esperada especificas para cada uma.
Execute entao o funil obrigatorio antes de qualquer geracao:
1. Mescle todos os `original_NNN.json` em um **JSON global único** (`sys/RUN/verdade_produto.json`)
   reunindo os parametros comuns reais do produto **sem redundancia** e definindo o que e
   visivel ou oculto por estado/vista.
2. Confronte os descritivos individuais com o global (`sys/RUN/auditoria_descritivos.json`)
   para resolver omissoes por angulo/oclusao e eliminar contradicoes factuais (posicionamento
   real de logotipo conforme estado aberto/fechado, design real de manipulos/botoes, ponteiros,
   escalas horarias e encaixes).
3. Corrija eventuais erros e consolide cada `original_NNN.json` separadamente (mantendo nele
   apenas os detalhes especificos daquela foto/vista, sem duplicar o global), liberando a
   geracao somente com `descritivos_conformes=true`.
4. Na geracao e na auditoria visual, considere sempre o par **descritivo individual + global**.
Nao sobrescreva uma versao anterior; versione as correcoes para auditoria.

CONTRATO COM A ETAPA DE GERACAO
Cruze o JSON revisado com a tecnica fotografica escolhida. Mantenha cada
caracteristica_critica como invariante nos prompts e na conferencia visual.
Reconstrua preservando as texturas, as quantidades e o desenho dos elementos
de cada peca e grafismo original. Confira todas as instancias na mesma imagem
e repita a conferencia completa depois de cada refacao, para detectar regressao.
Confira a imagem inteira e os detalhes contra as fotografias originais,
respeitando as limitacoes de visibilidade de cada fonte.
Reprove aberracoes e disformidades. Execute no maximo tres refacoes por imagem,
alem da geracao inicial, sempre preservando todas as versoes erradas,
prompts, fontes e relatorios. No limite, registre a rejeicao ou pendencia;
nao aprove um resultado ainda divergente e nao reinicie a contagem.
```

## Estrutura mínima do JSON

O exemplo abaixo é um esquema de preenchimento, não uma descrição de um produto. Campos desconhecidos ficam nulos; listas recebem somente elementos efetivamente identificados.

```json
{
  "versao_esquema": "3.0",
  "produto_id": "PRODUTO_ID",
  "foto_id": "FOTO_ID",
  "arquivo_original": {
    "nome": null,
    "caminho_relativo": null,
    "sha256": null,
    "largura_px": null,
    "altura_px": null
  },
  "imagem_base64": null,
  "vista": {
    "descricao": null,
    "estado_produto": null,
    "fonte_estrutural_desta_vista": "fotografia_original",
    "limitacoes": []
  },
  "orientacao_de_uso": {
    "frente_funcional": null,
    "lado_do_operador": null,
    "posicao_dos_comandos": null,
    "fonte": [],
    "limitacoes": []
  },
  "componentes": [],
  "conjuntos_repetidos": [
    {
      "id": "CONJUNTO_ID",
      "quantidade_conjuntos_confirmada": null,
      "quantidade_pecas_por_conjunto_confirmada": null,
      "fonte_da_contagem": null,
      "instancias": []
    }
  ],
  "inscricoes_e_iconografia": [],
  "superficies_e_texturas": [],
  "grafismos_originais": [],
  "invariantes_herdados_do_sku": [],
  "caracteristicas_criticas": [
    {
      "id": "CRITERIO_ID",
      "atributo": null,
      "valor_esperado": null,
      "escopo_componente_ou_conjunto": [],
      "unidade_ou_base_da_contagem": null,
      "fonte": [],
      "verificavel_nesta_foto": null,
      "condicao_de_reprovacao": null,
      "observacoes": null
    }
  ],
  "divergencias_entre_fontes": [],
  "limitacoes": [],
  "conferencia": {
    "sintaxe_validada": false,
    "arquivo_original_validado": false,
    "contagens_revisadas": false,
    "todas_instancias_revisadas": false,
    "texturas_revisadas": false,
    "grafismos_revisados": false,
    "textos_e_simbolos_revisados": false,
    "caracteristicas_criticas_revisadas": false
  }
}
```
