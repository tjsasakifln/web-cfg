import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { PROFILE_PREFIX, profileKey, profilePath } = require('./profile-path.cjs');

export { PROFILE_PREFIX };
const ORIGIN = 'https://confenge.com.br';
const CACHE_MS = 60_000;
const MAX_PAGES = 40;
// A thinner description has too little to answer a search on its own.
const INDEXABLE_DESCRIPTION = 120;
// Same labels as the search interface; a test keeps both lists equal.
export const AREAS = new Map([
  ['projetar_revisar_compatibilizar', 'Projetos, revisão e compatibilização'],
  ['orcar_planejar_decidir', 'Orçamento e planejamento'],
  ['inspecionar_diagnosticar', 'Inspeção e diagnóstico'],
  ['receber_entregar_reformar', 'Vistorias e reformas'],
  ['documentar_as_built_regularizar', 'Documentação e as built'],
  ['avaliar_imovel', 'Avaliação de imóveis'],
  ['produzir_prova_tecnica', 'Perícias e assistência técnica'],
  ['organizar_sst', 'Segurança do trabalho'],
]);
const MODALITIES = new Map([['remoto', 'Remoto'], ['presencial', 'Presencial']]);
const e = value => String(value ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const serialized = value => JSON.stringify(value).replace(/[<\u2028\u2029]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
const squeeze = value => String(value || '').replace(/\s+/g, ' ').trim();
function clip(value, max) {
  const text = squeeze(value);
  if (text.length <= max) return text;
  const cut = text.slice(0, max - 1);
  return `${cut.slice(0, Math.max(cut.lastIndexOf(' '), max - 30)).replace(/[\s.,;:]+$/, '')}…`;
}
export const indexable = provider => squeeze(provider.description).length >= INDEXABLE_DESCRIPTION
  && (provider.profile?.specialties || []).some(id => AREAS.has(id));

// The header, footer and assets come from the published marketplace page, so a
// profile can never drift from the site it belongs to.
export function readShell(html) {
  const main = html.indexOf('<main'), end = html.indexOf('</main>'), body = html.indexOf('<body');
  if (body < 0 || main < body || end < main) throw new Error('marketplace_shell_invalid');
  const head = html.slice(0, body);
  return {
    assets: [...head.matchAll(/<link rel="(?:preload|stylesheet|icon)"[^>]*>|<script defer src="[^"]+"><\/script>/g)].map(match => match[0]).join('\n'),
    before: html.slice(html.indexOf('>', body) + 1, main),
    after: html.slice(end + '</main>'.length),
  };
}

function page(shell, { title, description, path, main, graph, noindex }) {
  const jsonld = graph ? serialized({ '@context': 'https://schema.org', '@graph': graph }) : '';
  const url = ORIGIN + path;
  const meta = graph ? `<link rel="canonical" href="${e(url)}"><meta property="og:type" content="profile"><meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="CONFENGE"><meta property="og:url" content="${e(url)}"><meta property="og:title" content="${e(title)}"><meta property="og:description" content="${e(description)}"><meta property="og:image" content="${ORIGIN}/assets/og-confenge.jpg"><meta name="twitter:card" content="summary_large_image">` : '';
  const html = `<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#061a33"><meta name="robots" content="${noindex ? 'noindex,follow' : 'index,follow,max-image-preview:large'}"><title>${e(title)}</title><meta name="description" content="${e(description)}">${meta}${shell.assets}${jsonld ? `<script type="application/ld+json">${jsonld}</script>` : ''}</head><body data-content-cluster="marketplace-engenharia">${shell.before}<main id="conteudo" class="marketplace">${main}</main>${shell.after}`;
  return { html, jsonld };
}
export function renderProfile(shell, provider) {
  const path = profilePath(provider), profile = provider.profile || {}, name = squeeze(provider.name);
  const place = [profile.city, profile.uf].filter(Boolean).join('/');
  const areas = (profile.specialties || []).map(id => AREAS.get(id)).filter(Boolean);
  const modalities = (profile.modalities || []).map(id => MODALITIES.get(id)).filter(Boolean);
  const reviews = provider.reviews || [];
  const full = `${name}${place ? `: engenharia e arquitetura em ${place}` : ''} | CONFENGE`;
  const short = `${name}${place ? ` em ${place}` : ''} | CONFENGE`;
  const title = full.length <= 65 ? full : short.length <= 65 ? short : clip(name, 54) + ' | CONFENGE';
  const description = clip(`${areas.length ? `${areas[0]}${place ? ` em ${place}` : ''}. ` : ''}${provider.description || ''}`, 155);
  const facts = [['Local', place], ['Atendimento', modalities.join(' e ') || 'A combinar na proposta'], ['Áreas de atuação', areas.join('; ')],
    ['Registro informado', profile.registration ? [profile.registration_board, profile.registration].filter(Boolean).join(' ') : '']].filter(([, value]) => value);
  const links = [['Site profissional', provider.website_url], ['Ver portfólio', profile.portfolio_url]].filter(([, href]) => href);
  const rating = provider.review_count > 0 && provider.rating !== null ? `${provider.rating.toLocaleString('pt-BR', { maximumFractionDigits: 1 })} de 5, em ${provider.review_count} ${provider.review_count === 1 ? 'avaliação' : 'avaliações'}` : '';
  const paragraphs = String(provider.description || '').split(/\n+/).map(squeeze).filter(Boolean).map(text => `<p>${e(text)}</p>`).join('');
  const main = `<nav class="breadcrumbs container" aria-label="Breadcrumb"><ol><li><a href="/">Início</a></li><li><a href="/profissionais/">Profissionais de engenharia</a></li><li aria-current="page">${e(name)}</li></ol></nav><article class="container market-public-profile"><p class="eyebrow">Perfil profissional</p><h1>${e(name)}</h1>${rating ? `<p class="market-rating">${e(rating)}</p>` : ''}<div class="market-description">${paragraphs}</div><dl class="market-profile-facts">${facts.map(([label, value]) => `<dt>${e(label)}</dt><dd>${e(value)}</dd>`).join('')}</dl>${links.length ? `<div class="market-profile-links">${links.map(([label, href]) => `<a href="${e(href)}" target="_blank" rel="nofollow ugc noopener noreferrer">${e(label)}</a>`).join('')}</div>` : ''}<div class="market-actions"><a class="button button-primary" href="/profissionais/#perfil=${e(provider.id)}" data-event-name="cta_click" data-cta-id="perfil-pedir-proposta" data-cta-position="marketplace_public_profile">Pedir uma proposta</a><a class="button button-secondary" href="/profissionais/#contratar" data-event-name="cta_click" data-cta-id="perfil-demanda-confenge" data-cta-position="marketplace_public_profile">Enviar demanda à CONFENGE</a></div><h2>Avaliações de serviços contratados</h2>${reviews.length ? `<ul class="market-review-list">${reviews.map(review => `<li><strong>${review.rating} de 5</strong>${review.note ? `<p>${e(review.note)}</p>` : ''}</li>`).join('')}</ul>` : '<p class="market-small">Ainda não há avaliações publicadas.</p>'}</article>`;
  const url = ORIGIN + path;
  const entity = { '@type': 'ProfessionalService', '@id': `${url}#profissional`, name, description: squeeze(provider.description), url,
    ...(place ? { address: { '@type': 'PostalAddress', ...(profile.city ? { addressLocality: profile.city } : {}), ...(profile.uf ? { addressRegion: profile.uf } : {}), addressCountry: 'BR' } } : {}),
    ...(areas.length ? { knowsAbout: areas } : {}), ...(links.length ? { sameAs: links.map(([, href]) => href) } : {}),
    ...(rating ? { aggregateRating: { '@type': 'AggregateRating', ratingValue: provider.rating, reviewCount: provider.review_count, bestRating: 5, worstRating: 1 } } : {}) };
  const graph = [{ '@type': 'ProfilePage', '@id': `${url}#webpage`, url, name: title, description, inLanguage: 'pt-BR', isPartOf: { '@id': `${ORIGIN}/#website` }, publisher: { '@id': `${ORIGIN}/#organization` }, mainEntity: { '@id': entity['@id'] } },
    entity, { '@type': 'BreadcrumbList', itemListElement: [['Início', '/'], ['Profissionais de engenharia', '/profissionais/'], [name, path]].map(([label, item], index) => ({ '@type': 'ListItem', position: index + 1, name: label, item: ORIGIN + item })) }];
  return page(shell, { title, description, path, main, graph, noindex: !indexable(provider) });
}
function renderProblem(shell, status) {
  const [heading, text] = status === 404 ? ['Perfil não encontrado', 'Este perfil não está publicado. Veja os profissionais disponíveis ou descreva sua demanda.']
    : status === 405 ? ['Ação não disponível', 'Abra a busca de profissionais para continuar.'] : ['Perfil temporariamente indisponível', 'Tente novamente em alguns instantes.'];
  return page(shell, { title: `${heading} | CONFENGE`, description: text, path: PROFILE_PREFIX, noindex: true,
    main: `<section class="container market-public-profile"><h1>${heading}</h1><p>${text}</p><div class="market-actions"><a class="button button-primary" href="/profissionais/">Ver profissionais</a><a class="button button-secondary" href="/profissionais/#contratar">Descrever minha demanda</a></div></section>` });
}
export function renderSitemap(providers) {
  const rows = providers.filter(indexable).map(provider => `<url><loc>${ORIGIN}${profilePath(provider)}</loc></url>`).join('');
  return `<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${rows}</urlset>`;
}
function contentPolicy(jsonld) {
  const hash = jsonld ? ` 'sha256-${createHash('sha256').update(jsonld).digest('base64')}'` : '';
  return `default-src 'self'; base-uri 'self'; form-action 'self'; frame-ancestors 'self'; object-src 'none'; img-src 'self' data: https://www.google-analytics.com https://region1.google-analytics.com; font-src 'self'; style-src 'self'; script-src 'self' https://www.googletagmanager.com${hash}; script-src-attr 'none'; connect-src 'self' https://www.google-analytics.com https://region1.google-analytics.com; upgrade-insecure-requests`;
}

// Reads the same public listing the search uses: only open, operator-approved
// sellers, with the same field allowlist. Withdrawing a profile ends in 404.
export function createMarketplaceProfiles({ gateway = require('./gateway.cjs').marketplaceGateway,
  shellPath = new URL('../../_site/profissionais/index.html', import.meta.url), clock = Date.now } = {}) {
  let cache = null, pending = null, shell = null;
  async function load() {
    const providers = [];
    for (let index = 0; index < MAX_PAGES; index++) {
      const response = await gateway.api({ httpMethod: 'GET', headers: {}, queryStringParameters: { op: 'providers', limit: '24', offset: String(index * 24) },
        requestContext: { identity: { sourceIp: 'public-profiles' } } });
      if (response.statusCode !== 200) throw new Error('marketplace_profiles_unavailable');
      const data = JSON.parse(response.body);
      providers.push(...data.providers.filter(provider => profilePath(provider)));
      if ((index + 1) * 24 >= data.count) break;
    }
    cache = { at: clock(), providers };
    return providers;
  }
  const list = async () => cache && clock() - cache.at < CACHE_MS ? cache.providers : (pending ??= load().finally(() => { pending = null; }));
  return async function serve(req, res) {
    const path = (req.url || '').split('?', 1)[0];
    const send = (status, body, type = 'text/html; charset=utf-8', jsonld = '') => {
      const bytes = Buffer.from(body), etag = `"${createHash('sha256').update(bytes).digest('hex')}"`;
      res.setHeader('Content-Type', type);
      res.setHeader('X-Content-Type-Options', 'nosniff');
      res.setHeader('Referrer-Policy', 'strict-origin-when-cross-origin');
      res.setHeader('Content-Security-Policy', contentPolicy(jsonld));
      res.setHeader('Cache-Control', status === 200 ? 'public, max-age=60, must-revalidate, no-transform' : 'no-store, no-transform');
      if (status !== 200) res.setHeader('X-Robots-Tag', 'noindex, nofollow');
      if (status === 503) res.setHeader('Retry-After', '300');
      if (status === 200) {
        res.setHeader('ETag', etag);
        if (String(req.headers['if-none-match'] || '').split(/,\s*/).includes(etag)) return void res.writeHead(304).end();
      }
      res.setHeader('Content-Length', bytes.length);
      res.writeHead(status).end(req.method === 'HEAD' ? undefined : bytes);
    };
    const move = location => void res.writeHead(308, { Location: location, 'Cache-Control': 'public, max-age=300' }).end();
    const problem = status => { const result = renderProblem(shell, status); send(status, result.html); };
    try { shell ??= readShell(await readFile(shellPath, 'utf8')); }
    catch { return send(503, 'Serviço temporariamente indisponível.', 'text/plain; charset=utf-8'); }
    if (!['GET', 'HEAD'].includes(req.method)) { res.setHeader('Allow', 'GET, HEAD'); return problem(405); }
    if (path === PROFILE_PREFIX || path === PROFILE_PREFIX.slice(0, -1)) return move('/profissionais/');
    const suffix = path.slice(PROFILE_PREFIX.length);
    const match = /^(?:[a-z0-9]+-)*([a-z0-9]{8})\/?$/.exec(suffix);
    if (suffix !== 'sitemap.xml' && (path.length > 160 || !match)) return problem(404);
    let providers;
    try { providers = await list(); } catch { return problem(503); }
    if (suffix === 'sitemap.xml') return send(200, renderSitemap(providers), 'application/xml; charset=utf-8');
    const provider = providers.find(candidate => profileKey(candidate.id) === match[1]);
    if (!provider) return problem(404);
    if (path !== profilePath(provider)) return move(profilePath(provider));
    const result = renderProfile(shell, provider);
    return send(200, result.html, undefined, result.jsonld);
  };
}
