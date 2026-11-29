# ADR 0005 — Estratégias de frete

**Status:** proposto; implementação disponível no PR #1.

## Contexto
Entrega padrão, expressa e retirada têm regras diferentes.

## Decisão
Definir contrato Freight e implementar cada modalidade separadamente.

## Alternativas consideradas
Condicional único: cresceria com novas modalidades. Tabela fixa: não comporta algoritmos distintos.

## Consequências
- Positiva: Mudança de tarifa isolada.
- Negativa: Mais classes e registro na CLI.

## Implementação
PR de implementação: [#1](https://github.com/luiz67899/Rota-Certa/pull/1).

[rotacerta/freight.py — linhas 4 a 16](https://github.com/luiz67899/Rota-Certa/blob/77e023cb4cbfbb90f23d516ef2161f74160cbf77/rotacerta/freight.py#L4-L16)

```python
class StandardFreight:
    def quote(self, request: Request) -> int:
        return 800 + 15 * request.distance_km + 50 * request.quantity


class ExpressFreight:
    def quote(self, request: Request) -> int:
        return 1800 + 30 * request.distance_km + 100 * request.quantity


class PickupFreight:
    def quote(self, request: Request) -> int:
        return 0
```
