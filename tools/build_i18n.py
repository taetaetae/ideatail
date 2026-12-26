#!/usr/bin/env python3
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = 'https://taetaetae.github.io/mindmap/'
DEFAULT_LANG = 'ko'
KOREAN_FONTS = '"Apple SD Gothic Neo","Pretendard","Malgun Gothic",sans-serif'
LANGS = {
    'ko': {'path': 'ko/', 'locale': 'ko-KR', 'name': '한국어'},
    'en': {'path': 'en/', 'locale': 'en-US', 'name': 'English'},
    'es': {'path': 'es/', 'locale': 'es-ES', 'name': 'Español'},
    'pt': {'path': 'pt/', 'locale': 'pt-BR', 'name': 'Português'},
    'ja': {'path': 'ja/', 'locale': 'ja-JP', 'name': '日本語'},
    'zh': {'path': 'zh/', 'locale': 'zh-CN', 'name': '中文'},
    'fr': {'path': 'fr/', 'locale': 'fr-FR', 'name': 'Français'},
    'de': {'path': 'de/', 'locale': 'de-DE', 'name': 'Deutsch'},
    'id': {'path': 'id/', 'locale': 'id-ID', 'name': 'Bahasa Indonesia'},
    'vi': {'path': 'vi/', 'locale': 'vi-VN', 'name': 'Tiếng Việt'},
}
KEEP_KOREAN = [LANGS['ko']['name']]
ALTERNATES = re.compile(r'(<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n)+')
TOPICS = re.compile(r'const DEFAULT_TOPICS = \[[^\]]*\];')
TOPIC_KEY = "'주제'"
SELECT = re.compile(r'<select id="lang"([^>]*)>.*?</select>', re.S)
CANONICAL = re.compile(r'<link rel="canonical" href="[^"]*">')
OG_URL = re.compile(r'<meta property="og:url" content="[^"]*">')
HEADER_LANG_LINK = re.compile(r'<a href="[^"]*" hreflang="[a-z]+" lang="[a-z]+" style="[^"]*">[^<]*</a>')
GUIDE_NAV = re.compile(r'(<p class="more">.*?</p>\n)?<nav class="langs">.*?</nav>\n', re.S)
ICON = re.compile(r'<link rel="icon" href="[^"]*">')
BRAND_SVG = re.compile(r'<svg viewBox="0 0 47 32".*?</svg>', re.S)
MAP_PALETTE = ['#e8590c', '#1c7ed6', '#2f9e44', '#ae3ec9', '#f08c00', '#0c8599', '#e03131', '#5c7cfa']
MAP_SIZES = [(20, 24, 48), (15, 14, 34), (13, 11, 28)]
MAP_HGAP, MAP_VGAP, MAP_PAD = 52, 10, 24
CONTACT_URL = 'mailto:taetaetae_@naver.com'
TOOL_SUFFIX = 'tools/text-to-mind-map/'
SKILL_INSTALL = 'npx skills add taetaetae/mindmap-skill'
SKILL_REPO = 'https://github.com/taetaetae/mindmap-skill'
GUIDE_HEADER = re.compile(r'<header>.*?</header>\n\n?', re.S)
GUIDE_FOOTER = re.compile(r'<footer>.*?</footer>\n', re.S)
SITE_HEAD_BLOCK = re.compile(r'(<style id="site">.*?</style>\n(<script id="theme">.*?</script>\n)?)?</head>', re.S)
GNB_BLOCK = re.compile(r'<body>\n(<div class="gnb">.*?</div>\n|<header class="gnb">.*?</header>\n<script>.*?</script>\n)?', re.S)
SITE_HEAD = '''<style id="site">
:root,:root[data-theme="light"]{color-scheme:light;--bg:#fff;--ink:#212529;--soft:#495057;--line:#dee2e6;--panel:#f8f9fa;--strong:#212529;--strong-ink:#fff;--gnb:#fff;--hover:#f1f3f5}
:root[data-theme="dark"]{color-scheme:dark;--bg:#16181c;--ink:#e9ecef;--soft:#adb5bd;--line:#3a3f45;--panel:#23262b;--strong:#e9ecef;--strong-ink:#16181c;--gnb:#23262b;--hover:#30353b}
main{max-width:860px}
.gnb{position:sticky;top:0;z-index:5;display:flex;align-items:center;justify-content:space-between;gap:8px;height:52px;margin:0;padding:0 12px;border-bottom:1px solid var(--line);background:var(--gnb);line-height:1.2}
.gnb .brand{display:flex;align-items:center;margin-right:auto;padding:2px 4px;border-radius:10px;color:inherit}
.gnb .brand:hover{background:var(--hover)}
.gnb .brand svg{width:50px;height:34px}
.gnb .corner{display:flex;align-items:center;gap:8px}
.gnb nav{display:flex;gap:2px}
.gnb nav a,.gnb .menu{height:36px;padding:0 10px;border:0;border-radius:9px;background:transparent;color:var(--ink);font:inherit;font-size:14px;line-height:36px;text-decoration:none;cursor:pointer}
.gnb nav a:hover,.gnb nav a[aria-current],.gnb .menu:hover{background:var(--hover)}
.gnb select,.gnb .theme{height:36px;border:1px solid var(--line);border-radius:18px;background:var(--gnb);color:var(--ink);font:inherit;font-size:13px;cursor:pointer}
.gnb select{max-width:132px;padding:0 8px}
.gnb .theme{padding:0 12px;font-weight:600}
.gnb .theme:hover{background:var(--hover)}
.gnb .menu{display:none;flex:none;font-size:18px}
footer p{margin-bottom:10px}
footer a{color:inherit}
footer .links{display:flex;flex-wrap:wrap;gap:4px 18px}
footer .links a{text-decoration:none}
footer .links a:hover{text-decoration:underline}
@media (max-width:760px){.gnb .menu{display:block}.gnb .corner{position:absolute;right:8px;top:58px;display:none;flex-direction:column;align-items:stretch;padding:8px;border:1px solid var(--line);border-radius:14px;background:var(--gnb);box-shadow:0 4px 16px rgba(0,0,0,.12)}.gnb.open .corner{display:flex}.gnb nav{flex-direction:column}.gnb select{max-width:none}}
</style>
<script id="theme">try{var savedTheme=localStorage.getItem('mindmap.theme')}catch(e){}document.documentElement.dataset.theme=savedTheme||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')</script>
'''
GNB_SCRIPT = '''<script>(function(){var root=document.documentElement,bar=document.querySelector('.gnb'),theme=bar.querySelector('.theme'),menu=bar.querySelector('.menu');function label(){theme.textContent=root.dataset.theme==='dark'?theme.dataset.dark:theme.dataset.light}theme.onclick=function(){root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';try{localStorage.setItem('mindmap.theme',root.dataset.theme)}catch(e){}label()};bar.querySelector('select').onchange=function(){location.href=this.value};menu.onclick=function(){menu.setAttribute('aria-expanded',bar.classList.toggle('open'))};document.addEventListener('pointerdown',function(e){if(!bar.contains(e.target)){bar.classList.remove('open');menu.setAttribute('aria-expanded','false')}});label()})()</script>
'''
EXAMPLE_STYLE = '''
:root{color-scheme:light dark;--bg:#fff;--ink:#212529;--soft:#495057;--line:#dee2e6;--panel:#f8f9fa;--strong:#212529;--strong-ink:#fff}
@media (prefers-color-scheme:dark){:root{--bg:#16181c;--ink:#e9ecef;--soft:#adb5bd;--line:#3a3f45;--panel:#23262b;--strong:#e9ecef;--strong-ink:#16181c}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;line-height:1.75}
html[lang="ko"] body{word-break:keep-all}
main{max-width:860px;margin:0 auto;padding:32px 20px 80px}
header{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:40px}
header a.brand{display:flex;align-items:center;gap:8px;color:inherit;font-weight:800;text-decoration:none}
header svg{width:44px;height:30px}
a{color:inherit}
a.cta{display:inline-block;padding:10px 18px;border-radius:12px;background:var(--strong);color:var(--strong-ink);font-weight:700;text-decoration:none}
a.ghost{display:inline-block;padding:9px 16px;border:1px solid var(--line);border-radius:12px;text-decoration:none}
h1{margin:0 0 16px;font-size:32px;line-height:1.3;letter-spacing:-.02em}
h2{margin:48px 0 12px;font-size:22px;letter-spacing:-.01em}
p{margin:0 0 14px;color:var(--soft)}
.lead{font-size:18px}
.crumb{margin-bottom:12px;font-size:14px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px;margin-top:28px}
.card{display:flex;flex-direction:column;padding:18px;border:1px solid var(--line);border-radius:16px;background:var(--panel)}
.card h2{margin:0 0 6px;font-size:19px}
.card h2 a{text-decoration:none}
.card p{font-size:15px}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 16px;padding:0;list-style:none}
.chips li{padding:2px 10px;border:1px solid var(--line);border-radius:999px;background:var(--bg);font-size:13px;color:var(--soft)}
.actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto}
.tree,.tree ul{margin:0;padding-left:22px;color:var(--soft)}
.tree{padding:18px 18px 18px 40px;border:1px solid var(--line);border-radius:16px;background:var(--panel)}
.tree>li{margin-top:8px;color:var(--ink);font-weight:600}
.tree ul{font-weight:400;color:var(--soft)}
ol{margin:0 0 14px;padding-left:22px;color:var(--soft)}
li{margin-bottom:4px}
.others{display:flex;flex-wrap:wrap;gap:8px;padding:0;list-style:none}
footer{margin-top:56px;padding-top:20px;border-top:1px solid var(--line);font-size:14px;color:var(--soft)}
.langs{margin-top:12px;font-size:14px;color:var(--soft)}
.mapview{display:block;width:100%;height:auto;max-height:560px;margin:8px 0 20px;border:1px solid var(--line);border-radius:16px;background:var(--bg)}
.mapview text{font-family:inherit}
.card .mapview{max-height:200px;margin:0 0 12px}
.tool label{display:block;margin-bottom:6px;font-size:14px;font-weight:600}
.tool textarea{display:block;width:100%;height:240px;padding:12px 14px;border:1px solid var(--line);border-radius:14px;background:var(--panel);color:var(--ink);font:inherit;font-size:15px;line-height:1.6;resize:vertical}
.tool .actions{margin:12px 0 10px}
.tool button{padding:10px 18px;border:1px solid var(--line);border-radius:12px;background:var(--bg);color:var(--ink);font:inherit;cursor:pointer}
.tool button.cta{border-color:var(--strong);background:var(--strong);color:var(--strong-ink);font-weight:700}
.tool .note{font-size:14px}
pre{margin:0 0 14px;padding:12px 14px;border:1px solid var(--line);border-radius:12px;background:var(--panel);font-size:14px;line-height:1.6;white-space:pre-wrap;word-break:break-all}
'''


