import json
import unittest
from pathlib import Path

from fix_homepage_metadata import normalize_homepage


class HomepageMetadataTests(unittest.TestCase):
    def test_html_hydration_and_navigation(self):
        flight = json.dumps('{"rel":"canonical","href":"/map"}')
        html = ('<link rel="canonical" href="/map"/><meta property="og:url" content="/map"/>'
                '<a href="/map">Map</a><script>' + flight + '</script>')
        fixed = normalize_homepage(html)
        self.assertIn('<link rel="canonical" href="https://knok.work/"/>', fixed)
        self.assertIn('<meta property="og:url" content="https://knok.work/"/>', fixed)
        self.assertIn('<a href="/map">Map</a>', fixed)
        self.assertIn(json.dumps('{"rel":"canonical","href":"https://knok.work/"}'), fixed)
        self.assertEqual(normalize_homepage(fixed), fixed)

    def test_actual_export_is_supported(self):
        html = (Path(__file__).resolve().parents[1] / "output/index.html").read_text()
        fixed = normalize_homepage(html)
        self.assertEqual(normalize_homepage(fixed), fixed)
        self.assertNotIn('\\"rel\\":\\"canonical\\",\\"href\\":\\"/map\\"', fixed)
        self.assertNotIn('\\"property\\":\\"og:url\\",\\"content\\":\\"/map\\"', fixed)

    def test_unknown_or_ambiguous_metadata_fails_closed(self):
        for html in ('<h1>Missing</h1>', '<link rel="canonical" href="https://example.com/"/>',
                     '<link rel="canonical" href="/map"/>' * 2):
            with self.assertRaises(ValueError):
                normalize_homepage(html)


if __name__ == "__main__":
    unittest.main()
