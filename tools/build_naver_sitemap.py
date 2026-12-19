"""Build the Naver Search Advisor sitemap (sitemap-naver.xml) from sitemap.xml.

    python tools/build_naver_sitemap.py          # write sitemap-naver.xml
    python tools/build_naver_sitemap.py --check  # exit 1 if missing, invalid or stale

Naver accepts only the plain Sitemap 0.9 elements (<loc>, <lastmod>, <changefreq>,
<priority>), so sitemap-naver.xml repeats every <url> of sitemap.xml in the same order
with those elements only, dropping the xhtml:hreflang links and video:video
extensions that Google understands. It is derived output: tools/build_home_pages.py
and tools/build_video_library.py rewrite it whenever they update sitemap.xml, and
tools/check_search_content.py refreshes and verifies it. Standard library only.
"""
import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITEMAP_NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'
KEEP = ('loc', 'lastmod', 'changefreq', 'priority')
NAVER_FILE = 'sitemap-naver.xml'
_URLSET = f'{{{SITEMAP_NS}}}urlset'
_URL = f'{{{SITEMAP_NS}}}url'


def _escape(value):
    return value.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def naver_sitemap_text(source):
    """Return sitemap-naver.xml text for the given sitemap.xml text."""
    root = ET.fromstring(source)
    if root.tag != _URLSET:
        raise SystemExit(f'sitemap.xml: unexpected root element {root.tag}')
    blocks = []
    for url in root.findall(_URL):
        loc = url.find(f'{{{SITEMAP_NS}}}loc')
        if loc is None or not (loc.text or '').strip():
            raise SystemExit('sitemap.xml: <url> entry without <loc>')
        lines = ['  <url>']
        for name in KEEP:
            el = url.find(f'{{{SITEMAP_NS}}}{name}')
            if el is not None and el.text and el.text.strip():
                lines.append(f'    <{name}>{_escape(el.text.strip())}</{name}>')
        lines.append('  </url>')
        blocks.append('\n'.join(lines))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="{SITEMAP_NS}">\n' + '\n'.join(blocks) + '\n</urlset>\n')


def write(root=ROOT, source=None):
    """Write sitemap-naver.xml from sitemap.xml (or the given sitemap text). True if changed."""
    if source is None:
        source = (root / 'sitemap.xml').read_text(encoding='utf-8')
    text = naver_sitemap_text(source)
    path = root / NAVER_FILE
    old = path.read_text(encoding='utf-8') if path.exists() else None
    if old == text:
        return False
    path.write_text(text, encoding='utf-8')
    return True


def verify(root=ROOT):
    """Problems with sitemap-naver.xml against sitemap.xml (empty list = OK)."""
    try:
        source = (root / 'sitemap.xml').read_text(encoding='utf-8')
        src_root = ET.fromstring(source)
    except (OSError, ET.ParseError) as error:
        return [f'sitemap.xml unreadable: {error}']
    if src_root.tag != _URLSET:
        return [f'sitemap.xml: unexpected root element {src_root.tag}']
    nav_path = root / NAVER_FILE
    if not nav_path.is_file():
        return [f'{NAVER_FILE} missing: run python tools/build_naver_sitemap.py']
    try:
        nav_root = ET.parse(nav_path).getroot()
    except ET.ParseError as error:
        return [f'{NAVER_FILE} invalid XML: {error}']
    problems = []
    if nav_root.tag != _URLSET:
        problems.append(f'{NAVER_FILE}: root element {nav_root.tag} is not Sitemap 0.9 urlset')
    src_locs = [el.text for el in src_root.findall(f'{_URL}/{{{SITEMAP_NS}}}loc')]
    nav_urls = nav_root.findall(_URL)
    nav_locs = [el.text for el in nav_root.findall(f'{_URL}/{{{SITEMAP_NS}}}loc')]
    if len(nav_urls) != len(src_locs):
        problems.append(f'{NAVER_FILE}: {len(nav_urls)} urls != sitemap.xml {len(src_locs)} urls')
    elif nav_locs != src_locs:
        problems.append(f'{NAVER_FILE}: <loc> list differs from sitemap.xml')
    allowed = {f'{{{SITEMAP_NS}}}{name}' for name in KEEP}
    for url in nav_urls:
        bad = [child.tag for child in url if child.tag not in allowed]
        if bad:
            problems.append(f'{NAVER_FILE}: non-standard element {bad[0]}')
            break
    if not problems:
        try:
            expected = naver_sitemap_text(source)
        except SystemExit as error:
            return [str(error)]
        if nav_path.read_text(encoding='utf-8') != expected:
            problems.append(f'{NAVER_FILE} is stale: run python tools/build_naver_sitemap.py')
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--check', action='store_true', help='fail if sitemap-naver.xml is missing, invalid or stale')
    args = ap.parse_args()
    if args.check:
        problems = verify()
        if problems:
            print('\n'.join(problems), file=sys.stderr)
            sys.exit(1)
        print(f'{NAVER_FILE} up to date')
        return
    print(f'wrote {NAVER_FILE}' if write() else f'{NAVER_FILE} up to date')


if __name__ == '__main__':
    main()
