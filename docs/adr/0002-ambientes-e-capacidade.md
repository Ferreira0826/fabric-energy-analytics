# ADR 0002 — Ambientes Dev/Prod e adaptação à capacidade de trial (FTL4)

- **Status:** Aceito
- **Data:** 2026-12-01

## Contexto
A capacidade de avaliação disponível no tenant é **FTL4** (4 CU), sem elegibilidade
para redimensionar para F64, sem fila de jobs Spark e com validade de 60 dias
(até ~29/01/2027). Há uma única capacidade disponível.

## Decisões
1. **Dois workspaces** (`ws-energy-dev`, `ws-energy-prod`) na mesma capacidade,
   agrupados no domínio `Energia`.
2. **Dev conectado ao Git** (branch `dev`, pasta `fabric/`); **Prod recebe itens apenas
   via Deployment Pipeline** (`dp_energy`, 2 estágios), sem conexão Git.
3. **Pool Spark personalizado** `pool_small` (nós Small, 1–3) como padrão, com alta
   simultaneidade habilitada, timeout de sessão de 20 min, tempo máximo de job de 2 h
   e personalização de computação por item desabilitada.
4. **Notebooks executados em sequência** na orquestração.
5. **Eventhouse criado somente quando o streaming for implementado**, para não
   consumir capacidade ociosa.

## Consequências
- (+) Separação lógica de ambientes, papéis e ciclo de vida.
- (+) Consumo de capacidade previsível no F4.
- (−) **Isolamento apenas lógico:** Dev e Prod disputam a mesma capacidade
  (*noisy neighbor*). Em produção: capacidades separadas por ambiente.
- (−) Sem estágio de Teste. Em produção: Dev → Test → Prod.
- (−) Pool personalizado inicia em minutos (o starter pool inicia em segundos).
- (−) Dados limitados a um recorte (2–3 anos, subconjunto de usinas) para caber no F4.