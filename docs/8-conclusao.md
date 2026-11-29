# 8. Conclusão

A separação entre tarifas, confirmação e persistência permitiu testar o fluxo sem depender de serviços externos. Os testes locais demonstraram que uma falha ao inserir um pedido não deixa a baixa de estoque isolada.

O que ficou limitado: a notificação é síncrona e não tem reentrega; o sistema opera localmente, com uma linha de produto por pedido. Em uma próxima versão, seria útil suportar carrinho, cadastro de produtos e avisos persistentes. Ainda não há medição de desempenho ou validação em produção.

## Referências

- Livro da disciplina: completar autor, título, ano e link com a edição indicada pelo professor (capítulos 2–4, estilos arquiteturais e 18).
- Alexander Shvets. Refactoring Guru: [Design Patterns](https://refactoring.guru/pt-br/design-patterns), s.d.
- Alexander Shvets. Refactoring Guru: [Code Smells](https://refactoring.guru/pt-br/refactoring/smells), s.d.
- ISO/IEC. [ISO/IEC 25010:2023 — Product quality model](https://www.iso.org/standard/78176.html), 2023.
- Python Software Foundation. [sqlite3 — DB-API 2.0 interface for SQLite databases](https://docs.python.org/3/library/sqlite3.html), s.d.
