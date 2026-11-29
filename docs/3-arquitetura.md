# 3. Arquitetura

## Plano macro

O sistema é um monolito executado em um único processo, com módulos por responsabilidade, conforme [ADR 0001](../adrs/0001-monolito.md). Abreu (2026, seções 6.5–6.7, p. 50–51) aponta equipes pequenas e consistência imediata como razões para manter uma unidade de implantação. O RotaCerta precisa confirmar o pedido e baixar o estoque na mesma transação. A solução seria menos indicada se os módulos precisassem de escala ou disponibilidade distintas. O custo é compartilhar implantação e falhas, além de manter os contratos internos.

No sentido estrito do capítulo 6, faltam fronteiras de negócio verificadas automaticamente; a implementação atual está mais próxima de um monolito em camadas (capítulo 5), organizado internamente por portas e adaptadores.

Alternativas descartadas:

- Microsserviços (Abreu, 2026, capítulo 9): exigiriam comunicação entre processos e tratamento de falhas distribuídas para um fluxo que precisa de consistência local.
- Serverless (Abreu, 2026, capítulo 12): simplificaria a manutenção de servidores, mas exigiria serviços externos para persistência compartilhada e implantação, sem benefício demonstrado neste escopo.

## Plano interno

Organização inspirada em portas e adaptadores. O domínio define entidades e contratos; Checkout coordena o caso de uso; SQLiteStore implementa a persistência. A CLI instancia as dependências. Eventos e fretes são módulos separados. A escolha segue o capítulo 7 de Abreu (2026): as regras do pedido têm vida própria em relação à CLI e ao SQLite, ao custo de contratos e mapeamentos explícitos (seções 7.5–7.7). Os ADRs seguem os campos definidos na seção 4.2; os diagramas abaixo seguem o modelo C4 da seção 3.5.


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

[rotacerta/__main__.py — linhas 46 a 51](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/__main__.py#L46-L51)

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