def load_site(code):
    return json.loads((ROOT / 'tools' / 'site' / f'{code}.json').read_text())


def site_gnb(code, app, current, brand_svg, urls):
    escape = html.escape
    site, strings = load_site(code), load_examples(code)
    links = ''.join(
        f'<a href="{app}{path}"{" aria-current=\"page\"" if key == current else ""}>{escape(site[label])}</a>'
        for key, path, label in [('home', '', 'nav_home'), ('examples', 'examples/', 'nav_examples'), ('guide', 'guide/', 'nav_guide')])
    options = ''.join(
        f'<option value="{url}"{" selected" if other == code else ""}>{LANGS[other]["name"]}</option>' for other, url in urls.items())
    return (f'<header class="gnb"><a class="brand" href="{app}" title="{escape(strings["brand"])}" aria-label="{escape(strings["brand"])}">{brand_svg}</a>'
            f'<div class="corner"><nav>{links}</nav><select aria-label="Language">{options}</select>'
            f'<button class="theme" type="button" data-dark="{escape(site["theme_dark"])}" data-light="{escape(site["theme_light"])}"></button></div>'
            f'<button class="menu" type="button" aria-label="{escape(site["menu"])}" aria-expanded="false">☰</button></header>\n' + GNB_SCRIPT)


def lang_links(urls):
    return ' · '.join(f'<a href="{url}" hreflang="{other}" lang="{other}">{LANGS[other]["name"]}</a>' for other, url in urls.items())


