#!/usr/bin/env python3
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = 'https://taetaetae.github.io/mindmap/'
DEFAULT_LANG = 'en'
KOREAN_FONTS = '"Apple SD Gothic Neo","Pretendard","Malgun Gothic",sans-serif'
LANGS = {
    'ko': {'path': '', 'locale': 'ko-KR', 'name': '한국어'},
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
SELECT = re.compile(r'<select id="lang"([^>]*)>.*?</select>', re.S)
CANONICAL = re.compile(r'<link rel="canonical" href="[^"]*">')
OG_URL = re.compile(r'<meta property="og:url" content="[^"]*">')
HEADER_LANG_LINK = re.compile(r'<a href="[^"]*" hreflang="[a-z]+" lang="[a-z]+" style="[^"]*">[^<]*</a>')
GUIDE_NAV = re.compile(r'<nav class="langs">.*?</nav>\n', re.S)


def available():
    return [code for code in LANGS if code == 'ko' or (ROOT / 'tools' / 'i18n' / f'{code}.json').exists()]


def alternates(codes, suffix):
    lines = [f'<link rel="alternate" hreflang="{code}" href="{BASE}{LANGS[code]["path"]}{suffix}">\n' for code in codes]
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{BASE}{LANGS[DEFAULT_LANG]["path"]}{suffix}">\n')
    return ''.join(lines)


def relative(current, target, suffix=''):
    up = '../' if LANGS[current]['path'] else ''
    return (up + LANGS[target]['path'] + suffix) or './'


def select(codes, current):
    options = ''.join(
        f'<option value="{relative(current, code)}"{" selected" if code == current else ""}>{LANGS[code]["name"]}</option>'
        for code in codes)
    return lambda match: f'<select id="lang"{match.group(1)}>{options}</select>'


def check_no_korean(text, label):
    for word in KEEP_KOREAN:
        text = text.replace(word, '')
    missing = sorted({line.strip()[:120] for line in text.split('\n') if re.search('[가-힣]', line)})
    if missing:
        sys.exit(f'{label}: 번역되지 않은 문구가 남았습니다\n' + '\n'.join(missing))


def build_app(codes):
    source_path = ROOT / 'index.html'
    source = source_path.read_text()
    source = ALTERNATES.sub(alternates(codes, ''), source, count=1)
    source = SELECT.sub(select(codes, 'ko'), source, count=1)
    source_path.write_text(source)
    reference = json.loads((ROOT / 'tools' / 'i18n' / 'en.json').read_text())
    for code in codes:
        if code == 'ko':
            continue
        strings = json.loads((ROOT / 'tools' / 'i18n' / f'{code}.json').read_text())
        if set(strings) != set(reference):
            sys.exit(f'{code}.json: 문구 목록이 en.json 과 다릅니다 {sorted(set(strings) ^ set(reference))[:5]}')
        text = SELECT.sub('<select id="lang"></select>', source, count=1)
        for korean in sorted(strings, key=len, reverse=True):
            if korean not in text:
                sys.exit(f'{code}.json: 원본에 없는 문구입니다: {korean}')
            text = text.replace(korean, strings[korean])
        check_no_korean(text, f'{code}/index.html')
        lang = LANGS[code]
        for old, new in [
            ('<html lang="ko">', f'<html lang="{code}">'),
            (f'<link rel="canonical" href="{BASE}">', f'<link rel="canonical" href="{BASE}{lang["path"]}">'),
            (f'<meta property="og:url" content="{BASE}">', f'<meta property="og:url" content="{BASE}{lang["path"]}">'),
            (f'"url":"{BASE}"', f'"url":"{BASE}{lang["path"]}"'),
            ('"inLanguage":"ko"', f'"inLanguage":"{code}"'),
            ('content="ko_KR"', f'content="{lang["locale"].replace("-", "_")}"'),
            ("'ko-KR'", f"'{lang['locale']}'"),
            (KOREAN_FONTS, '"Segoe UI",Roboto,sans-serif'),
        ]:
            if text.count(old) != 1:
                sys.exit(f'{code}: 구조 치환 대상이 {text.count(old)}개입니다: {old}')
            text = text.replace(old, new)
        text = SELECT.sub(select(codes, code), text, count=1)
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
        text = GUIDE_NAV.sub('', text)
        up = '../../' if LANGS[code]['path'] else '../'
        links = ' · '.join(
            f'<a href="{up}{LANGS[other]["path"]}guide/" hreflang="{other}" lang="{other}">{LANGS[other]["name"]}</a>'
            for other in built)
        text = text.replace('</main>', f'<nav class="langs">{links}</nav>\n</main>', 1)
        if code != 'ko':
            check_no_korean(text, f'{code}/guide/index.html')
        path.write_text(text)
        print(f'{LANGS[code]["path"]}guide/index.html')
    return built


def build_sitemap(codes, guides):
    urls = [f'{BASE}{LANGS[code]["path"]}' for code in codes] + [f'{BASE}{LANGS[code]["path"]}guide/' for code in guides]
    body = ''.join(f'  <url><loc>{url}</loc></url>\n' for url in urls)
    (ROOT / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + '</urlset>\n')
    print(f'sitemap.xml ({len(urls)}개 주소)')


codes = available()
build_app(codes)
build_sitemap(codes, build_guides(codes))
