# Segurança e governança

## Identidades
| Identidade | Tipo | Uso |
|---|---|---|
| `fabric.admin` | Usuário nativo, Administrador Global | Administração do tenant e do Fabric (simplificação de laboratório — ver ADR 0001) |
| `engenheiro.teste` | Usuário de teste, sem função | Simula engenheiro de dados |
| `analista.teste` | Usuário de teste, sem função | Simula analista/consumidor |

## Matriz de acesso (papéis atribuídos a GRUPOS, nunca a pessoas)
| Grupo (Entra ID) | `ws-energy-dev` | `ws-energy-prod` |
|---|---|---|
| `sg-energy-engineers` | Colaborador | Visualizador |
| `sg-energy-analysts` | — | Visualizador |

Princípios aplicados:
- **Menor privilégio:** cada grupo recebe o papel mínimo necessário.
- **Separação de funções:** ninguém edita Prod manualmente; mudanças chegam apenas via Deployment Pipeline (`dp_energy`), operado pelo administrador.
- **Gestão centralizada:** entrada/saída de pessoas é feita no grupo do Entra, não em cada workspace.

## Política de credenciais
| Segredo | Onde fica | Nunca |
|---|---|---|
| Token GitHub (Git Integration) | Conexão do Fabric (`github-ferreira0826`); token fine-grained, só este repositório, `Contents: RW`, expira em 90 dias | Em arquivo, chat ou repositório |
| Connection string do Eventstream | `.env` local (bloqueado pelo `.gitignore`) | Em notebook, commit ou print |
| Senhas de usuários | Gerenciador de senhas pessoal | Em texto plano |

Controles automáticos no GitHub: **Secret Protection** e **Push protection** habilitados.

**Fontes de dados:** ONS Dados Abertos não exige autenticação — o pipeline batch não armazena credencial.

### Resposta a vazamento
1. Revogar imediatamente o segredo na origem (GitHub / Fabric).
2. Gerar novo segredo e atualizar a conexão.
3. Remover do histórico do Git não basta: o segredo deve ser considerado comprometido.

## Configurações de tenant relevantes
| Configuração | Estado | Motivo |
|---|---|---|
| Sincronização com repositórios GitHub | Habilitada (toda a organização) | Git Integration. Em produção: restringir a um grupo de segurança |
| Exportação Git para outras geografias | Desabilitada | Residência de dados; não se aplica ao GitHub — apenas metadados e código saem da região, nunca dados |

## Governança
- **Domínio:** `Energia` agrupa `ws-energy-dev` e `ws-energy-prod`.
- **Linhagem:** acompanhada pela exibição de linhagem do workspace e pelo catálogo do OneLake.
- **Endosso:** itens da camada Gold e o modelo semântico serão marcados como *Promovidos* após validação (Etapa 4/5).
- **Rótulos de confidencialidade:** dependem do Microsoft Purview Information Protection, não disponível neste tenant de laboratório. Os dados do projeto são públicos (ONS, CC-BY) ou sintéticos.

## Simplificações de laboratório (o que mudaria em produção)
- Conta de administrador separada da conta de uso diário; PIM para elevação temporária de privilégio.
- Acesso condicional no lugar dos *Security defaults*.
- Service principal ou identidade de workspace para automações, em vez de token pessoal.
- Segredos centralizados em Azure Key Vault.