def load_page(code):
    return json.loads((ROOT / 'tools' / 'pages' / f'{code}.json').read_text())


def site_footer(code, app, langs):
    escape = html.escape
    site, strings = load_site(code), load_examples(code)
    return f'''<footer>
  <p>{escape(strings['footer'])}</p>
  <nav class="links"><a href="{app}{TOOL_SUFFIX}">{escape(load_page(code)['label'])}</a><a href="{app}examples/">{escape(strings['examples'])}</a><a href="{app}guide/">{escape(strings['guide'])}</a><a href="{app}privacy/">{escape(site['privacy'])}</a><a href="{CONTACT_URL}">{escape(site['contact'])}</a></nav>
  <nav class="langs">{langs}</nav>
</footer>
'''


def available():
    return [code for code in LANGS if code == 'ko' or (ROOT / 'tools' / 'i18n' / f'{code}.json').exists()]


def alternates(codes, suffix):
    lines = [f'<link rel="alternate" hreflang="{code}" href="{BASE}{LANGS[code]["path"]}{suffix}">\n' for code in codes]
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{BASE}{LANGS[DEFAULT_LANG]["path"]}{suffix}">\n')
    return ''.join(lines)


def select(codes, current):
    options = ''.join(
        f'<option value="../{LANGS[code]["path"]}"{" selected" if code == current else ""}>{LANGS[code]["name"]}</option>'
        for code in codes)
    return lambda match: f'<select id="lang"{match.group(1)}>{options}</select>'


