"""Editorial release cohorts.

This module intentionally contains no renderer, registry or CLI imports.  It
keeps the release-policy constants available without creating an import cycle
between the approval CLI, the truth audit and the registry state machine.
"""

from __future__ import annotations


# The only URLs that may be made indexable by this release policy.
FIRST_COHORT_IDS = (
    "guia-checklist-aditivo",
    "lei-item-novo-desconto",
)
FIRST_COHORT_SET = frozenset(FIRST_COHORT_IDS)

# Reviewed pages that stay noindex for a future, separately approved release.
# DEC-B2G-20261129 (founder, item 6 "redirecionar"): five duplicates left this
# backlog and became 301 migrations to the indexable owner of the same query.
WAVE1_IDS = frozenset(
    {
        "guia-checklist-aditivo",
        "lei-art124-alteracao-obra",
        "lei-atraso-administracao",
        "lei-item-novo-desconto",
        "lei-parcela-incontroversa",
    }
)
MIGRATED_IDS = frozenset(
    {
        "lei-limite-25-50",
        "guia-docs-reequilibrio",
        "guia-glosa",
        "guia-notificacao-atraso",
        "lei-reequilibrio-reajuste",
        "lei-servico-sem-aditivo",
    }
)
REJECTED_IDS = frozenset({"jur-sumula-260-art"})
