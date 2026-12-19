# Modelos de planta por terreno — 18/12/2026

**Decisão do fundador (EXECUTE_NOW, 18/12/2026):** publicar em `/projetos-prontos/` uma galeria de modelos de planta agrupados pela medida do terreno, com três modelos por padrão construtivo. A escolha de projeto arquitetônico e/ou complementares a partir de um modelo fica pronta para contratação imediata, com **15% de desconto** sobre o valor padrão de cada disciplina.

## O que foi publicado

- **45 modelos:** cinco lotes (10x20, 10x25, 12x25, 12x30 e 15x30). Em cada lote, três padrões (popular, médio e luxo) e, em cada padrão, três tipologias (casa térrea, casa térrea ampla e sobrado).
- **Validação técnica:** cada planta foi desenhada e validada pela CONFENGE antes da humanização. A validação cobriu:
  - acesso aos cômodos sem passar por dormitório;
  - banho de suíte com porta só para a própria suíte;
  - ventilação a 1,5 m da divisa;
  - recuo frontal de 5 m e taxa de ocupação até 70%;
  - mobiliário com circulação.
- **Humanização:** a IA deu só o acabamento visual. Rótulos e áreas são compostos depois, a partir do desenho técnico.
- **Contrato de dados:** `data/ready-projects/plan-models.v1.json`. Preço em `data/projects-ready/service-offer.v1.json` (`pricing.planModels`, versão `2026-12-18-v1`).

## Condições materiais

- O desconto vale com a área e os pavimentos do modelo. Qualquer alteração volta ao preço padrão, e o servidor rejeita um `modelId` incoerente.
- O modelo é o ponto de partida e é adaptado ao terreno e às regras aplicáveis.
- Nos modelos com piscina, o projeto da piscina não está incluído e requer proposta própria.

## Proteções recapturadas

O `lastmod` de `/projetos-prontos/` e de `/projetos-prontos/condicoes/` passou a 2026-12-18. Os bytes de `sitemap.xml` e `sitemap-index.xml` foram recapturados em `data/bofu-dominance/frozen-specs/hashes.json`, com histórico preservado. Nenhum pilar protegido foi alterado.