def check_no_korean(text, label):
    for word in KEEP_KOREAN:
        text = text.replace(word, '')
    missing = sorted({line.strip()[:120] for line in text.split('\n') if re.search('[가-힣]', line)})
    if missing:
        sys.exit(f'{label}: 번역되지 않은 문구가 남았습니다\n' + '\n'.join(missing))


def build_app(codes):
    source_path = ROOT / LANGS['ko']['path'] / 'index.html'
    source = source_path.read_text()
    reference = json.loads((ROOT / 'tools' / 'i18n' / 'en.json').read_text())
    topics = ['주제'] + [
        json.loads((ROOT / 'tools' / 'i18n' / f'{code}.json').read_text())[TOPIC_KEY].strip("'") for code in codes if code != 'ko']
    topics_line = f'const DEFAULT_TOPICS = {json.dumps(topics, ensure_ascii=False)};'
    source = ALTERNATES.sub(alternates(codes, ''), source, count=1)
    source = SELECT.sub(select(codes, 'ko'), source, count=1)
    source = TOPICS.sub(topics_line, source, count=1)
    source_path.write_text(source)
    for code in codes:
        if code == 'ko':
            continue
        strings = json.loads((ROOT / 'tools' / 'i18n' / f'{code}.json').read_text())
        if set(strings) != set(reference):
            sys.exit(f'{code}.json: 문구 목록이 en.json 과 다릅니다 {sorted(set(strings) ^ set(reference))[:5]}')
        text = SELECT.sub('<select id="lang"></select>', source, count=1)
        text = TOPICS.sub('const DEFAULT_TOPICS = [];', text, count=1)
        for korean in sorted(strings, key=len, reverse=True):
            if korean not in text:
                sys.exit(f'{code}.json: 원본에 없는 문구입니다: {korean}')
            text = text.replace(korean, strings[korean])
        check_no_korean(text, f'{code}/index.html')
        lang = LANGS[code]
        for old, new in [
            ('<html lang="ko">', f'<html lang="{code}">'),
            (f'<link rel="canonical" href="{BASE}ko/">', f'<link rel="canonical" href="{BASE}{lang["path"]}">'),
            (f'<meta property="og:url" content="{BASE}ko/">', f'<meta property="og:url" content="{BASE}{lang["path"]}">'),
            (f'"url":"{BASE}ko/"', f'"url":"{BASE}{lang["path"]}"'),
            ('"inLanguage":"ko"', f'"inLanguage":"{code}"'),
            ('content="ko_KR"', f'content="{lang["locale"].replace("-", "_")}"'),
            ("'ko-KR'", f"'{lang['locale']}'"),
            (KOREAN_FONTS, '"Segoe UI",Roboto,sans-serif'),
        ]:
            if text.count(old) != 1:
                sys.exit(f'{code}: 구조 치환 대상이 {text.count(old)}개입니다: {old}')
            text = text.replace(old, new)
        text = SELECT.sub(select(codes, code), text, count=1)
        text = TOPICS.sub(topics_line, text, count=1)
        target = ROOT / lang['path'] / 'index.html'
        target.parent.mkdir(exist_ok=True)
        target.write_text(text)
        print(f'{lang["path"]}index.html')


