#!/usr/bin/env python3
"""
CNGAZO - generador del sitio publicado.

Toma la carpeta `site/` (la página fuente en español e inglés) y genera `dist/`,
que es lo que Cloudflare publica. Además de copiar todo, crea una página propia
(con su URL, título, descripción, H1 y datos estructurados) para cada sección:

    /mru/  /gnc/  /gnl/  /repower/  /conversiones/  /hidrogeno/  /biogas/
    /eneralt/  /fichas-tecnicas/  /contacto/        (y sus versiones /en/...)

y vuelve a escribir sitemap.xml y llms.txt con todas las URLs.

Uso:  python3 build.py            (sin dependencias externas)
"""
import datetime
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'site')
OUT = os.path.join(ROOT, 'dist')
BASE = 'https://www.cngazo.com'
TODAY = datetime.date.today().isoformat()

# vista -> (slug ES, slug EN, datos ES, datos EN)
#   datos = (etiqueta de menú, H1, <title>, meta description)
SECTIONS = {
 'mru': ('mru', 'mru',
   ('MRU', 'MRU de GNC: estaciones móviles de gas natural comprimido',
    'MRU de GNC: estación móvil de gas natural de 400 a 2,000 Nm³/h | CNGAZO',
    'Unidades móviles de reabastecimiento (MRU) de GNC Endurance de 400 a 2,000 Nm³/h: compresor, almacenamiento y dispensador en un solo equipo. MRU de 2,000 Nm³/h operando en Monterrey.'),
   ('MRU', 'CNG MRUs: mobile compressed natural gas stations',
    'CNG MRU: mobile natural gas station from 400 to 2,000 Nm³/h | CNGAZO',
    'Endurance CNG mobile refueling units (MRU) from 400 to 2,000 Nm³/h: compressor, storage and dispenser in one unit. A 2,000 Nm³/h MRU operates in Monterrey, Mexico.')),
 'gnc': ('gnc', 'cng',
   ('GNC', 'Gas natural comprimido (GNC): estaciones, compresores y dispensadores',
    'Gas natural comprimido (GNC): estaciones, compresores y dispensadores | CNGAZO',
    'Soluciones de GNC en México: estaciones fijas y estaciones madre, compresores de gas natural a la medida, dispensadores Endurance, skids de transporte LUXI y fichas técnicas.'),
   ('CNG', 'Compressed natural gas (CNG): stations, compressors and dispensers',
    'Compressed natural gas (CNG): stations, compressors and dispensers | CNGAZO',
    'CNG solutions in Mexico: fixed and mother stations, custom natural gas compressors, Endurance dispensers, LUXI transport skids and datasheets.')),
 'gnl': ('gnl', 'lng',
   ('GNL', 'Gas natural licuado (GNL): estaciones, L-CNG, regasificación y plantas',
    'Gas natural licuado (GNL): estaciones, L-CNG, regasificación y licuefacción | CNGAZO',
    'Soluciones de GNL Endurance en México: MRU de GNL, estación integral contenerizada, L-CNG, regasificación, plantas modulares y de licuefacción llave en mano, bunkering y extracción de helio.'),
   ('LNG', 'Liquefied natural gas (LNG): stations, L-CNG, regasification and plants',
    'Liquefied natural gas (LNG): stations, L-CNG, regasification and liquefaction | CNGAZO',
    'Endurance LNG solutions in Mexico: LNG MRU, containerized integrated station, L-CNG, regasification, turnkey modular and liquefaction plants, bunkering and helium extraction.')),
 'repower': ('repower', 'repower',
   ('Repower', 'Repower a gas natural para tractocamiones',
    'Repower a gas natural para tractocamiones: motor Yuchai | CNGAZO',
    'Repower: cambiamos el motor diésel de su tractocamión por un motor Yuchai a gas natural (GNC o GNL), con ahorro de hasta 50% en combustible y menos emisiones.'),
   ('Repower', 'Natural gas repower for heavy trucks',
    'Natural gas repower for heavy trucks: Yuchai engine | CNGAZO',
    'Repower: we replace your truck\u2019s diesel engine with a Yuchai natural gas engine (CNG or LNG), saving up to 50% on fuel with lower emissions.')),
 'conversiones': ('conversiones', 'conversions',
   ('Conversiones', 'Conversiones de vehículos a gas natural con GAZO',
    'Conversiones a gas natural vehicular (GNV) para autos y flotas | GAZO · CNGAZO',
    'Conversión de autos, vagonetas, pickups y flotas a gas natural vehicular con sistemas GAZO, proveedor certificado de Nissan, con más de 20 años de experiencia.'),
   ('Conversions', 'Vehicle conversions to natural gas with GAZO',
    'Natural gas vehicle (NGV) conversions for cars and fleets | GAZO · CNGAZO',
    'Conversion of cars, vans, pickups and fleets to natural gas with GAZO systems, a certified Nissan supplier, with more than 20 years of experience.')),
 'hidrogeno': ('hidrogeno', 'hydrogen',
   ('Hidrógeno', 'Hidrógeno: estaciones, dispensadores, celdas y electrolizadores',
    'Hidrógeno en México: estaciones, dispensadores y celdas de combustible | CNGAZO',
    'Soluciones de hidrógeno Endurance: estaciones de 35 y 70 MPa, dispensadores, compresores y redes de hidrógeno, más celdas de combustible y electrolizadores Horizon.'),
   ('Hydrogen', 'Hydrogen: stations, dispensers, fuel cells and electrolyzers',
    'Hydrogen in Mexico: stations, dispensers and fuel cells | CNGAZO',
    'Endurance hydrogen solutions: 35 and 70 MPa stations, dispensers, compressors and hydrogen networks, plus Horizon fuel cells and electrolyzers.')),
 'biogas': ('biogas', 'biogas',
   ('Biogás', 'Biogás y biometano con Biogasclean',
    'Biogás y biometano: desulfuración biológica Biogasclean | CNGAZO',
    'CNGAZO es representante de Biogasclean en México: desulfuración biológica que elimina más de 99% del H₂S del biogás y metanación para producir biometano. Más de 390 plantas en 44 países.'),
   ('Biogas', 'Biogas and biomethane with Biogasclean',
    'Biogas and biomethane: Biogasclean biological desulfurization | CNGAZO',
    'CNGAZO represents Biogasclean in Mexico: biological desulfurization that removes more than 99% of H₂S from biogas, and methanation to produce biomethane. More than 390 plants in 44 countries.')),
 'eneralt': ('eneralt', 'eneralt',
   ('Eneralt', 'Eneralt: energías alternas para la movilidad sustentable',
    'Eneralt: refacciones, conversiones, baterías de litio y paneles solares | CNGAZO',
    'Eneralt, aliado estratégico de CNGAZO: portal en línea de refacciones de gas natural y gas LP, conversiones, baterías de litio para carritos de golf y scooters, autos clásicos eléctricos y paneles solares.'),
   ('Eneralt', 'Eneralt: alternative energy for sustainable mobility',
    'Eneralt: spare parts, conversions, lithium batteries and solar panels | CNGAZO',
    'Eneralt, CNGAZO\u2019s strategic ally: online portal for natural gas and LPG spare parts, conversions, lithium batteries for golf carts and scooters, classic car EV conversions and solar panels.')),
 'fichas': ('fichas-tecnicas', 'datasheets',
   ('Fichas técnicas', 'Fichas técnicas de equipos de GNC, GNL, hidrógeno y biogás',
    'Fichas técnicas: MRU, estaciones de GNC y GNL, hidrógeno y biogás | CNGAZO',
    'Consulte las fichas técnicas de MRU de GNC y GNL, estaciones, dispensadores, skids, regasificación, L-CNG, repower, hidrógeno y biogás.'),
   ('Datasheets', 'Datasheets for CNG, LNG, hydrogen and biogas equipment',
    'Datasheets: MRUs, CNG and LNG stations, hydrogen and biogas | CNGAZO',
    'Check the datasheets for CNG and LNG MRUs, stations, dispensers, skids, regasification, L-CNG, repower, hydrogen and biogas equipment.')),
 'contacto': ('contacto', 'contact',
   ('Contacto', 'Contacto: cotice su proyecto con CNGAZO',
    'Contacto: cotice su proyecto de GNC, GNL, hidrógeno o biogás | CNGAZO',
    'Contacte a CNGAZO para cotizar MRU, estaciones de GNC y GNL, repower, conversiones, hidrógeno o biogás. WhatsApp +52 55 1949 5778, contacto@gazo.com.mx.'),
   ('Contact', 'Contact: request a quote from CNGAZO',
    'Contact: request a quote for CNG, LNG, hydrogen or biogas | CNGAZO',
    'Contact CNGAZO for quotes on MRUs, CNG and LNG stations, repower, conversions, hydrogen or biogas. WhatsApp +52 55 1949 5778, contacto@gazo.com.mx.')),
}

