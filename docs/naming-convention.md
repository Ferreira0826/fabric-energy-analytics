# Convenção de nomes

## Princípios
1. `snake_case`, sem acento, sem espaço, sem hífen (exceto em nomes de workspace).
2. Identificadores técnicos em **inglês**; documentação em **PT-BR**.
3. Prefixo indica o **tipo** do item; o restante indica **domínio e finalidade**.
4. O nome do item é **igual em Dev e Prod** (o ambiente está no workspace, não no item),
   para o Deployment Pipeline casar os itens entre estágios.

## Workspaces
| Ambiente | Nome |
|---|---|
| Desenvolvimento | `ws-energy-dev` |
| Produção | `ws-energy-prod` |

## Itens do Fabric
| Tipo | Prefixo | Exemplo |
|---|---|---|
| Lakehouse | `lh_` | `lh_bronze`, `lh_silver` |
| Warehouse | `wh_` | `wh_gold` |
| Eventhouse | `eh_` | `eh_telemetry` |
| KQL Database | `kqldb_` | `kqldb_telemetry` |
| KQL Queryset | `kqlqs_` | `kqlqs_telemetry_analysis` |
| Eventstream | `es_` | `es_plant_telemetry` |
| Data Pipeline | `pl_` | `pl_ingest_ons`, `pl_master` |
| Notebook | `nb_` | `nb_silver_generation`, `nb_ml_forecast` |
| Spark Environment | `env_` | `env_spark_default` |
| Variable Library | `vl_` | `vl_energy` |
| Semantic Model | `sm_` | `sm_energy` |
| Report | `rpt_` | `rpt_energy_operations` |
| Real-Time Dashboard | `rtd_` | `rtd_plant_monitoring` |
| Activator | `act_` | `act_plant_anomaly` |
| ML Experiment / Model | `exp_` / `mdl_` | `exp_load_forecast`, `mdl_load_forecast` |
| Deployment Pipeline | `dp_` | `dp_energy` |

## Tabelas
| Camada | Padrão | Exemplo |
|---|---|---|
| Bronze | `<fonte>_<entidade>` | `ons_generation_plant` |
| Silver | `<entidade>` | `generation_hourly`, `plant` |
| Silver (quarentena) | `<entidade>_quarantine` | `generation_hourly_quarantine` |
| Gold — dimensão | `dim_<entidade>` | `dim_plant`, `dim_date` |
| Gold — fato | `fct_<processo>_<grão>` | `fct_generation_hourly` |
| Gold — agregado | `agg_<processo>_<grão>` | `agg_generation_daily` |
| Controle / observabilidade | `ctl_` / `log_` / `dq_` | `ctl_ingestion`, `log_pipeline_run`, `dq_results` |

## Colunas
- Bronze preserva os nomes da fonte e adiciona colunas técnicas.
- Silver e Gold: `snake_case` em inglês, com sufixos semânticos:
  `_id` (chave natural), `_sk` (chave substituta), `_ts` (timestamp UTC),
  `_date`, `_mw` / `_mwh` (unidade), `is_` / `has_` (booleano).
- **Colunas técnicas** (prefixo `_`): `_ingest_ts`, `_source`, `_source_file`,
  `_batch_id`, `_record_hash`.

## Arquivos no repositório
- Scripts SQL: `sql/<camada>/<nnn>_<descricao>.sql` (ex.: `sql/gold/001_create_dim_plant.sql`)
- Consultas KQL: `kql/<nnn>_<descricao>.kql`
- ADRs: `docs/adr/<nnnn>-<titulo>.md`

## Branches e commits
- Branches: `main` (produção), `dev` (integração), `feature/<descricao-curta>`
- Commits: Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`)