def build_guides(codes):
    built = []
    for code in codes:
        path = ROOT / LANGS[code]['path'] / 'guide' / 'index.html'
        if not path.exists():
            print(f'{LANGS[code]["path"]}guide/index.html 없음 — 건너뜀')
            continue
        built.append(code)
    for code in built:
        path = ROOT / LANGS[code]['path'] / 'guide' / 'index.html'
        text = path.read_text()
        url = f'{BASE}{LANGS[code]["path"]}guide/'
        text = CANONICAL.sub(f'<link rel="canonical" href="{url}">', text, count=1)
        text = OG_URL.sub(f'<meta property="og:url" content="{url}">', text, count=1)
        text = ALTERNATES.sub(alternates(built, 'guide/'), text, count=1)
        text = HEADER_LANG_LINK.sub('', text)
        brand_svg = BRAND_SVG.search(text).group(0)
        text = GUIDE_HEADER.sub('', text, count=1)
        text = GUIDE_FOOTER.sub('', text, count=1)
        text = GUIDE_NAV.sub('', text)
        urls = {other: f'../../{LANGS[other]["path"]}guide/' for other in built}
        text = SITE_HEAD_BLOCK.sub(lambda match: SITE_HEAD + '</head>', text, count=1)
        text = GNB_BLOCK.sub(lambda match: '<body>\n' + site_gnb(code, '../', 'guide', brand_svg, urls), text, count=1)
        text = text.replace('</main>', site_footer(code, '../', lang_links(urls)) + '</main>', 1)
        if code != 'ko':
            check_no_korean(text, f'{code}/guide/index.html')
        path.write_text(text)
        print(f'{LANGS[code]["path"]}guide/index.html')
    return built


def load_examples(code):
    return json.loads((ROOT / 'tools' / 'examples' / f'{code}.json').read_text())


def example_snapshot(item):
    return json.dumps([1, 1, item['tree'], 0, item['title']], ensure_ascii=False, separators=(',', ':'))


def text_width(text, size):
    return sum(size * (0.32 if ch == ' ' else 1.0 if ord(ch) > 0x2E7F else 0.58) for ch in text)


def measure(tree, depth=0):
    label, children = (tree, []) if isinstance(tree, str) else (tree[0], tree[1:])
    size, pad, height = MAP_SIZES[min(depth, 2)]
    node = {'label': label, 'depth': depth, 'size': size, 'w': text_width(label, size) + pad * 2, 'h': height,
            'children': [measure(child, depth + 1) for child in children]}
    node['span'] = max(height, sum(child['span'] for child in node['children']) + MAP_VGAP * max(len(node['children']) - 1, 0))
    return node


def place(children, edge_x, center_y, side, color=None):
    y = center_y - (sum(child['span'] for child in children) + MAP_VGAP * (len(children) - 1)) / 2
    for child in children:
        child['color'] = color or MAP_PALETTE[child['index'] % len(MAP_PALETTE)]
        child['x'] = edge_x + MAP_HGAP * side if side > 0 else edge_x - MAP_HGAP - child['w']
        child['y'] = y + child['span'] / 2
        child['side'] = side
        place(child['children'], child['x'] + (child['w'] if side > 0 else 0), child['y'], side, child['color'])
        y += child['span'] + MAP_VGAP


def flatten(node):
    return [node] + [found for child in node['children'] for found in flatten(child)]