LANGS = {
 'es': {'file': 'index.html', 'home': '/', 'prefix': '/', 'lang': 'es-MX', 'home_label': 'Inicio', 'idx': 2},
 'en': {'file': 'en.html', 'home': '/en', 'prefix': '/en/', 'lang': 'en', 'home_label': 'Home', 'idx': 3},
}


def page_path(lang, view):
    if view == 'inicio':
        return LANGS[lang]['home']
    slug = SECTIONS[view][0 if lang == 'es' else 1]
    return LANGS[lang]['prefix'] + slug + '/'


def view_blocks(html):
    """Return [(view, start, end)] of every top-level element that has data-view."""
    out = []
    for m in re.finditer(r'<(section|div|nav)\b[^>]*\bdata-view="([a-z]+)"[^>]*>', html):
        tag, view = m.group(1), m.group(2)
        depth, pos = 1, m.end()
        pat = re.compile(r'<(/?)%s\b' % tag)
        while depth:
            n = pat.search(html, pos)
            if not n:
                raise SystemExit('Etiqueta <%s data-view="%s"> sin cerrar' % (tag, view))
            depth += -1 if n.group(1) else 1
            pos = n.end()
        out.append((view, m.start(), pos))
    return out


def id_views(html):
    ids = {}
    for view, a, b in view_blocks(html):
        if view == 'otros':
            continue
        for m in re.finditer(r'\bid="([^"]+)"', html[a:b]):
            ids.setdefault(m.group(1), view)
    return ids


