# Evidências — Etapa 1 (Setup, ambiente e governança)

Prints capturados durante a implementação em 01/12/2026. E-mails foram ocultados.
Os prints marcados como **troubleshooting** registram problemas reais encontrados e resolvidos
(material para a seção "Desafios técnicos" do TCC e para entrevistas).

| # | Tarefa | Print | O que comprova |
|---|---|---|---|
| 01 | 1.1 | [Região home](01_1.1_regiao-home-brazil-south.png) | Tenant com região principal Brazil South (São Paulo) |
| 02 | 1.1 | [Perfil no Fabric](02_1.1_perfil-fabric-licenca-gratuita.png) | Usuário nativo `fabric.admin` com licença gratuita, trial disponível e ainda não iniciado |
| 03 | 1.1 | [Erro AADSTS500200](03_1.1_troubleshooting-AADSTS500200-conta-pessoal.png) | **Troubleshooting:** conta pessoal da Microsoft rejeitada; motivo para usar usuário organizacional (ADR 0001) |
| 04 | 1.1 | [Erro no registro do MFA](04_1.1_troubleshooting-mfa-badrequest.png) | **Troubleshooting:** `BadRequest` no assistente de MFA, resolvido refazendo o registro em sessão limpa |
| 05 | 1.2 | [Secret Protection](05_1.2_github-secret-protection.png) | Secret Protection e Push protection habilitados no repositório |
| 06 | 1.2 | [Primeiro push](06_1.2_primeiro-push-main.png) | Estrutura inicial publicada na `main` |
| 07 | 1.4 | [Capacidade de trial](07_1.4_capacidade-trial-ftl4-brazil-south.png) | Trial ativo, 4 CU, Brazil South, 59 dias restantes |
| 08 | 1.4 | [Detalhes da capacidade](08_1.4_capacidade-detalhes-sku-ftl4.png) | SKU **FTL4**, sem opção de redimensionar para F64 (ADR 0002) |
| 09 | 1.5 | [Pool Spark](09_1.5_spark-pool-small-padrao.png) | `pool_small` (Small, 1–3 nós) como pool padrão do workspace |
| 10 | 1.5 | [Configurações de jobs](10_1.5_spark-jobs-timeout-sessao.png) | Timeout de sessão de 20 min; reserva máxima de núcleos desativada |
| 11 | 1.6 | [Itens do Dev](11_1.6_itens-ws-energy-dev.png) | `lh_bronze`, `lh_silver` (com SQL analytics endpoints) e `wh_gold` |
| 12 | 1.7 | [Configuração de locatário do GitHub](12_1.7_troubleshooting-tenant-setting-github-desabilitado.png) | **Troubleshooting:** sincronização com GitHub vinha desabilitada no tenant; habilitada para liberar a Git Integration |
| 13 | 1.7 | [Controle do código-fonte](13_1.7_controle-codigo-fonte-dev-fabric.png) | Workspace Dev conectado à branch `dev`, pasta `fabric/` |
| 14 | 1.7 | [Commit do Fabric](14_1.7_commit-do-fabric-no-github.png) | Commit automático dos 3 itens; arquivo `.platform` com `logicalId` |
| 15 | 1.8 | [Comparação antes do deploy](15_1.8_comparacao-antes-do-deploy.png) | Itens "Somente na fonte" antes da primeira promoção |
| 16 | 1.8 | [Deploy com sucesso](16_1.8_deploy-dev-para-prod-sucesso.png) | `dp_energy`: implantação Dev → Prod bem-sucedida |
| 17 | 1.9 | [Grupo de segurança](17_1.9_grupo-sg-energy-analysts.png) | `sg-energy-analysts` com o usuário de teste como membro |
| 18 | 1.9 | [Visão do analista](18_1.9_visao-analista-somente-prod-visualizador.png) | `analista.teste` vê só o Prod, como Visualizador, sem "+ Novo item" |

## Pendentes (capturar e adicionar)
- Domínio `Energia` com os dois workspaces atribuídos (1.5)
- Gerenciar acesso do `ws-energy-dev` e do `ws-energy-prod` (1.9)
- Página da release `v0.1` no GitHub (1.9)
