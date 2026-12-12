"""Optional small, serial public HTTPS sample. Offline audits never call this."""
from collections import deque
from datetime import datetime, timezone
from fnmatch import fnmatchcase
import http.client
import ipaddress
import re
import socket
import ssl
import time
from urllib.parse import quote, urlsplit, unquote
from urllib.robotparser import RobotFileParser
import xml.etree.ElementTree as ET

from source import Page, origin, url

BOT = 'SuedeOpenGEO'
LIMIT = 2_000_000


def public_ip(host):
    # Pin the validated address. TLS still verifies the requested hostname.
    addresses = [ipaddress.ip_address(a[4][0]) for a in socket.getaddrinfo(
        host, 443, type=socket.SOCK_STREAM)]
    if not addresses or any(not ip.is_global or ip.is_multicast or ip.is_reserved or
                            getattr(ip, 'ipv4_mapped', None) or
                            (ip.version == 6 and (ip.sixtofour or ip.teredo or
                             ip in ipaddress.ip_network('64:ff9b::/96')))
                            for ip in addresses):
        raise ValueError('Public HTTPS hosts only')
    return str(addresses[0])


class Connection(http.client.HTTPSConnection):
    def connect(self):
        raw = socket.create_connection((public_ip(self.host), 443), timeout=self.timeout)
        self.sock = self._context.wrap_socket(raw, server_hostname=self.host)


def request(address):
    p = urlsplit(address)
    if p.scheme != 'https' or p.port is not None or not p.hostname or '%' in p.hostname:
        raise ValueError('Use standard HTTPS')
    con = Connection(p.hostname, timeout=8, context=ssl.create_default_context())
    try:
        con.request('GET', quote(p.path, safe="/%:@-._~!$&'()*+,="),
                    headers={'User-Agent': BOT + '/1.0', 'Accept-Encoding': 'identity'})
        response = con.getresponse()
        headers = response.headers
        data = response.read(LIMIT + 1)
        if len(data) > LIMIT or headers.get('Content-Encoding', 'identity') != 'identity':
            raise ValueError('Oversized or compressed response')
        return response.status, headers, data.decode(headers.get_content_charset() or 'utf-8', 'replace')
    finally:
        con.close()


def crawl(start, money, limit, get=request, pause=time.sleep):
    start = url(start)
    if not start or not start.startswith('https://') or urlsplit(start).query:
        raise ValueError('Start with a public HTTPS URL without parameters')
    root = origin(start)
    queue, seen, pages, skipped = deque(), set(), [], []
    notes = []
    def add(u, required=False):
        address = url(u, root + '/')
        p = urlsplit(address or '')
        if (not address or origin(address) != root or p.query or '?' in str(u)
                or re.search(r'/(?:logout|signout|delete|unsubscribe|cart|checkout|admin|account|login|wp-admin)(?:/|$)', unquote(p.path), re.I)
                or re.search(r'\.(?:pdf|zip|png|jpe?g|gif|svg|webp|mp4|mp3|css|js|xml|gz)$', p.path, re.I)):
            if required:
                raise ValueError('Use same-origin public page paths without queries')
            return
        if address not in seen and len(seen) < 5000:
            queue.append(address)
            seen.add(address)
    add(start, True)
    for path in money:
        add(path, True)
    add(root + '/')
    status, _, body = get(root + '/robots.txt')
    if status not in (200, 404, 410) or (status == 200 and '<html' in body.lower()):
        raise ValueError('Cannot establish robots policy. Use saved HTML instead.')
    robots = RobotFileParser()
    lines = body.splitlines() if status == 200 else []
    robots.parse(lines)
    # Honor additional matching exclusions even when a prefix Allow comes first.
    # Ignore rules addressed only to unrelated bots. Treat ? as literal.
    extra, agents, in_rules = [], set(), False
    for line in lines:
        key, _, value = line.partition('#')[0].partition(':')
        key, value = key.strip().lower(), value.strip()
        if key == 'user-agent':
            if in_rules:
                agents.clear()
            agents.add(value.lower())
            in_rules = False
        elif key in ('allow', 'disallow'):
            in_rules = True
            if key == 'disallow' and value and agents.intersection(('*', BOT.lower())):
                pattern = unquote(value).replace('[', '[[]').replace('?', '[?]')
                extra.append(pattern[:-1] if pattern.endswith('$') else pattern + '*')
    def allowed(u):
        path = unquote(urlsplit(u).path)
        return robots.can_fetch(BOT, u) and not any(fnmatchcase(path, pat) for pat in extra)
    rate = robots.request_rate(BOT)
    delay = max(1, robots.crawl_delay(BOT) or 0, rate.seconds / max(rate.requests, 1) if rate else 0)
    if delay > 15:
        raise ValueError('Crawl delay exceeds this sampler’s budget. Supply saved pages.')
    sitemap = next((url(s) for s in robots.site_maps() or [] if url(s) and origin(url(s)) == root
                    and not urlsplit(s).query), root + '/sitemap.xml')
    if allowed(sitemap):
        try:
            pause(delay)
            code, _, xml = get(sitemap)
            if code in (429, 503):
                raise ValueError('Rate limited. Stop and retry later.')
            if code == 200 and '<!DOCTYPE' not in xml.upper():
                doc = ET.fromstring(xml)
                if doc.tag.endswith('urlset'):
                    for loc in doc.findall('{*}url/{*}loc'):
                        add(loc.text)
                else:
                    notes.append('Sitemap index or unknown format. Supply additional priority URLs.')
            else:
                notes.append('No usable sitemap sampled.')
        except (ET.ParseError, OSError, http.client.HTTPException, LookupError):
            notes.append('Sitemap could not be read.')
    else:
        notes.append('Sitemap excluded by detected robots rules.')
    while queue and len(pages) + len(skipped) < limit:
        address = queue.popleft()
        if not allowed(address):
            skipped.append([address, 'Robots exclusion or conservative wildcard match'])
            continue
        pause(delay)
        try:
            code, headers, html = get(address)
            row = {'url': address, 'status': code}
            if code in (429, 503):
                skipped.append([address, f'HTTP {code} — service unavailable or rate limit'])
                notes.append('Stopped on a rate limit or service interruption.')
                break
            if code in (401, 403):
                skipped.append([address, f'HTTP {code} — access restricted'])
                continue
            if code in (301, 302, 303, 307, 308):
                row['location'] = url(headers.get('Location'), address)
                add(row['location'])
            elif code == 200:
                if headers.get_content_type() not in ('text/html', 'application/xhtml+xml'):
                    skipped.append([address, 'Non-HTML'])
                    continue
                row.update(html=html, xRobots=', '.join(headers.get_all('X-Robots-Tag', [])))
                for a in Page(row).links:
                    add(a['target'])
            pages.append(row)
        except (OSError, ValueError, LookupError, http.client.HTTPException) as exc:
            skipped.append([address, type(exc).__name__])
    if queue:
        notes.append(f'{len(queue)} queued URLs left unvisited.')
    if not pages:
        raise ValueError('No pages measured. ' + (skipped[0][1] if skipped else 'Check crawl scope.'))
    return dict(origin=root, pages=pages, strategic=money, skipped=skipped, notes=notes,
                captured=datetime.now(timezone.utc).isoformat(), sample=True)
