"""Pre-render the non-Korean company profile homes from index.html + i18n/<lang>.json.

    python tools/build_home_pages.py          # write en/ zh-cn/ ja/ vi/ index.html + sitemap home entries
    python tools/build_home_pages.py --check  # exit 1 if any generated file is stale

index.html (Korean) stays the single hand-edited source. Each language home gets its
own URL, <html lang>, self canonical, full reciprocal hreflang set and the dictionary
text already in the HTML (same replacement rules as i18n.js applyDict), so search
engines index real translated pages instead of a ?lang= duplicate of the Korean root.
Standard library only; re-run after editing index.html or i18n/*.json.
"""
import argparse
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

from build_naver_sitemap import naver_sitemap_text

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://intro.wesco.works'
# dictionary code -> (directory, html lang / hreflang, og:locale)
LANGS = {
    'ko': ('', 'ko', 'ko_KR'),
    'en': ('en/', 'en', 'en_US'),
    'cn': ('zh-cn/', 'zh', 'zh_CN'),
    'jp': ('ja/', 'ja', 'ja_JP'),
    'vn': ('vi/', 'vi', 'vi_VN'),
}
CJK_FONT = {'cn': 'Noto+Sans+SC', 'jp': 'Noto+Sans+JP'}  # same as i18n.js loadCjkFont
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta',
        'param', 'source', 'track', 'wbr'}
# root-relative assets that must become ../ inside a language directory
ASSET = re.compile(r'''(["'])(images/|favicon\.ico|favicon-32\.png|apple-touch-icon\.png|launcher\.js|i18n\.js)''')


def home_url(code):
    return ORIGIN + '/' + LANGS[code][0]


def hreflang_links():
    links = [f'<link rel="alternate" hreflang="{LANGS[c][1]}" href="{home_url(c)}">' for c in LANGS]
    return '\n'.join(links + [f'<link rel="alternate" hreflang="x-default" href="{home_url("ko")}">'])


class _Tree(HTMLParser):
    """Collect offsets of [data-i18n]/[data-i18n-href] elements and their direct text runs."""

    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.src = src
        self.line_start = [0]
        for m in re.finditer('\n', src):
            self.line_start.append(m.end())
        self.stack = []      # open element nodes
        self.targets = []    # nodes carrying data-i18n / data-i18n-href
        self.run = None      # current text run [parent, start, end]
        self.feed(src)
        self.close()

    def _pos(self):
        line, col = self.getpos()
        return self.line_start[line - 1] + col

    def _end_run(self):
        self.run = None

    def _text(self, raw):
        start = self._pos()
        parent = self.stack[-1] if self.stack else None
        if self.run and self.run[0] is parent and self.run[2] == start:
            self.run[2] = start + len(raw)
        else:
            self.run = [parent, start, start + len(raw)]
            if parent is not None:
                parent['texts'].append(self.run)

    def handle_starttag(self, tag, attrs, selfclose=False):
        self._end_run()
        start = self._pos()
        raw = self.get_starttag_text()
        a = dict(attrs)
        node = {'tag': tag, 'attrs': a, 'tag_start': start, 'tag_end': start + len(raw),
                'children': 0, 'texts': [], 'end': None}
        if self.stack:
            self.stack[-1]['children'] += 1
        if 'data-i18n' in a or 'data-i18n-href' in a:
            self.targets.append(node)
        if tag in VOID or selfclose:
            node['end'] = node['tag_end']
        else:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs, selfclose=True)

    def handle_endtag(self, tag):
        self._end_run()
        if not any(n['tag'] == tag for n in self.stack):
            return
        end = self._pos()
        while self.stack:
            node = self.stack.pop()
            node['end'] = end
            if node['tag'] == tag:
                break

    def handle_data(self, data):
        self._text(data)

    def handle_entityref(self, name):
        self._text(f'&{name};')

    def handle_charref(self, name):
        self._text(f'&#{name};')

    def handle_comment(self, data):
        self._end_run()

    def unknown_decl(self, data):
        self._end_run()


