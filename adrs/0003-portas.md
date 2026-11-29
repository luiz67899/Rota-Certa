# ADR 0003 — Portas para persistência

**Status:** proposto; implementação disponível no PR #1.

## Contexto
O caso de uso não deve depender de SQL.

## Decisão
Definir contratos de leitura e escrita em domain.py.

## Alternativas consideradas
Acesso direto ao SQLite: acoplamento. ORM: dependência adicional sem necessidade.

## Consequências
- Positiva: Testabilidade e substituição da persistência.
- Negativa: Mais interfaces e composição.

## Implementação
PR de implementação: [#1](https://github.com/luiz67899/Rota-Certa/pull/1).

[rotacerta/domain.py — linhas 51 a 56](https://github.com/luiz67899/Rota-Certa/blob/77e023cb4cbfbb90f23d516ef2161f74160cbf77/rotacerta/domain.py#L51-L56)

```python
class ProductReader(Protocol):
    def get(self, sku: str) -> Product: ...


class OrderWriter(Protocol):
    def confirm(self, order: Order) -> None: ...
```
