# 5. Clean Code

## Nomes e funções

`quantity`, `distance_km` e `price_cents` informam significado e unidade. Request concentra os dados de entrada, evitando vários parâmetros soltos; Order.create concentra o cálculo comum.

[rotacerta/domain.py — linhas 37 a 44](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/domain.py#L37-L44)

```python
def create(cls, product: Product, request: Request, freight: int):
    return cls(
        uuid4().hex,
        product.sku,
        request.quantity,
        freight,
        product.price_cents * request.quantity + freight,
    )
```

## Duplicação e coesão

As estratégias calculam apenas o frete; o total do pedido é calculado uma vez em Order.create. A função place tem uma responsabilidade e recebe contratos pequenos. Isso evita os riscos de Long Parameter List e Duplicate Code identificados no catálogo de code smells. Não houve refatoração histórica comprovada.

[rotacerta/service.py — linhas 11 a 18](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/service.py#L11-L18)

```python
def place(self, request: Request, freight: Freight) -> Order:
    product = self.products.get(request.sku)
    if request.quantity > product.stock:
        raise OrderError("Estoque insuficiente.")
    order = Order.create(product, request, freight.quote(request))
    self.orders.confirm(order)
    self.events.publish(order)
    return order
```

## Comentários e erros

O comentário na atualização de estoque explica por que a condição é repetida no SQL: outra venda pode ocorrer entre leitura e confirmação. Erros de domínio são explícitos.

[rotacerta/storage.py — linhas 39 a 45](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/storage.py#L39-L45)

```python
# A condição também protege contra vendas concorrentes.
result = self.connection.execute(
    "UPDATE products SET stock = stock - ? WHERE sku = ? AND stock >= ?",
    (order.quantity, order.sku, order.quantity),
)
if result.rowcount != 1:
    raise OrderError("Estoque insuficiente.")
```

A interface captura erros de negócio e banco e retorna código de saída 1.

[rotacerta/__main__.py — linhas 61 a 63](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/__main__.py#L61-L63)

```python
except (OrderError, sqlite3.Error) as exc:
    print(f"Erro: {exc}")
    return 1
```

## Linter e testes

O [pyproject.toml](../pyproject.toml) configura Ruff: E4/E7/E9 (erros de estilo/sintaxe), F (Pyflakes), I (ordenação de imports) e B (Bugbear).

```bash
ruff check .
ruff format --check .
python -m unittest discover -v
```

Os testes cobrem tarifa, total, estoque, produto inexistente, entrada inválida, notificação e rollback. O [workflow](../.github/workflows/ci.yml) repete as verificações em PRs e no main. A [execução do CI](https://github.com/luiz67899/Rota-Certa/actions/runs/46305856185) passou no PR de implementação.
