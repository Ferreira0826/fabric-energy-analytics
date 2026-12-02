# Fontes de dados

## Visão geral
| Dataset | Uso no projeto | Licença | Formato ingerido | Grão |
|---|---|---|---|---|
| Geração por Usina em Base Horária | Fato principal; base da detecção de anomalias | CC-BY | Parquet | usina × hora |
| Curva de Carga Horária | Alvo da previsão de carga | CC-BY | CSV | subsistema × hora |
| Telemetria de usinas | Streaming (Etapa 2B) | — | JSON (eventos) | **SIMULADO** |

Fonte: [ONS Dados Abertos](https://dados.ons.org.br/). Atribuição: Operador Nacional do Sistema Elétrico (ONS), licença Creative Commons Atribuição (CC-BY).

## Geração por Usina em Base Horária
- Página: https://dados.ons.org.br/dataset/geracao-usina-2
- URL: `https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/geracao_usina_2_ho/GERACAO_USINA-2_{AAAA}_{MM}.parquet`
- Arquivos: **mensais** a partir de 2022; anuais antes disso
- Dicionário: `.../geracao_usina_2_ho/DicionarioDados_GeracaoPorUsina.json`
- Tamanho observado: ~4,4 MB por mês (Parquet)

| Coluna | Descrição (ONS) |
|---|---|
| `din_instante` | Data/hora de referência (horário de Brasília) |
| `id_subsistema` | Subsistema da usina |
| `nom_subsistema` | Nome do subsistema |
| `id_estado` | UF da usina |
| `nom_estado` | Nome do estado |
| `cod_modalidadeoperacao` | Modalidade de operação da usina |
| `nom_tipousina` | Tipo da usina |
| `nom_tipocombustivel` | Tipo de combustível |
| `nom_usina` | Nome da usina |
| `id_ons` | Identificador ONS |
| `ceg` | Código Único do Empreendimento de Geração (ANEEL) |
| `val_geracao` | Geração de energia (MWmed) |

Chave natural candidata: `id_ons + din_instante` (a validar na Silver).

## Curva de Carga Horária
- Página: https://dados.ons.org.br/dataset/curva-carga
- URL: `https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/curva-carga-ho/CURVA_CARGA_{AAAA}.csv`
- Arquivos: **anuais**
- Dicionário: `.../curva-carga-ho/DicionarioDados_CurvaCarga.json`
- Tamanho observado: ~1,4 MB (2026, 11 meses, CSV)

| Coluna | Descrição (ONS) |
|---|---|
| `id_subsistema` | Código do subsistema (N, NE, S, SE) |
| `nom_subsistema` | Nome do subsistema |
| `din_instante` | Data/hora de referência (horário de Brasília) |
| `val_cargaenergiahomwmed` | Carga de energia (MWmed) |

Chave natural: `id_subsistema + din_instante`.

### Características do CSV (observadas)
- Delimitador `;`, cabeçalho na primeira linha, decimal com ponto
- Data/hora `yyyy-MM-dd HH:mm:ss`, sem fuso
- Ruído de ponto flutuante na serialização (ex.: `12887.229000000005`) → tratar como `DECIMAL(18,3)` na Silver

## Recorte e estratégia de carga
- **Recorte:** de 01/2024 até o mês corrente (adequado à capacidade FTL4; evita as transições de horário de verão, extinto em 2019)
- **Carga histórica:** cada arquivo do recorte é baixado uma vez
- **Carga incremental com janela deslizante:** a cada execução, o **mês corrente e os 2 anteriores** (geração) e o **ano corrente** (carga) são baixados novamente, porque o ONS informa que os dados *"podem ser atualizados após a publicação"* por processo de consistência
- **Idempotência:** cada arquivo é gravado sempre no mesmo caminho da Bronze (por competência), sobrescrevendo a versão anterior; reexecutar não duplica dados
- **Autenticação:** nenhuma (fonte pública)

## Fora do escopo inicial
- INMET (clima): candidato a feature da previsão de carga na Etapa 5, se houver tempo
- Constrained-off eólico/solar: candidato a evolução futura