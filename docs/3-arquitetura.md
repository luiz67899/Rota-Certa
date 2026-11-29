# 3. Arquitetura

## Plano macro

Monolito modular executado em um único processo, conforme [ADR 0001](../adrs/0001-monolito.md). Adotar esse estilo faz sentido quando um grupo pequeno mantém fluxos relacionados e não precisa de implantação independente. Evitar quando módulos precisam escalar ou falhar isoladamente. O custo real é que a implantação e a disponibilidade são compartilhadas e as fronteiras dependem de disciplina no código.

Alternativas descartadas:

- Microsserviços: exigiriam comunicação entre processos e tratamento de falhas distribuídas para um fluxo que precisa de consistência local.
- Serverless: simplificaria a manutenção de servidores, mas exigiria serviços externos para persistência compartilhada e implantação, sem benefício demonstrado neste escopo.

## Plano interno

Organização inspirada em portas e adaptadores. O domínio define entidades e contratos; Checkout coordena o caso de uso; SQLiteStore implementa a persistência. A CLI instancia as dependências. Eventos e fretes são módulos separados.


```mermaid
flowchart TD
    CLI["Entrada: __main__.py"] --> APP["Aplicação: service.py"]
    CLI --> INF["Infraestrutura: storage.py"]
    CLI --> F["Tarifas: freight.py"]
    APP --> DOM["Domínio e portas: domain.py"]
    APP --> EVENTS["Eventos: events.py"]
    INF --> DOM
    F --> DOM
    EVENTS --> DOM
```

[Fonte](../diagrams/camadas.mmd)

### Composição

[rotacerta/__main__.py — linhas 46 a 51](https://github.com/luiz67899/Rota-Certa/blob/77e023cb4cbfbb90f23d516ef2161f74160cbf77/rotacerta/__main__.py#L46-L51)

```python
events = OrderEvents()
events.subscribe(AuditLog())
events.subscribe(DispatchNotice())
checkout = Checkout(store, store, events)
request = Request(args.sku, args.quantity, args.distance)
order = checkout.place(request, FREIGHTS[args.freight]())
```

## C4 — contexto

```mermaid
C4Context
    Person(operator, "Operador", "Funcionário da loja")
    System(system, "RotaCerta", "Confirma pedidos e controla estoque")
    Rel(operator, system, "Opera pedidos", "chamada")
```

[Fonte](../diagrams/contexto.mmd)

## C4 — contêineres

```mermaid
C4Container
    Person(operator, "Operador")
    System_Boundary(system, "RotaCerta") {
        Container(cli, "Aplicação CLI", "Python", "Casos de uso e regras")
        ContainerDb(db, "Banco local", "SQLite", "Produtos e pedidos")
    }
    Rel(operator, cli, "Executa comandos", "chamada")
    Rel(cli, db, "Lê e grava", "arquivo / SQL")
```

[Fonte](../diagrams/containers.mmd)

## C4 — componentes

```mermaid
C4Component
    Container_Boundary(app, "Aplicação CLI") {
        Component(cli, "CLI", "Python", "Entrada e composição")
        Component(service, "Checkout", "Python", "Confirmação")
        Component(domain, "Domínio e fretes", "Python", "Entidades e tarifas")
        Component(store, "SQLiteStore", "Python", "Persistência")
        Component(events, "OrderEvents", "Python", "Notificações")
    }
    ContainerDb(db, "Banco local", "SQLite")
    Rel(cli, service, "Solicita pedido", "chamada")
    Rel(service, domain, "Calcula total", "chamada")
    Rel(service, store, "Consulta e confirma", "chamada")
    Rel(service, events, "Publica pedido", "evento síncrono")
    Rel(store, db, "Executa SQL", "arquivo")
```

[Fonte](../diagrams/componentes.mmd)

## Sequência de confirmação

```mermaid
sequenceDiagram
    actor O as Operador
    participant C as CLI
    participant S as Checkout
    participant D as SQLiteStore
    participant E as OrderEvents
    O->>C: order CX01 2 10 standard
    C->>S: place(request, freight)
    S->>D: get(sku)
    D-->>S: Product
    alt Estoque suficiente
        S->>S: calcula frete e total
        S->>D: confirm(order)
        D->>D: UPDATE + INSERT em transação
        alt Gravação bem-sucedida
            D-->>S: commit
            S->>E: publish(order)
            E->>E: notifica assinantes
            S-->>C: Order
            C-->>O: pedido confirmado
        else Falha de gravação
            D-->>S: rollback e erro
            S-->>C: erro
            C-->>O: mensagem de erro
        end
    else Estoque insuficiente
        S-->>C: OrderError
        C-->>O: mensagem de erro
    end
```

[Fonte](../diagrams/sequencia.mmd)