def map_svg(tree, title):
    escape = html.escape
    root = measure(tree)
    root.update(x=-root['w'] / 2, y=0)
    for index, child in enumerate(root['children']):
        child['index'] = index
    place(root['children'][0::2], root['w'] / 2, 0, 1)
    place(root['children'][1::2], -root['w'] / 2, 0, -1)
    nodes = flatten(root)
    left, right = min(n['x'] for n in nodes) - MAP_PAD, max(n['x'] + n['w'] for n in nodes) + MAP_PAD
    top, bottom = min(n['y'] - n['h'] / 2 for n in nodes) - MAP_PAD, max(n['y'] + n['h'] / 2 for n in nodes) + MAP_PAD
    edges, boxes = [], []
    for parent in nodes:
        for child in parent['children']:
            start = parent['x'] + (parent['w'] if child['side'] > 0 else 0)
            end = child['x'] + (0 if child['side'] > 0 else child['w'])
            middle = (start + end) / 2
            edges.append(f'<path d="M{start:.1f} {parent["y"]:.1f}C{middle:.1f} {parent["y"]:.1f} {middle:.1f} {child["y"]:.1f} {end:.1f} {child["y"]:.1f}" stroke="{child["color"]}"/>')
    for n in nodes:
        if n['depth'] == 0:
            box, ink, weight = 'fill="var(--strong)"', 'var(--strong-ink)', 700
        elif n['depth'] == 1:
            box, ink, weight = f'fill="var(--bg)" stroke="{n["color"]}" stroke-width="2"', 'var(--ink)', 600
        else:
            box, ink, weight = f'fill="{n["color"]}" fill-opacity=".13"', 'var(--ink)', 400
        radius = n['h'] / 2 if n['depth'] == 0 else 10
        boxes.append(f'<rect x="{n["x"]:.1f}" y="{n["y"] - n["h"] / 2:.1f}" width="{n["w"]:.1f}" height="{n["h"]}" rx="{radius}" {box}/>'
                     f'<text x="{n["x"] + n["w"] / 2:.1f}" y="{n["y"]:.1f}" font-size="{n["size"]}" font-weight="{weight}" fill="{ink}">{escape(n["label"])}</text>')
    return (f'<svg class="mapview" viewBox="{left:.0f} {top:.0f} {right - left:.0f} {bottom - top:.0f}" role="img" aria-label="{escape(title)}">'
            f'<g fill="none" stroke-width="2" stroke-linecap="round">{"".join(edges)}</g>'
            f'<g text-anchor="middle" dominant-baseline="central">{"".join(boxes)}</g></svg>')


def tree_list(nodes, css=''):
    items = ''.join(
        f'<li>{html.escape(node if isinstance(node, str) else node[0])}{"" if isinstance(node, str) else tree_list(node[1:])}</li>'
        for node in nodes)
    return f'<ul{css}>{items}</ul>' if items else ''


def site_page(codes, code, strings, suffix, title, description, body, icon, brand_svg, current=None):
    escape = html.escape
    depth = suffix.count('/') + 1
    home = '../' * depth
    app = home + LANGS[code]['path']
    url = f'{BASE}{LANGS[code]["path"]}{suffix}'
    urls = {other: f'{home}{LANGS[other]["path"]}{suffix}' for other in codes}
    return f'''<!doctype html>
<html lang="{code}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<link rel="canonical" href="{url}">
{alternates(codes, suffix)}<meta property="og:type" content="article">
<meta property="og:site_name" content="{escape(strings['brand'])}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}og.png">
<meta name="twitter:card" content="summary_large_image">
{icon}
<style>{EXAMPLE_STYLE}</style>
{SITE_HEAD}</head>
<body>
{site_gnb(code, app, current, brand_svg, urls)}<main>
{body}
{site_footer(code, app, lang_links(urls))}</main>
</body>
</html>
'''


