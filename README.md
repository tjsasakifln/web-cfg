# CONFENGE | Engineering services website and digital tools

Source repository for [confenge.com.br](https://confenge.com.br/), the public site for CONFENGE's engineering, technical expertise and intelligence services in Brazil. The site pairs service and research pages with browser-based engineering tools. Public works is a specialist vertical within that portfolio.

Start with the [engineering case study](docs/portfolio/CASE_STUDY.md) for a walkthrough of a visitor journey, the boundaries between systems and the release checks.

## Where to start

| Area | Where to start |
| --- | --- |
| Public pages and service journeys | [Homepage](index.html), [services](servicos/), [technical inquiry](triagem-tecnica/) |
| Interactive tools | [`bim/`](bim/), [`cad/`](cad/), [`ferramentas/`](ferramentas/) |
| Frontend assets | [`css/`](css/), [`js/`](js/), [`assets/`](assets/) |
| Server-side code and host contract | [`runtime/`](runtime/), [runtime authority](docs/architecture/RUNTIME-AUTHORITY.md) |
| Build and verification | [Package scripts](package.json), [site CI](.github/workflows/site-ci.yml), [release workflow](.github/workflows/netcup-release.yml) |

The frontend uses HTML, CSS and JavaScript. Build and validation tasks use Node.js and Python. For a change, start with the project-specific checks in the package scripts and the gates in site CI.

## How to verify a release

The canonical site is served from Netcup through the Cloudflare edge. A merge to `main` starts the release workflow. To verify production, compare the expected revision with the [public build marker](https://confenge.com.br/.well-known/build-info.json) and check the affected live route. Netlify code and settings are kept for compatibility or legacy previews, not as the production deployment path.

This is the source of an operating website, not a turnkey product or a supported public API. The [maintainer's selected work](https://github.com/tjsasakifln/devflow/blob/main/PORTFOLIO.md) provides context on other projects.