def rewrite_links(html, lang, ids):
    """#ancla -> URL real de la sección (/gnl/#ancla)."""
    def link(m):
        anchor = m.group(1)
        view = ids.get(anchor)
        if not view:
            return m.group(0)
        path = page_path(lang, view)
        if anchor == view or (view == 'inicio' and anchor == 'inicio'):
            return 'href="%s"' % path
        return 'href="%s#%s"' % (path, anchor)
    html = re.sub(r'href="#([A-Za-z][\w-]*)"', link, html)

    def ld(m):
        anchor = m.group(1)
        view = ids.get(anchor)
        if not view or view == 'inicio':
            return m.group(0)
        path = page_path(lang, view)
        return '"%s%s%s"' % (BASE, path, '' if anchor == view else '#' + anchor)
    html = re.sub(r'"https://www\.cngazo\.com/(?:en)?#([a-z][\w-]*)"', ld, html)
    return html


def router_patch(html, lang):
    pages = {v: page_path(lang, v) for v in ['inicio'] + list(SECTIONS)}
    js = 'var PAGES=%s;' % json.dumps(pages, ensure_ascii=False)
    a = "      if(!v){v='inicio';el=null}"
    if a not in html:
        raise SystemExit('No encontré el enrutador de secciones en %s' % LANGS[lang]['file'])
    b = ("      var pg=root.getAttribute('data-page')||'inicio';\n"
         "      if(el&&TOP[id]&&PAGES[v]&&v!==pg){location.replace(PAGES[v]+(v===id?'':'#'+id));return}\n"
         "      if(el&&v!==pg&&PAGES[v]){location.replace(PAGES[v]+'#'+id);return}\n"
         "      if(!v){v=pg;el=null}")
    html = html.replace(a, b, 1)
    html = html.replace("    root.classList.add('views');", "    root.classList.add('views');" + js, 1)
    return html


def set_meta(html, title, desc, url, lang):
    def sub(pat, rep):
        nonlocal html
        html, n = re.subn(pat, rep, html, count=1)
    sub(r'<title>.*?</title>', '<title>%s</title>' % esc(title))
    sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(desc))
    sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % esc(title))
    sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % esc(desc))
    sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % url)
    sub(r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="%s">' % esc(title))
    sub(r'<meta name="twitter:description" content="[^"]*">', '<meta name="twitter:description" content="%s">' % esc(desc))
    sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url)
    return html


