"""python -m unittest discover -s tools/tests -p "test_home_pages.py" """
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_home_pages as homes  # noqa: E402


class HomePagesTest(unittest.TestCase):
    def test_language_homes_are_current_and_complete(self):
        self.assertEqual(homes.verify(), [])

    def test_every_home_lists_all_languages(self):
        links = homes.hreflang_links()
        for url in ('/', '/en/', '/zh-cn/', '/ja/', '/vi/'):
            self.assertIn(f'href="https://intro.wesco.works{url}"', links)
        self.assertIn('hreflang="x-default" href="https://intro.wesco.works/"', links)

    def test_detects_broken_or_stale_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            shutil.copy(homes.ROOT / 'index.html', tmp)
            shutil.copy(homes.ROOT / 'sitemap.xml', tmp)
            shutil.copy(homes.ROOT / 'sitemap-naver.xml', tmp)
            shutil.copytree(homes.ROOT / 'i18n', tmp / 'i18n')
            for folder in ('en', 'zh-cn', 'ja', 'vi'):
                (tmp / folder).mkdir()
                shutil.copy(homes.ROOT / folder / 'index.html', tmp / folder)
            old_root, homes.ROOT = homes.ROOT, tmp
            try:
                self.assertEqual(homes.verify(), [])
                page = tmp / 'en/index.html'
                page.write_text(page.read_text(encoding='utf-8').replace(
                    '<link rel="canonical" href="https://intro.wesco.works/en/">',
                    '<link rel="canonical" href="https://intro.wesco.works/">'), encoding='utf-8')
                vi = tmp / 'vi/index.html'
                vi.write_text(vi.read_text(encoding='utf-8').replace(
                    '<link rel="alternate" hreflang="ja" href="https://intro.wesco.works/ja/">\n', ''), encoding='utf-8')
                problems = '\n'.join(homes.verify())
                self.assertIn('en/index.html: canonical', problems)
                self.assertIn('vi/index.html: hreflang set', problems)
                self.assertIn('en/index.html is stale', problems)
            finally:
                homes.ROOT = old_root


if __name__ == '__main__':
    unittest.main()
