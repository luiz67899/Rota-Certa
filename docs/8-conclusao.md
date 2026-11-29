# 8. Conclusão

A separação entre tarifas, confirmação e persistência permitiu testar o fluxo sem depender de serviços externos. Os testes locais demonstraram que uma falha ao inserir um pedido não deixa a baixa de estoque isolada.

O que ficou limitado: a notificação é síncrona e não tem reentrega; o sistema opera localmente, com uma linha de produto por pedido. Em uma próxima versão, seria útil suportar carrinho, cadastro de produtos e avisos persistentes. Ainda não há medição de desempenho ou validação em produção.

## Referências

- ABREU, Douglas Henrique Siqueira. **Estilos Arquiteturais de Software: guia de consulta**. 2026. 211 p. Material em PDF da disciplina 12452 — Sistemas de Informação, PUC-Campinas. URL pública não informada. Capítulos consultados: 2 (qualidade), 3 (C4), 4 (ADRs), 5–7 (monolitos e portas/adaptadores), 9 e 12 (alternativas) e 18 (observabilidade).
- Alexander Shvets. Refactoring Guru: [Design Patterns](https://refactoring.guru/pt-br/design-patterns), s.d.
- Alexander Shvets. Refactoring Guru: [Code Smells](https://refactoring.guru/pt-br/refactoring/smells), s.d.
- ISO/IEC. [ISO/IEC 25010:2023 — Product quality model](https://www.iso.org/standard/78176.html), 2023.
- Python Software Foundation. [sqlite3 — DB-API 2.0 interface for SQLite databases](https://docs.python.org/3/library/sqlite3.html), s.d.
