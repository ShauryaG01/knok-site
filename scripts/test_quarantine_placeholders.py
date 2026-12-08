import unittest
from quarantine_placeholders import quarantine_html,quarantine_sitemap

class PlaceholderTests(unittest.TestCase):
    def test_only_exact_slugs(self):
        text='<head></head><a href="/blog/name-software-engineer-interview.html">bad</a><a href="/blog/namecheap-software-engineer-interview.html">real</a>'
        result=quarantine_html(text,'name-software-engineer-interview')
        self.assertIn('noindex,follow',result);self.assertNotIn('>bad<',result);self.assertIn('>real<',result)
        self.assertNotIn('noindex',quarantine_html(text,'namecheap-software-engineer-interview'))
    def test_sitemap_only_exact_targets(self):
        text='<urlset><url><loc>https://knok.work/blog/name-qa-engineer-interview.html</loc></url><url><loc>https://knok.work/blog/unknown-worlds-software-engineer-interview.html</loc></url></urlset>'
        result=quarantine_sitemap(text)
        self.assertNotIn('name-qa',result);self.assertIn('unknown-worlds',result)
    def test_replaces_existing_robots(self):
        result=quarantine_html('<head><meta name="robots" content="index,follow"></head>','how-to-get-hired-at-name')
        self.assertEqual(result.count('name="robots"'),1)
        self.assertIn('noindex,follow',result)
