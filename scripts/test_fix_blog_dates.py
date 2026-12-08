import json
import unittest
from fix_blog_dates import normalize,publication_dates,LD

class DatesTests(unittest.TestCase):
    def test_first_published(self):
        rows={'publishes':[{'date':'2026-12-07T00:00:00+00:00','slugs':['x']},{'date':'2026-07-08T01:00:00+00:00','slugs':['x']}]}
        self.assertEqual(publication_dates(rows)['x'][:10],'2026-07-08')
    def test_idempotent_and_prose_untouched(self):
        text='<script type="application/ld+json">{"@type":"Article","datePublished":"2026-12-07","dateModified":"2026-12-07"}</script><div class="hero-badge"><span class="dot"></span>knok jobradar · live<span class="pill">Updated 2026-12-07</span></div><div class="byline"><span>knok</span><span class="sep">·</span><span>Updated 2026-12-07</span></div><p>As of July 2026, 100 jobs.</p>'
        out=normalize(text,'2026-07-08T00:00:00+00:00')
        self.assertEqual(out,normalize(out,'2026-07-08T00:00:00+00:00'))
        self.assertIn('As of July 2026, 100 jobs.',out)
        self.assertNotIn('Updated 2026-12-07',out)
        self.assertNotIn('dateModified',out)
        self.assertIn('Published 2026-07-08',out)
    def test_unknown_dates_not_invented(self):
        out=normalize('<script type="application/ld+json">{"@type":"Article","datePublished":"2026-12-07"}</script>')
        self.assertNotIn('datePublished',out)
    def test_explicit_revision(self):
        out=normalize('<script type="application/ld+json">{"@type":"Article"}</script>','2026-07-08','2026-12-07')
        self.assertEqual(json.loads(LD.search(out)[2])['dateModified'],'2026-12-07')

if __name__=='__main__': unittest.main()