def build_examples(codes):
    escape = html.escape
    guide = (ROOT / LANGS['ko']['path'] / 'guide' / 'index.html').read_text()
    icon, brand_svg = ICON.search(guide).group(0), BRAND_SVG.search(guide).group(0)
    reference = load_examples('ko')
    suffixes = ['examples/'] + [f'examples/{item["slug"]}/' for item in reference['items']]
    for code in codes:
        strings = load_examples(code)
        if [item['slug'] for item in strings['items']] != [item['slug'] for item in reference['items']]:
            sys.exit(f'examples/{code}.json: 예시 목록이 ko.json 과 다릅니다')
        base = ROOT / LANGS[code]['path'] / 'examples'
        cards = ''.join(f'''<article class="card">
  <a href="{item['slug']}/" tabindex="-1" aria-hidden="true">{map_svg(item['tree'], item['title'])}</a>
  <h2><a href="{item['slug']}/">{escape(item['title'])}</a></h2>
  <p>{escape(item['summary'])}</p>
  <ul class="chips">{''.join(f'<li>{escape(branch if isinstance(branch, str) else branch[0])}</li>' for branch in item['tree'][1:])}</ul>
  <div class="actions"><a class="cta" href="../#x{item['slug']}">{escape(strings['open'])}</a><a class="ghost" href="{item['slug']}/">{escape(strings['more'])}</a></div>
</article>
''' for item in strings['items'])
        pages = {'examples/': site_page(
            codes, code, strings, 'examples/', strings['index_title'], strings['index_description'],
            f'<h1>{escape(strings["index_h1"])}</h1>\n<p class="lead">{escape(strings["index_lead"])}</p>\n<div class="cards">\n{cards}</div>',
            icon, brand_svg, 'examples')}
        for item in strings['items']:
            others = ''.join(
                f'<li><a class="ghost" href="../{other["slug"]}/">{escape(other["title"])}</a></li>'
                for other in strings['items'] if other is not item)
            body = f'''<p class="crumb"><a href="../">{escape(strings['examples'])}</a></p>
<h1>{escape(strings['detail_h1'].replace('{title}', item['title']))}</h1>
<p class="lead">{escape(item['description'])}</p>
<a href="../../#x{item['slug']}" title="{escape(strings['open'])}">{map_svg(item['tree'], item['title'])}</a>
<p><a class="cta" href="../../#x{item['slug']}">{escape(strings['open'])}</a></p>
<h2>{escape(strings['structure'])}</h2>
<ul class="tree"><li>{escape(item['tree'][0])}{tree_list(item['tree'][1:])}</li></ul>
<h2>{escape(strings['how'])}</h2>
<ol>{''.join(f'<li>{escape(step)}</li>' for step in strings['how_steps'])}</ol>
<h2>{escape(strings['others'])}</h2>
<ul class="others">{others}</ul>'''
            suffix = f'examples/{item["slug"]}/'
            pages[suffix] = site_page(
                codes, code, strings, suffix, strings['detail_title'].replace('{title}', item['title']), item['summary'], body, icon, brand_svg, 'examples')
        data = json.dumps({item['slug']: example_snapshot(item) for item in strings['items']}, ensure_ascii=False)
        if code != 'ko':
            check_no_korean(data, f'{code}/examples/data.json')
        base.mkdir(parents=True, exist_ok=True)
        (base / 'data.json').write_text(data)
        for suffix, text in pages.items():
            if code != 'ko':
                check_no_korean(text, f'{code}/{suffix}')
            target = ROOT / LANGS[code]['path'] / suffix / 'index.html'
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
        print(f'{LANGS[code]["path"]}examples/ ({len(pages)}개 페이지)')
    return suffixes


def build_privacy(codes):
    escape = html.escape
    guide = (ROOT / LANGS['ko']['path'] / 'guide' / 'index.html').read_text()
    icon, brand_svg = ICON.search(guide).group(0), BRAND_SVG.search(guide).group(0)
    for code in codes:
        site = load_site(code)
        sections = ''.join(f'<h2>{escape(heading)}</h2>\n<p>{escape(paragraph)}</p>\n' for heading, paragraph in site['sections'])
        body = f'<h1>{escape(site["privacy"])}</h1>\n<p class="crumb">{escape(site["privacy_updated"])}</p>\n<p class="lead">{escape(site["privacy_lead"])}</p>\n{sections}'
        text = site_page(codes, code, load_examples(code), 'privacy/', site['privacy_title'], site['privacy_description'], body, icon, brand_svg)
        if code != 'ko':
            check_no_korean(text, f'{code}/privacy/')
        target = ROOT / LANGS[code]['path'] / 'privacy' / 'index.html'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
    print(f'개인정보처리방침 {len(codes)}개 페이지')
    return 'privacy/'


