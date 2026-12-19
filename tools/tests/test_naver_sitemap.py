"""python -m unittest discover -s tools/tests -p "test_naver_sitemap.py" """
import shutil
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_home_pages as homes  # noqa: E402
import build_naver_sitemap as naver  # noqa: E402


class NaverSitemapTest(unittest.TestCase):
    def test_generated_file_matches_sitemap_xml(self):
        self.assertEqual(naver.verify(), [])
        source = (naver.ROOT / 'sitemap.xml').read_text(encoding='utf-8')
        self.assertEqual(naver.naver_sitemap_text(source), (naver.ROOT / 'sitemap-naver.xml').read_text(encoding='utf-8'))

    def test_standard_elements_only_and_same_urls(self):
        ns = f'{{{naver.SITEMAP_NS}}}'
        src_root = ET.parse(naver.ROOT / 'sitemap.xml').getroot()
        nav_root = ET.parse(naver.ROOT / 'sitemap-naver.xml').getroot()
        self.assertEqual(nav_root.tag, ns + 'urlset')
        src_locs = [el.text for el in src_root.findall(ns + 'url/' + ns + 'loc')]
        nav_urls = nav_root.findall(ns + 'url')
        self.assertEqual([el.findtext(ns + 'loc') for el in nav_urls], src_locs)
        allowed = {ns + name for name in naver.KEEP}
        for url in nav_urls:
            self.assertTrue({child.tag for child in url} <= allowed, url.findtext(ns + 'loc'))
        self.assertNotIn('xhtml', (naver.ROOT / 'sitemap-naver.xml').read_text(encoding='utf-8'))
        self.assertNotIn('video:', (naver.ROOT / 'sitemap-naver.xml').read_text(encoding='utf-8'))

    def test_detects_stale_missing_and_extra_elements(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            shutil.copy(naver.ROOT / 'sitemap.xml', tmp / 'sitemap.xml')
            shutil.copy(naver.ROOT / 'sitemap-naver.xml', tmp / 'sitemap-naver.xml')
            self.assertEqual(naver.verify(tmp), [])
            previous = naver.naver_sitemap_text((tmp / 'sitemap.xml').read_text(encoding='utf-8'))
            extra = ('  <url>\n    <loc>https://intro.wesco.works/new/</loc>\n  </url>\n</urlset>\n')
            (tmp / 'sitemap.xml').write_text((tmp / 'sitemap.xml').read_text(encoding='utf-8').replace('</urlset>\n', extra), encoding='utf-8')
            self.assertIn('urls !=', '\n'.join(naver.verify(tmp)))
            self.assertTrue(naver.write(tmp))
            self.assertEqual(naver.verify(tmp), [])
            current = (tmp / 'sitemap-naver.xml').read_text(encoding='utf-8')
            (tmp / 'sitemap-naver.xml').write_text(current.replace('    <priority>1.0</priority>\n', '', 1), encoding='utf-8')
            self.assertIn('stale', '\n'.join(naver.verify(tmp)))
            (tmp / 'sitemap-naver.xml').write_text(previous, encoding='utf-8')
            self.assertIn('urls !=', '\n'.join(naver.verify(tmp)))
            (tmp / 'sitemap-naver.xml').unlink()
            self.assertIn('missing', '\n'.join(naver.verify(tmp)))

    def test_home_page_build_outputs_naver_sitemap(self):
        files = homes.outputs()
        self.assertIn(naver.ROOT / 'sitemap-naver.xml', files)
        self.assertEqual(files[naver.ROOT / 'sitemap-naver.xml'], naver.naver_sitemap_text(files[naver.ROOT / 'sitemap.xml']))
        self.assertEqual(naver.verify(), [])


if __name__ == '__main__':
    unittest.main()
