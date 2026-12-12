"""Inspect supplied HTML. Keep offsets for narrow, reviewable edits."""
import json
import re
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, urldefrag


def url(value, base=''):
    if not isinstance(value, str) or not value.strip() or any(ord(c) < 32 for c in value):
        return None
    try:
        p = urlsplit(urldefrag(urljoin(base, value.strip())).url)
        if (p.scheme not in ('http', 'https') or not p.hostname or p.username is not None
                or p.password is not None or '\\' in p.netloc or ' ' in p.netloc):
            return None
        host = p.hostname.lower()
        if ':' in host:
            host = '[' + host + ']'
        if p.port is not None and p.port != (443 if p.scheme == 'https' else 80):
            host += ':' + str(p.port)
        return p._replace(netloc=host, path=p.path or '/').geturl()
    except ValueError:
        return None


def origin(u):
    p = urlsplit(u)
    return f'{p.scheme}://{p.netloc}'


class Page(HTMLParser):
    def __init__(self, row):
        super().__init__()
        self.row = row
        self.address = row['url']
        self.base = self.address
        self.titles, self.h1, self.descriptions, self.canonicals = [], [], [], []
        self.links, self.robots, self.schema, self.invalid = [], [], set(), 0
        self.title_spans, self.images, self.text = [], [], []
        self.anchor = self.capture = self.skip = None
        self.start = 0
        html = row.get('html', '')
        self.offsets = [0] + [m.end() for m in re.finditer('\n', html)]
        self.feed(html)
        self.close()
        for a in self.links:
            a['target'] = url(a['href'], self.base)
        self.canonicals = [url(c, self.base) for c in self.canonicals]

    def position_in_html(self):
        line, col = self.getpos()
        return self.offsets[line-1] + col

    def handle_starttag(self, tag, attrs):
        a = {k: v or '' for k, v in attrs}
        rel = a.get('rel', '').lower().split()
        if self.skip:
            return
        if tag in ('script', 'style', 'template', 'noscript'):
            self.skip = tag
            self.is_schema = tag == 'script' and a.get('type', '').lower().split(';')[0].strip() == 'application/ld+json'
            self.script = []
        elif tag == 'base' and a.get('href'):
            self.base = url(a['href'], self.address) or self.address
        elif tag in ('title', 'h1'):
            self.capture, self.parts = tag, []
            self.start = self.position_in_html() + len(self.get_starttag_text())
        elif tag == 'meta':
            name = a.get('name', '').lower()
            if name in ('robots', 'googlebot'):
                self.robots.append(a.get('content', ''))
            elif name == 'description':
                self.descriptions.append(a.get('content', '').strip())
        elif tag == 'link' and 'canonical' in rel:
            self.canonicals.append(a.get('href'))
        elif tag == 'a' and a.get('href'):
            self.anchor = dict(href=a['href'], text='', follow='nofollow' not in rel,
                               offset=self.position_in_html(), raw=self.get_starttag_text(),
                               simple=len([k for k, _ in attrs if k == 'href']) == 1)
            self.links.append(self.anchor)
        elif tag == 'img':
            self.images.append(a)
            if self.anchor:
                self.anchor['text'] += a.get('alt', '')

    def handle_data(self, data):
        if self.skip:
            if self.is_schema:
                self.script.append(data)
            return
        if self.capture:
            self.parts.append(data)
        if self.anchor:
            self.anchor['text'] += data
        if self.capture != 'title':
            self.text.append(data)

    def handle_endtag(self, tag):
        if self.skip:
            if self.skip == tag:
                if self.is_schema:
                    try:
                        self.types(json.loads(''.join(self.script)))
                    except (ValueError, RecursionError):
                        self.invalid += 1
                self.skip = None
            return
        if tag == 'a':
            self.anchor = None
        if tag == self.capture:
            value = ' '.join(''.join(self.parts).split())
            if tag == 'title':
                self.titles.append(value)
                self.title_spans.append((self.start, self.position_in_html()))
            else:
                self.h1.append(value)
            self.capture = None

    def types(self, data):
        if isinstance(data, dict):
            names = data.get('@type', [])
            for name in names if isinstance(names, list) else [names]:
                if isinstance(name, str):
                    self.schema.add(name)
            self.types(data.get('@graph', []))
        elif isinstance(data, list):
            for item in data:
                self.types(item)