def _set_attr(tag_text, name, value):
    value = html.escape(value, quote=True)
    pat = re.compile(r'(\s' + re.escape(name) + r'\s*=\s*)("[^"]*"|\'[^\']*\'|[^\s>]+)')
    if pat.search(tag_text):
        return pat.sub(lambda m: m.group(1) + '"' + value + '"', tag_text, count=1)
    close = '/>' if tag_text.endswith('/>') else '>'
    return tag_text[:-len(close)] + f' {name}="{value}"' + close


def apply_dict(src, d):
    """Static equivalent of i18n.js applyDict (text, attribute, HTML and href keys)."""
    edits = []
    for node in _Tree(src).targets:
        a = node['attrs']
        tag_text = src[node['tag_start']:node['tag_end']]
        new_tag = tag_text
        key = a.get('data-i18n')
        val = d.get(key) if key else None
        if val is not None and a.get('data-i18n-attr'):
            new_tag = _set_attr(new_tag, a['data-i18n-attr'], val)
            val = None
        hkey = a.get('data-i18n-href')
        if hkey and d.get(hkey):
            new_tag = _set_attr(new_tag, 'href', d[hkey])
        if new_tag != tag_text:
            edits.append((node['tag_start'], node['tag_end'], new_tag))
        if val is None or node['tag'] in VOID:
            continue
        if node['end'] is None:
            raise SystemExit(f'Unclosed data-i18n element: {key}')
        if 'data-i18n-html' in a:
            edits.append((node['tag_end'], node['end'], val))
        elif node['children'] == 0:
            edits.append((node['tag_end'], node['end'], html.escape(val, quote=False)))
        else:
            run = next((r for r in node['texts'] if html.unescape(src[r[1]:r[2]]).strip()), None)
            if run:
                edits.append((run[1], run[2], html.escape(val, quote=False)))
            else:
                edits.append((node['tag_end'], node['tag_end'], html.escape(val, quote=False)))
    edits.sort()
    for (s1, e1, _), (s2, _e2, _) in zip(edits, edits[1:]):
        if s2 < e1:
            raise SystemExit(f'Overlapping i18n replacements at offset {s2}')
    out = src
    for start, end, text in reversed(edits):
        out = out[:start] + text + out[end:]
    return out


def _sub1(pattern, repl, text, label):
    new, n = re.subn(pattern, repl, text, count=1)
    if n != 1:
        raise SystemExit(f'index.html: expected {label}')
    return new


