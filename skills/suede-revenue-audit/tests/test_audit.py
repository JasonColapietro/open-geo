import json
from email.message import Message
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts'))
from audit import inspect
from crawl import crawl, public_ip
from evidence import citations
from report import render
from run import load, save
from source import url

SITE = 'https://harbor.test'


def result(data):
    report, _ = inspect(data)
    return {a['code']: a for a in report['actions']}


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.data = load(HERE / 'examples/demo.json')

    def test_order_and_counts(self):
        r, changes = inspect(self.data)
        self.assertEqual(r['actions'][0]['code'], 'noindex')
        self.assertEqual(r['actions'][0]['sales'], [SITE + '/lessons'])
        self.assertEqual(len(changes), 2)
        self.assertEqual(result(self.data)['title']['count'], 2)
        self.assertIn('0/381', str(result(self.data)['query']))
        self.assertEqual(len(r['inventory']), 3)

    def test_proposals_are_local_and_idempotent(self):
        original = json.dumps(self.data)
        with tempfile.TemporaryDirectory() as d, patch('socket.getaddrinfo', side_effect=AssertionError):
            out = Path(d) / 'preview'
            report = save(self.data, out)
            self.assertEqual(json.dumps(self.data), original)
            after = load(out / 'proposed.json')
            self.assertNotIn('redirect', report['previewCounts'])
            self.assertNotIn('title', report['previewCounts'])
            self.assertIn('noindex', result(after))
            self.assertIn('broken', result(after))
            self.assertFalse(inspect(after)[1])
            with self.assertRaises(FileExistsError):
                save(self.data, out)

    def test_matches_same_question_only(self):
        c = inspect(self.data)[0]['citations']
        self.assertEqual((c['n'], c['cited']), (2, 1))
        self.assertEqual(c['matched'], dict(date='2026-12-01', n=1, before=1, now=0))
        self.assertEqual(c['competitors'], {'rival.test': 1})
        self.assertEqual(c['gaps'][0]['competitors'], ['rival.test'])
        self.assertIn('https://rival.test/slide', c['gaps'][0]['sources'])

    def test_different_locale_and_lookalike_domains(self):
        rows = self.data['answers']
        rows[0]['locale'] = 'fr-FR'
        rows[2]['sources'] = ['https://harbor.test.example.org/a', 'https://harbor.test.example.org/b']
        c = citations(rows, SITE)
        self.assertIsNone(c['matched'])
        self.assertEqual(c['cited'], 0)
        self.assertEqual(dict(c['otherDomains'])['harbor.test.example.org'], 1)
        self.assertIsNone(citations([], SITE))

    def test_invalid_evidence_fails(self):
        rows = self.data['answers']
        with self.assertRaises(ValueError):
            citations(rows + rows, SITE)
        self.data['search'][0]['clicks'] = 999
        with self.assertRaises(ValueError):
            inspect(self.data)

    def test_no_fabricated_status_or_coverage(self):
        r, changes = inspect(dict(origin=SITE, strategic=['/missing'],
                                  pages=[dict(url='/', html='<a href="/absent">Go</a>')]))
        self.assertIsNone(r['inventory'][0]['status'])
        self.assertIn('unmeasured', r['notes'][0])
        self.assertNotIn('broken', [a['code'] for a in r['actions']])
        self.assertFalse(changes)

    def test_rendered_head_schema_and_header(self):
        d = dict(origin=SITE, pages=[dict(url='/', xRobots='NOINDEX, follow',
            html='<script type="application/ld+json">{</script><link rel="canonical" href="/away">',
            rendered='<h1>Lesson</h1>')], strategic=['/'])
        self.assertTrue({'canonical', 'noindex', 'schema', 'render'} <= result(d).keys())

    def test_unchanged_links(self):
        for code in [302, 307]:
            self.data['pages'][1]['status'] = code
            self.assertEqual(len(inspect(self.data)[1]), 1)
        self.data['pages'][1]['status'] = 301
        for link in ['<a href="/old#unit">', '<a href="/old" href="/old">',
                     '<a data-href="/old" href="/old">', '<script>"<a href=/old>"</script>']:
            self.data['pages'][0]['html'] = link
            self.assertEqual(len(inspect(self.data)[1]), 1)

    def test_unsafe_data_escaped_and_only_fixed_links(self):
        payload = '</title><script>alert(1)</script>'
        self.data['titles']['/lessons'] = payload
        self.data['answers'][1]['prompt'] = payload
        r, edits = inspect(self.data)
        html = render(r)
        self.assertNotIn('<script>', html)
        self.assertIn('&lt;script&gt;', html)
        self.assertNotIn('<script>', edits[-1][1])
        links = re.findall(r'<a [^>]*href="([^"]+)"', html)
        self.assertEqual(len(links), 2)
        self.assertTrue(links[0].startswith('https://suedeai.app/seo-audit?'))
        self.assertTrue(links[1].startswith('https://suedeai.agency/assessment?'))
        for link in links:
            self.assertIn('utm_source=open_geo', link)
            self.assertNotIn('harbor', link)

    def test_duplicate_or_external_pages_rejected(self):
        for u in ['/#test', '//other.test', 'https://user:pass@harbor.test/', 'javascript:alert(1)']:
            with self.assertRaises(ValueError):
                inspect(dict(origin=SITE, pages=[dict(url='/', html=''), dict(url=u, html='')]))
        self.assertIsNone(url('data:text/html,test'))

    def test_ten_actions_without_losing_evidence(self):
        self.data['pages'][3]['html'] = '<img src="x"><script type="application/ld+json">{</script>'
        r, _ = inspect(self.data)
        self.assertGreater(len(r['actions']), 10)
        self.assertEqual(render(r).count('<article>'), 10)


