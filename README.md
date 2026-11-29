# RotaCerta

Sistema de pedidos para pequenas lojas com controle de estoque e cálculo de frete. Os valores são representados em centavos e as tarifas são ilustrativas.

## Integrantes

Preencher com os nomes e RAs do grupo.

## Executar

Requer Python 3.11 ou superior. Na raiz:

```bash
python -m rotacerta init
python -m rotacerta stock CX01
python -m rotacerta order CX01 2 10 standard
python -m rotacerta orders
```

O pedido do exemplo custa R$ 60,50 (R$ 50,00 dos produtos e R$ 10,50 de frete). As opções são `standard`, `express` e `pickup`. O arquivo SQLite é criado automaticamente; use `--db arquivo.db` antes do comando para escolher outro banco.

## Qualidade

```bash
python -m pip install -r requirements-dev.txt
ruff check .
ruff format --check .
python -m unittest discover -v
```

## Documentação

- [Contexto](docs/1-contexto.md)
- [Qualidade](docs/2-qualidade.md)
- [Arquitetura](docs/3-arquitetura.md)
- [SOLID](docs/4-solid.md)
- [Clean Code](docs/5-clean-code.md)
- [GoF](docs/6-gof.md)
- [Padrão transversal](docs/7-transversal.md)
- [Conclusão e referências](docs/8-conclusao.md)
- [ADRs](adrs/)
- [Diagramas](diagrams/)

## Antes da entrega

Veja [orientações de publicação](PUBLICACAO.md).