def render(code, src=None):
    src = src if src is not None else (ROOT / 'index.html').read_text(encoding='utf-8')
    d = json.loads((ROOT / f'i18n/{code}.json').read_text(encoding='utf-8'))
    _dir, lang, locale = LANGS[code]
    url = home_url(code)
    out = apply_dict(src, d)
    out = _sub1(r'<html lang="ko">', f'<html lang="{lang}" data-lang="{code}">', out, '<html lang="ko">')
    out = out.replace('<!DOCTYPE html>\n', '<!DOCTYPE html>\n<!-- Generated by tools/build_home_pages.py from index.html'
                      f' + i18n/{code}.json. Do not edit; edit those and re-run. -->\n', 1)
    out = _sub1(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', out, 'canonical')
    out = _sub1(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', out, 'og:url')
    locales = [f'<meta property="og:locale" content="{locale}">'] + [
        f'<meta property="og:locale:alternate" content="{LANGS[c][2]}">' for c in LANGS if c != code]
    out = _sub1(r'<meta property="og:locale" content="[^"]*">(?:\n<meta property="og:locale:alternate" content="[^"]*">)*',
                '\n'.join(locales), out, 'og:locale block')
    out = _sub1(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">(?:\n<link rel="alternate" hreflang="[^"]*" href="[^"]*">)*',
                hreflang_links(), out, 'hreflang block')
    out = _sub1(r"var R='',", "var R='../',", out, "redirect root (var R='')")
    out = _sub1(r'<a href="/"><img', f'<a href="/{LANGS[code][0]}"><img', out, 'logo home link')
    if code in CJK_FONT:  # load the CJK font up front instead of after i18n.js runs
        font = (f'<link id="font-{code}" rel="stylesheet" href="https://fonts.googleapis.com/css2?family='
                f'{CJK_FONT[code]}:wght@400;500;700;900&amp;display=swap">')
        out = _sub1(r'(<link href="https://fonts\.googleapis\.com/css2\?family=Noto\+Sans\+KR[^>]*>)',
                    lambda m: m.group(1) + '\n' + font, out, 'Noto Sans KR link')
    out = ASSET.sub(r'\1../\2', out)
    # page thumbnails are built by the inline script from data-t; give it the translated label
    out = re.sub(r'data-t="[^"]*" data-tk="([^"]+)"',
                 lambda m: (f'data-t="{html.escape(d[m.group(1)], quote=True)}" data-tk="{m.group(1)}"'
                            if m.group(1) in d else m.group(0)), out)
    # dictionary inline, so script-made labels (effects button, SLD demo) never show Korean first;
    # i18n.js uses it instead of fetching i18n/<lang>.json again
    inline = '<script>window.__dict=' + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + ';</script>\n'
    out = _sub1(r'<script src="\.\./launcher\.js', lambda m: inline + m.group(0), out, 'launcher.js script tag')

    def ld(m):
        data = json.loads(m.group(1))
        for node in data.get('@graph', []):
            if node.get('@type') == 'WebPage':
                node.update({'@id': url + '#webpage', 'url': url, 'name': d['meta.title'], 'inLanguage': lang})
        return '<script type="application/ld+json">\n' + json.dumps(data, ensure_ascii=False, indent=2) + '\n</script>'
    out = _sub1(r'(?s)<script type="application/ld\+json">\n(.*?)\n</script>', ld, out, 'JSON-LD')
    return out


def sitemap_text(current):
    blocks = []
    for code in LANGS:
        alts = ''.join(f'\n    <xhtml:link rel="alternate" hreflang="{LANGS[c][1]}" href="{home_url(c)}"/>' for c in LANGS)
        alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{home_url("ko")}"/>'
        blocks.append(f'  <url>\n    <loc>{home_url(code)}</loc>{alts}\n'
                      f'    <changefreq>monthly</changefreq>\n    <priority>{"1.0" if code == "ko" else "0.9"}</priority>\n  </url>\n')
    homes = {home_url(c) for c in LANGS}
    pattern = re.compile(r'  <url>\n    <loc>([^<]*)</loc>.*?\n  </url>\n', re.S)
    first = None
    kept = []
    pos = 0
    for m in pattern.finditer(current):
        if m.group(1) in homes:
            if first is None:
                first = len(''.join(kept)) + len(current[pos:m.start()])
            kept.append(current[pos:m.start()])
            pos = m.end()
    kept.append(current[pos:])
    rest = ''.join(kept)
    if first is None:
        raise SystemExit('sitemap.xml: home entry not found')
    return rest[:first] + ''.join(blocks) + rest[first:]


def outputs():
    src = (ROOT / 'index.html').read_text(encoding='utf-8')
    files = {ROOT / LANGS[c][0] / 'index.html': render(c, src) for c in LANGS if c != 'ko'}
    sm = ROOT / 'sitemap.xml'
    sm_text = sitemap_text(sm.read_text(encoding='utf-8'))
    files[sm] = sm_text
    files[ROOT / 'sitemap-naver.xml'] = naver_sitemap_text(sm_text)
    return files


class _Head(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.lang = self.data_lang = self.title = self.desc = self.h1 = None
        self.canonicals, self.og_urls, self.alternates = [], [], {}
        self._in = None
        self._h1 = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html':
            self.lang, self.data_lang = a.get('lang'), a.get('data-lang')
        elif tag == 'link' and a.get('rel') == 'canonical':
            self.canonicals.append(a.get('href'))
        elif tag == 'link' and a.get('rel') == 'alternate' and a.get('hreflang'):
            self.alternates.setdefault(a['hreflang'], []).append(a.get('href'))
        elif tag == 'meta' and a.get('property') == 'og:url':
            self.og_urls.append(a.get('content'))
        elif tag == 'meta' and a.get('name') == 'description':
            self.desc = a.get('content')
        elif tag in ('title', 'h1') and getattr(self, tag) is None and self._in is None:
            self._in = tag
            self._h1 = []

    def handle_endtag(self, tag):
        if tag == self._in:
            setattr(self, tag, ''.join(self._h1).strip())
            self._in = None

    def handle_data(self, data):
        if self._in:
            self._h1.append(data)


def verify():
    """Problems with the language homes and sitemap (empty list = OK). Used by tests and check_search_content."""
    problems = []
    expected_alt = {LANGS[c][1]: [home_url(c)] for c in LANGS} | {'x-default': [home_url('ko')]}
    for code, (folder, lang, _locale) in LANGS.items():
        path = ROOT / folder / 'index.html'
        if not path.is_file():
            problems.append(f'missing {path.relative_to(ROOT)}')
            continue
        text = path.read_text(encoding='utf-8')
        page, d = _Head(text), json.loads((ROOT / f'i18n/{code}.json').read_text(encoding='utf-8'))
        name, url = path.relative_to(ROOT).as_posix(), home_url(code)
        strip = lambda v: re.sub(r'<[^>]+>', '', html.unescape(v)).strip()
        for ok, msg in [
            (page.lang == lang, f'<html lang> {page.lang!r} != {lang!r}'),
            (page.data_lang == (None if code == 'ko' else code), 'data-lang'),
            (page.canonicals == [url], f'canonical {page.canonicals} != self'),
            (page.og_urls == [url], 'og:url != self'),
            (page.title == html.unescape(d['meta.title']), f'title {page.title!r} not translated'),
            (page.desc == html.unescape(d['meta.description']), 'meta description not translated'),
            (page.h1 is not None and strip(page.h1) == strip(d['c.h1']), f'H1 {page.h1!r} not translated'),
            (page.alternates == expected_alt, f'hreflang set {page.alternates}'),
        ]:
            if not ok:
                problems.append(f'{name}: {msg}')
        m = re.search(r'(?s)<script type="application/ld\+json">\n(.*?)\n</script>', text)
        web = [n for n in json.loads(m.group(1))['@graph'] if n.get('@type') == 'WebPage'] if m else []
        if not (len(web) == 1 and web[0].get('url') == url and web[0].get('inLanguage') == lang):
            problems.append(f'{name}: JSON-LD WebPage url/inLanguage')
    sm = (ROOT / 'sitemap.xml').read_text(encoding='utf-8')
    for code in LANGS:
        block = re.search(r'(?s)<url>\s*<loc>' + re.escape(home_url(code)) + r'</loc>(.*?)</url>', sm)
        alts = dict(re.findall(r'hreflang="([^"]+)" href="([^"]+)"', block.group(1))) if block else {}
        if {k: [v] for k, v in alts.items()} != expected_alt:
            problems.append(f'sitemap.xml: home entry {home_url(code)} missing or wrong hreflang set')
    for path, text in outputs().items():
        if not path.exists() or path.read_text(encoding='utf-8') != text:
            problems.append(f'{path.relative_to(ROOT).as_posix()} is stale: run python tools/build_home_pages.py')
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--check', action='store_true', help='fail if generated files are stale')
    args = ap.parse_args()
    stale = []
    for path, text in outputs().items():
        old = path.read_text(encoding='utf-8') if path.exists() else None
        if old == text:
            continue
        stale.append(path.relative_to(ROOT).as_posix())
        if not args.check:
            path.write_text(text, encoding='utf-8')
    if args.check and stale:
        print('Stale (run python tools/build_home_pages.py):', ', '.join(stale), file=sys.stderr)
        sys.exit(1)
    print(('up to date' if not stale else 'wrote ' + ', '.join(stale)) if not args.check else 'home pages up to date')


if __name__ == '__main__':
    main()
