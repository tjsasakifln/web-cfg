#!/usr/bin/env python3
"""Conta links de entrada (dentro de <main>, vindos de páginas indexáveis) e comprimento de título/descrição.
Uso: medir.py <raiz-do-site> [--json saida.json] [--quem]"""
import os, re, sys, html, json
R = sys.argv[1]
SKIP = {'node_modules', 'docs', 'scripts', 'tests', 'data', 'seo', '.git', 'apps', 'runtime', 'supabase', 'netlify', 'deploy', 'ops'}
ALVOS = ['edificacoes', 'elaboracao-pgr', 'revisao-atualizacao-pgr', 'pgr-documentacao-sst-obras', 'terceirizacao-documentacao-sst', 'parcerias-engenharia',
         'assistencia-tecnica-pericia-trabalhista', 'assistencia-tecnica-pericial-engenharia', 'inspecao-diagnostico-edificacoes', 'projeto-estrutura-metalica',
         'projetos-complementares-engenharia', 'conteudos/curva-abc-orcamento-obra', 'conteudos/cronograma-fisico-financeiro-obra-publica',
         'conteudos/capacidade-tecnica-operacional-profissional-licitacao', 'conteudos/contratacao-integrada-semi-integrada-obra']
TIT = ['defesa-margem-contratos-publicos', 'defesa-tecnica-contratos-publicos', 'projeto-estrutura-metalica', 'acompanhamento-contratos-obras',
       'assistencia-tecnica-pericia-trabalhista', 'atrasos-prorrogacao-obras-publicas', 'medicoes-glosas-obras-publicas', 'projeto-eletrico', 'projeto-hidrossanitario',
       'aditivos-obras-publicas', 'elaboracao-pgr', 'revisao-atualizacao-pgr', 'pgr-documentacao-sst-obras', 'terceirizacao-documentacao-sst',
       'conteudos/orcamento-sigiloso-licitacao-obra', 'conteudos/composicao-propria-preco-obra-publica', 'ferramentas/geoportal', 'conteudos/bdi-obra-publica',
       'conteudos/curva-abc-orcamento-obra', 'conteudos/cronograma-fisico-financeiro-obra-publica', 'conteudos/capacidade-tecnica-operacional-profissional-licitacao',
       'conteudos/contratacao-integrada-semi-integrada-obra']
pag = {}
for d, ds, fs in os.walk(R):
    rel = os.path.relpath(d, R)
    if rel == '.':
        ds[:] = [x for x in ds if x not in SKIP and not x.startswith('.')]
    if 'index.html' not in fs: continue
    u = '/' if rel == '.' else '/' + rel + '/'
    h = open(os.path.join(d, 'index.html'), encoding='utf-8', errors='replace').read()
    m = re.search(r'<main\b.*?</main>', h, re.S)
    corpo = m.group(0) if m else ''
    t = re.search(r'<title>(.*?)</title>', h, re.S)
    md = re.search(r'<meta\s+(?:content="([^"]*)"\s+name="description"|name="description"\s+content="([^"]*)")', h)
    rob = ' '.join(re.findall(r'<meta\s+(?:content="([^"]*)"\s+name="robots"|name="robots"\s+content="([^"]*)")', h)[0]) if re.search(r'name="robots"', h) else ''
    links = set()
    for l in re.findall(r'href="(/[^"]*)"', corpo):
        l = re.sub(r'[#?].*', '', l)
        links.add(l if l.endswith('/') else l + '/')
    pag[u] = dict(title=html.unescape(t.group(1).strip()) if t else '', desc=html.unescape(md.group(1) or md.group(2)) if md else '', noindex='noindex' in rob, links=links)
out = {'entrada': {}, 'titulos': {}}
for a in ALVOS:
    u = '/' + a + '/'
    out['entrada'][u] = sorted(o for o, p in pag.items() if not p['noindex'] and u in p['links'] and o != u)
for a in TIT:
    u = '/' + a + '/'; p = pag[u]
    out['titulos'][u] = dict(title=p['title'], n=len(p['title']), desc=p['desc'], nd=len(p['desc']))
idx = [p for p in pag.values() if not p['noindex']]
out['geral'] = dict(indexaveis=len(idx), titulos_gt60=sum(len(p['title']) > 60 for p in idx), desc_gt160=sum(len(p['desc']) > 160 for p in idx))
if '--json' in sys.argv: json.dump(out, open(sys.argv[sys.argv.index('--json') + 1], 'w'), ensure_ascii=False, indent=1)
print(out['geral'])
for u, v in out['entrada'].items():
    print(f"{len(v):3d} {u}" + ('\n      ' + '\n      '.join(v) if '--quem' in sys.argv else ''))
for u, v in out['titulos'].items(): print(f"T{v['n']:3d} D{v['nd']:3d} {u}")