def set_alternates(html, view):
    es, en = BASE + page_path('es', view), BASE + page_path('en', view)
    block = ('<link rel="alternate" hreflang="es-MX" href="%s">\n<link rel="alternate" hreflang="en" href="%s">\n'
             '<link rel="alternate" hreflang="x-default" href="%s">') % (es, en, es)
    html = re.sub(r'<link rel="alternate" hreflang="es-MX"[^>]*>\s*<link rel="alternate" hreflang="en"[^>]*>\s*<link rel="alternate" hreflang="x-default"[^>]*>',
                  block, html, count=1)
    return html


def esc(t):
    return t.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')


def section_jsonld(html, lang, view, title, desc, h1):
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    data = json.loads(m.group(1))
    keep = [n for n in data['@graph'] if n.get('@type') in ('Organization', 'WebSite')]
    url = BASE + page_path(lang, view)
    home = BASE + page_path(lang, 'inicio')
    L = LANGS[lang]
    imgs = re.findall(r'<img[^>]*src="(/img/[^"]+)"', block_html(html, view))
    page = {
        '@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': title, 'description': desc,
        'inLanguage': L['lang'], 'isPartOf': {'@id': BASE + '/#website'},
        'about': {'@id': url + '#service'}, 'publisher': {'@id': BASE + '/#organization'},
        'dateModified': TODAY, 'breadcrumb': {'@id': url + '#breadcrumb'},
    }
    if imgs:
        page['primaryImageOfPage'] = {'@type': 'ImageObject', 'url': BASE + imgs[0]}
    crumbs = {'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': L['home_label'], 'item': home},
        {'@type': 'ListItem', 'position': 2, 'name': SECTIONS[view][L['idx']][0], 'item': url}]}
    service = {'@type': 'Service', '@id': url + '#service', 'name': h1, 'description': desc,
               'provider': {'@id': BASE + '/#organization'}, 'areaServed': {'@type': 'Country', 'name': 'México' if lang == 'es' else 'Mexico'},
               'url': url}
    graph = {'@context': 'https://schema.org', '@graph': keep + [page, crumbs, service]}
    new = '<script type="application/ld+json">%s</script>' % json.dumps(graph, ensure_ascii=False)
    return html[:m.start()] + new + html[m.end():]


def block_html(html, view):
    return ''.join(html[a:b] for v, a, b in view_blocks(html) if v == view)


def page_head(lang, view, h1, desc):
    L = LANGS[lang]
    return ('<div data-view="%s" class="page-head"><div class="wrap">'
            '<p class="crumbs" aria-label="%s"><a href="%s">%s</a> <span aria-hidden="true">›</span> <span>%s</span></p>'
            '<h1>%s</h1><p>%s</p></div></div>\n') % (
        view, 'Ruta de navegación' if lang == 'es' else 'Breadcrumb', L['home'], L['home_label'],
        SECTIONS[view][L['idx']][0], h1, esc(desc))


PAGE_HEAD_CSS = ('\n.page-head{background:var(--surface);border-bottom:1px solid var(--line);padding:22px 0 20px}.page-head+section.block{padding-top:56px}'
                 '.page-head h1{font-size:clamp(1.7rem,3.6vw,2.6rem);font-weight:800;text-transform:uppercase;margin:6px 0 8px;color:var(--ink)}'
                 '.page-head p{color:var(--muted);max-width:80ch;margin:0}'
                 '.crumbs{font-family:var(--f-mono);font-size:.78rem;color:var(--muted);margin:0}.crumbs a{color:var(--blue);text-decoration:none}.crumbs a:hover{text-decoration:underline}\n')


