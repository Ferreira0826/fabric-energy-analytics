# Fabric Energy Analytics

Projeto end-to-end de Engenharia de Dados no **Microsoft Fabric** aplicado ao setor elétrico brasileiro (dados abertos do ONS).

> 🚧 Em construção — Etapa 1 (Setup, ambiente e governança)

## Objetivos
- Arquitetura Medalhão (Bronze, Silver, Gold) em Lakehouse e Warehouse
- Ingestão batch (Data Factory) e streaming (Eventstream + Eventhouse)
- Previsão de carga/geração e detecção de anomalias com MLflow
- CI/CD com Git Integration e Deployment Pipelines
- Laboratório de estudo para a certificação **DP-700**

## Estrutura do repositório
| Pasta | Conteúdo |
|---|---|
| `fabric/` | Itens do Fabric sincronizados pela Git Integration |
| `src/` | Código Python executado fora do Fabric (simulador de eventos) |
| `sql/`, `kql/` | Scripts T-SQL e consultas KQL |
| `tests/` | Testes de dados |
| `docs/adr/` | Registro de decisões arquiteturais |

## Fontes de dados
- [ONS Dados Abertos](https://dados.ons.org.br/) — licença CC-BY
- Telemetria de usinas: **dados simulados**

## Status
| Etapa | Status |
|---|---|
| 1. Setup e governança | 🔄 Em andamento |
| 2. Ingestão e Bronze | ⏳ |
| 3. Silver | ⏳ |
| 4. Gold | ⏳ |
| 5. IA e Power BI | ⏳ |
| 6. Orquestração e DataOps | ⏳ |
| 7. Documentação | ⏳ |