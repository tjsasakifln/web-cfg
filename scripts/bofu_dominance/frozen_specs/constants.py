"""Os seis pilares de obras públicas usados pela navegação e pelos registros."""

from __future__ import annotations

PILLARS: tuple[dict[str, str], ...] = (
    {
        "slug": "aditivos-obras-publicas",
        "path": "/aditivos-obras-publicas/",
        "html_rel": "aditivos-obras-publicas/index.html",
        "family": "aditivos",
        "canonical_url": "https://confenge.com.br/aditivos-obras-publicas/",
    },
    {
        "slug": "medicoes-glosas-obras-publicas",
        "path": "/medicoes-glosas-obras-publicas/",
        "html_rel": "medicoes-glosas-obras-publicas/index.html",
        "family": "medicoes-pagamentos",
        "canonical_url": "https://confenge.com.br/medicoes-glosas-obras-publicas/",
    },
    {
        "slug": "reequilibrio-obras-publicas",
        "path": "/reequilibrio-obras-publicas/",
        "html_rel": "reequilibrio-obras-publicas/index.html",
        "family": "reequilibrio",
        "canonical_url": "https://confenge.com.br/reequilibrio-obras-publicas/",
    },
    {
        "slug": "auditoria-orcamento-licitacao",
        "path": "/auditoria-orcamento-licitacao/",
        "html_rel": "auditoria-orcamento-licitacao/index.html",
        "family": "orcamento-bdi",
        "canonical_url": "https://confenge.com.br/auditoria-orcamento-licitacao/",
    },
    {
        "slug": "diagnostico-b2g-360",
        "path": "/diagnostico-b2g-360/",
        "html_rel": "diagnostico-b2g-360/index.html",
        "family": "carteira-operacao",
        "canonical_url": "https://confenge.com.br/diagnostico-b2g-360/",
    },
    {
        "slug": "diagnostico-pre-licitacao",
        "path": "/diagnostico-pre-licitacao/",
        "html_rel": "diagnostico-pre-licitacao/index.html",
        "family": "edital-proposta",
        "canonical_url": "https://confenge.com.br/diagnostico-pre-licitacao/",
    },
)

PILLAR_SLUGS: tuple[str, ...] = tuple(p["slug"] for p in PILLARS)
