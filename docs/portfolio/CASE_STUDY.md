# CONFENGE website | From technical question to next step

Someone working on a project, a technical dispute or a public contract can have a concrete problem without knowing the name of the engineering service they need. The public site organizes this journey by situation. A visitor can read about the work, inspect a demonstrative deliverable or use a tool, then decide whether to ask CONFENGE for an assessment. The [canonical public surface decision](../architecture/ADR-STRAT-002-confenge-canonical-public-surface.md) records the rationale and limits of that design.

## A path a reviewer can follow

1. Open [services](https://confenge.com.br/servicos/) and choose a situation. This page is the entry to related services and resources, including specialist public works content.
2. Follow [the tool directory](https://confenge.com.br/ferramentas/) or [the technical examples](https://confenge.com.br/casos/). A demonstrative example shows how a deliverable is structured. It does not imply client work or promise a result.
3. Open [technical inquiry](https://confenge.com.br/triagem-tecnica/) to see how a visitor can describe the work. Reviewing the public journey does not require submitting the form.

## How the system keeps its boundaries

| Concern | Where to verify it |
| --- | --- |
| Service discovery and tools | [Service source](../../servicos/), [tool directory source](../../ferramentas/), [navigation checks](../../.github/workflows/navigation-discovery-qa.yml) |
| Publication quality | [Site CI](../../.github/workflows/site-ci.yml) and [programmatic SEO gates](../../.github/workflows/pseo.yml) check the publication artifact and its public routes. |
| Operational handoff | The site owns the visitor experience. Source data and commercial execution have separate owners under the [public surface decision](../architecture/ADR-STRAT-002-confenge-canonical-public-surface.md). An inquiry is not a proposal or a sale. |
| Production evidence | The [release workflow](../../.github/workflows/netcup-release.yml) validates the exact Git revision and verifies the staged artifact before promotion. The [public build marker](https://confenge.com.br/.well-known/build-info.json) and affected public routes are the production readback. |

These sources let a reviewer trace the journey and test the boundaries. They do not establish traffic lift, conversion, payment success or revenue, or show that every tool in source control is live.
