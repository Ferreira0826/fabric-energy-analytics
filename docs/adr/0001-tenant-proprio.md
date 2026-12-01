# ADR 0001 — Tenant próprio do Microsoft Entra para o ambiente Fabric

- **Status:** Aceito
- **Data:** 2026-12-01

## Contexto
O Microsoft Fabric exige uma conta organizacional (Entra ID). Contas pessoais
(Hotmail/Gmail) não são aceitas (erro AADSTS500200). Usar o tenant do empregador
ou da faculdade deixaria o trial e as configurações administrativas sob controle
de terceiros, além de misturar projeto pessoal com ambiente institucional.

## Decisão
Usar o tenant próprio associado à conta Azure pessoal ("Diretório Padrão"),
com um usuário nativo `fabric.admin@<tenant>.onmicrosoft.com`.
Região home: **Brazil South**.

## Consequências
- (+) Controle total de tenant settings (trial, Git Integration, Admin portal).
- (+) Possibilidade de criar usuários de teste para demonstrar permissões e RLS.
- (+) Projeto independente de vínculo empregatício ou acadêmico.
- (−) **Simplificação de laboratório:** um único usuário com papel de
  Administrador Global. Em produção: conta de admin separada da conta de uso
  diário, com privilégio mínimo (ex.: Fabric Administrator), PIM e acesso condicional.
- (−) Região fixa: mover workspaces para outra região exigiria recriar os itens.