def build_tool(codes):
    escape = html.escape
    guide = (ROOT / LANGS['ko']['path'] / 'guide' / 'index.html').read_text()
    icon, brand_svg = ICON.search(guide).group(0), BRAND_SVG.search(guide).group(0)
    reference = load_page('ko')
    for code in codes:
        page = load_page(code)
        if set(page) != set(reference):
            sys.exit(f'pages/{code}.json: 문구 목록이 ko.json 과 다릅니다 {sorted(set(page) ^ set(reference))[:5]}')
        items = lambda values: ''.join(f'<li>{escape(value)}</li>' for value in values)
        faq = ''.join(f'<h3>{escape(question)}</h3>\n<p>{escape(answer)}</p>\n' for question, answer in page['faq'])
        body = f'''<h1>{escape(page['h1'])}</h1>
<p class="lead">{escape(page['lead'])}</p>
<div class="tool">
<label for="source">{escape(page['input_label'])}</label>
<textarea id="source" spellcheck="false" placeholder="{escape(page['sample'])}" data-sample="{escape(page['sample'])}"></textarea>
<div class="actions"><button type="button" class="cta" id="create">{escape(page['button'])}</button><button type="button" id="sample">{escape(page['sample_button'])}</button></div>
<p class="note">{escape(page['note'])}</p>
</div>
<script>(function(){{var field=document.getElementById('source');document.getElementById('sample').onclick=function(){{field.value=field.dataset.sample;field.focus()}};document.getElementById('create').onclick=function(){{try{{sessionStorage.setItem('mindmap.paste',field.value)}}catch(e){{}}location.href='../../#paste'}}}})()</script>
<h2>{escape(page['how_title'])}</h2>
<ol>{items(page['how'])}</ol>
<h2>{escape(page['formats_title'])}</h2>
<ul>{items(page['formats'])}</ul>
<h2>{escape(page['agent_title'])}</h2>
<p>{escape(page['agent_lead'])}</p>
<p>{escape(page['agent_install'])} (<a href="{SKILL_REPO}">GitHub</a>)</p>
<pre>{SKILL_INSTALL}</pre>
<p>{escape(page['agent_noinstall'])}</p>
<pre>{escape(page['agent_say'].replace('{url}', BASE + 'agent.txt'))}</pre>
<h2>{escape(page['faq_title'])}</h2>
{faq}'''
        text = site_page(codes, code, load_examples(code), TOOL_SUFFIX, page['title'], page['description'], body, icon, brand_svg)
        if code != 'ko':
            check_no_korean(text, f'{code}/{TOOL_SUFFIX}')
        target = ROOT / LANGS[code]['path'] / TOOL_SUFFIX / 'index.html'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
    print(f'{TOOL_SUFFIX} {len(codes)}개 페이지')
    return TOOL_SUFFIX


def build_redirects(suffixes):
    for suffix in suffixes:
        url = f'{BASE}{LANGS[DEFAULT_LANG]["path"]}{suffix}'
        target = '../' * suffix.count('/') + LANGS[DEFAULT_LANG]['path'] + suffix
        page = ROOT / suffix / 'index.html'
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(f'''<!doctype html>
<html lang="{DEFAULT_LANG}">
<head>
<meta charset="utf-8">
<title>마인드맵</title>
<link rel="canonical" href="{url}">
<script>location.replace('{target}' + location.search + location.hash);</script>
<meta http-equiv="refresh" content="0;url={target}">
</head>
<body><a href="{target}">{url}</a></body>
</html>
''')
    print(f'기본 언어로 넘기는 페이지 {len(suffixes)}개')


def build_sitemap(codes, guides, examples):
    urls = [f'{BASE}{LANGS[code]["path"]}' for code in codes] + [f'{BASE}{LANGS[code]["path"]}guide/' for code in guides]
    urls += [f'{BASE}{LANGS[code]["path"]}{suffix}' for suffix in examples for code in codes]
    body = ''.join(f'  <url><loc>{url}</loc></url>\n' for url in urls)
    (ROOT / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + '</urlset>\n')
    print(f'sitemap.xml ({len(urls)}개 주소)')


codes = available()
build_app(codes)
guides, examples = build_guides(codes), build_examples(codes)
privacy = build_privacy(codes)
tool = build_tool(codes)
build_redirects(['', 'guide/'] + examples)
build_sitemap(codes, guides, examples + [privacy, tool])