class SamplingTests(unittest.TestCase):
    def test_reject_nonpublic_addresses(self):
        for ip in ['127.0.0.1', '10.0.0.4', '169.254.169.254', '::1', '::ffff:127.0.0.1', 'fe80::a']:
            addresses = [(None, None, None, None, (x, 443)) for x in ('1.1.1.1', ip)]
            with patch('socket.getaddrinfo', return_value=addresses), self.assertRaises(ValueError):
                public_ip('example.org')

    def test_robots_sitemap_redirect_and_budget(self):
        hits = []
        def get(u):
            path = u[len(SITE):]
            hits.append(path)
            headers = Message()
            headers['Content-Type'] = 'text/html'
            if path == '/robots.txt':
                return 200, headers, 'User-agent: *\nDisallow: /hide\nCrawl-delay: 2'
            if path == '/sitemap.xml':
                return 200, headers, '<urlset><url><loc>https://harbor.test/blog</loc></url></urlset>'
            if path == '/offer':
                headers['Location'] = 'https://different.test/'
                return 301, headers, ''
            if path == '/':
                return 200, headers, '<a href="/hide">x</a><a href="/q?t">y</a><a href="/late">z</a>'
            return 200, headers, '<h1>Blog</h1>'
        delays = []
        data = crawl(SITE, ['/offer'], 4, get, delays.append)
        self.assertEqual(hits, ['/robots.txt', '/sitemap.xml', '/', '/offer', '/blog'])
        self.assertEqual(delays, [2] * 4)
        self.assertEqual(data['skipped'][0][0], SITE + '/hide')
        self.assertIn('queued', data['notes'][0])

    def test_fail_closed_and_stop_on_rate_limit(self):
        with self.assertRaises(ValueError):
            crawl(SITE, [], 2, lambda u: (403, Message(), ''), lambda x: None)
        def rate(u):
            return (404 if u.endswith(('txt','xml')) else 429, Message(), '')
        with self.assertRaisesRegex(ValueError, 'rate limit'):
            crawl(SITE, ['/offer'], 8, rate, lambda x: None)

    def test_conservative_wildcards_do_not_block_unrelated_pages(self):
        hits = []
        def get(u):
            hits.append(u)
            headers = Message()
            headers['Content-Type'] = 'text/html'
            if u.endswith('robots.txt'):
                return 200, headers, ('User-agent: *\nAllow: /\nDisallow: /*?q=\nDisallow: /*private$'
                                      '\nUser-agent: AnotherBot\nDisallow: /*')
            if u.endswith('.xml'):
                return 404, headers, ''
            return 200, headers, '<a href="/a/private">Private</a>'
        data = crawl(SITE, ['/offer'], 6, get, lambda x: None)
        self.assertEqual(len(data['pages']), 2)
        self.assertNotIn(SITE + '/a/private', hits)

    def test_do_not_request_unknown_targets(self):
        for u in ['http://harbor.test', 'https://harbor.test/?secret=x', 'https://user:pass@harbor.test']:
            with self.assertRaises(ValueError):
                crawl(u, [], 10, self.fail, self.fail)


if __name__ == '__main__':
    unittest.main()