def build_section(base_html, lang, view, ids):
    L = LANGS[lang]
    label, h1, title, desc = SECTIONS[view][L['idx']]
    url = BASE + page_path(lang, view)
    h = base_html
    h = h.replace('<html lang="%s"' % L['lang'], '<html lang="%s" data-page="%s"' % (L['lang'], view), 1)
    h = set_meta(h, title, desc, url, lang)
    h = set_alternates(h, view)
    h = section_jsonld(h, lang, view, title, desc, h1)
    # el H1 de la portada pasa a ser un párrafo; cada sección tiene su propio H1
    h = re.sub(r'<h1(\s[^>]*)?>', lambda m: '<p class="h1-home"%s>' % (m.group(1) or ''), h, count=1)
    h = h.replace('</h1>', '</p>', 1)
    first = min(a for v, a, b in view_blocks(h) if v == view)
    h = h[:first] + page_head(lang, view, h1, desc) + h[first:]
    other = 'en' if lang == 'es' else 'es'
    h = re.sub(r'(class="lang" href=")[^"]*(")', r'\g<1>%s\2' % page_path(other, view), h, count=1)
    return h


def main():
    if not os.path.isdir(SRC):
        sys.exit('Falta la carpeta site/')
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns('.*'))

    sm_extra, llms_extra = [], []
    for lang, L in LANGS.items():
        src = open(os.path.join(SRC, L['file']), encoding='utf-8').read()
        if PAGE_HEAD_CSS.strip()[:20] not in src:
            src = src.replace('</style>', PAGE_HEAD_CSS + '</style>', 1)
        ids = id_views(src)
        base = router_patch(rewrite_links(src, lang, ids), lang)
        open(os.path.join(OUT, L['file']), 'w', encoding='utf-8').write(base)
        for view in SECTIONS:
            html = build_section(base, lang, view, ids)
            rel = page_path(lang, view).strip('/')
            os.makedirs(os.path.join(OUT, rel), exist_ok=True)
            open(os.path.join(OUT, rel, 'index.html'), 'w', encoding='utf-8').write(html)
            imgs = []
            for s in re.findall(r'<img[^>]*src="(/img/[^"]+)"', block_html(base, view)):
                if s not in imgs:
                    imgs.append(s)
            if lang == 'es':
                es, en = BASE + page_path('es', view), BASE + page_path('en', view)
                for loc in (es, en):
                    sm_extra.append(
                        '  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n'
                        '    <xhtml:link rel="alternate" hreflang="es-MX" href="%s"/>\n'
                        '    <xhtml:link rel="alternate" hreflang="en" href="%s"/>\n'
                        '    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>\n%s  </url>\n' % (
                            loc, TODAY, es, en, es,
                            ''.join('    <image:image><image:loc>%s%s</image:loc></image:image>\n' % (BASE, i) for i in imgs[:20])))
            label, h1, title, desc = SECTIONS[view][L['idx']]
            llms_extra.append('- [%s](%s%s): %s' % (h1, BASE, page_path(lang, view), desc))

    # sitemap: las URLs de site/sitemap.xml (portada, videos) + todas las secciones
    sm = open(os.path.join(SRC, 'sitemap.xml'), encoding='utf-8').read()
    sm = sm.replace('</urlset>', ''.join(sm_extra) + '</urlset>')
    open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write(sm)

    llms = open(os.path.join(SRC, 'llms.txt'), encoding='utf-8').read().rstrip()
    llms += '\n\n## Páginas por solución / Pages by solution\n' + '\n'.join(llms_extra) + '\n'
    open(os.path.join(OUT, 'llms.txt'), 'w', encoding='utf-8').write(llms)

    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(NOT_FOUND)

    n = sum(len(f) for _, _, f in os.walk(OUT))
    print('dist/ listo: %d archivos, %d páginas de sección' % (n, len(SECTIONS) * 2))


NOT_FOUND = '''<!DOCTYPE html>
<html lang="es-MX"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Página no encontrada | CNGAZO</title><meta name="robots" content="noindex">
<link rel="icon" type="image/png" href="/img/logo-cngazo.png">
<style>body{margin:0;font-family:system-ui,-apple-system,Segoe UI,sans-serif;background:#F2F6FB;color:#0B2147;display:grid;place-items:center;min-height:100vh;text-align:center;padding:20px}
a{color:#0056B4;font-weight:600}img{height:70px}</style></head>
<body><main><img src="/img/logo-cngazo.png" alt="CNGAZO"><h1>Página no encontrada</h1>
<p>La página que busca no existe o cambió de dirección.</p>
<p><a href="/">Ir al inicio</a> · <a href="/contacto/">Contacto</a> · <a href="/en">English</a></p></main></body></html>
'''

if __name__ == '__main__':
    main()
