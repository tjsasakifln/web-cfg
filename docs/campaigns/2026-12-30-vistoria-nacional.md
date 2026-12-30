# Vistoria presencial em todo o Brasil (hotfix de 30/12/2026)

- **Decisão:** EXECUTE_NOW, `FD-20261230-ATUACAO-NACIONAL`. Fundador: "a atuação da empresa é nacional, para todos os serviços".
- **O que muda:** saem as frases que limitavam a vistoria à Grande Florianópolis ou ao litoral catarinense, inclusive na descrição de busca da home e no `areaServed` da inspeção. Substitui o recorte de `FD-20261129-REFORMA-CAPACIDADE`.
- **O que fica:** agendamento, data, deslocamento e responsável técnico informados na proposta. A confirmação de registro ou visto e ART antes do aceite técnico segue como rotina interna (AGENTS.md).
- **Fora do escopo:** a regra de custo de deslocamento da capacitação presencial (`page-contract-complementares.v1.json`), que trata de cobrança e não limita atendimento.
- **Trabalho do visitante e hipótese:** quem está fora de Santa Catarina deixa de descartar a CONFENGE ao ler a página. Alavancas: receita e confiança. Tempo até evidência: 28 dias, pelos pedidos por estado.
- **Dados e analytics:** sem mudança de contrato de dados, formulário ou evento.
- **Trava:** `tests/services/test_national_coverage.py`.
- **ADR:** nenhum afetado.
- **Rollback:** reverter o commit do hotfix.
