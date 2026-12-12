"""Optional, dated search and citation evidence. No external calls."""
from collections import Counter, defaultdict
from datetime import date
from urllib.parse import urlsplit
from source import url


def label(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Expected a non-empty label')
    return value.strip()


def day(text):
    return date.fromisoformat(label(text)).isoformat()


def host(address):
    if not url(address):
        raise ValueError('Expected an absolute public citation URL')
    return urlsplit(address).hostname.lower().removeprefix('www.')


def citations(rows, root, competitors=()):
    owner = host(root)
    if not isinstance(competitors, (list, tuple)):
        raise ValueError('Supply competitor site URLs as a list')
    peers = {host(c) for c in competitors}
    if owner in peers:
        raise ValueError('Remove the audited host from competitors')
    periods = defaultdict(dict)
    sources = {}
    for row in rows:
        key = tuple(label(row[k]) for k in ('engine', 'locale', 'prompt'))
        stamp = day(row['date'])
        if key in periods[stamp] or not isinstance(row['sources'], list):
            raise ValueError('Supply one sources array per prompt, engine, locale and date')
        periods[stamp][key] = {host(s) for s in row['sources']}
        sources[stamp, key] = sorted(set(row['sources']))
    if not periods:
        return None
    dates = sorted(periods)
    latest = periods[dates[-1]]
    gaps, rivals = [], Counter()
    for key, domains in sorted(latest.items()):
        rivals.update(sorted(domains - {owner}))
        if owner not in domains and domains:
            gaps.append(dict(zip(('engine', 'locale', 'prompt'), key), domains=sorted(domains),
                             competitors=sorted(domains & peers), sources=sources[dates[-1], key]))
    matched = None
    if len(dates) > 1:
        earlier = periods[dates[-2]]
        keys = sorted(earlier.keys() & latest.keys())
        if keys:
            matched = dict(date=dates[-2], n=len(keys), before=sum(owner in earlier[k] for k in keys),
                           now=sum(owner in latest[k] for k in keys))
    return dict(date=dates[-1], n=len(latest), cited=sum(owner in v for v in latest.values()),
                matched=matched, otherDomains=rivals.most_common(), gaps=gaps,
                competitors={h: rivals[h] for h in sorted(peers)})


def search(rows, resolve):
    out, seen = [], set()
    for row in rows:
        address = resolve(row['url'])
        start, end = day(row['start']), day(row['end'])
        query = label(row['query'])
        key = address, query, start, end
        clicks, impressions = row['clicks'], row['impressions']
        if (key in seen or end < start or type(clicks) is not int or type(impressions) is not int
                or not 0 <= clicks <= impressions or not impressions):
            raise ValueError('Invalid or duplicate page/query period')
        seen.add(key)
        out.append(dict(url=address, query=query, start=start, end=end, clicks=clicks,
                        impressions=impressions, ctr=round(100 * clicks / impressions, 2)))
    return sorted(out, key=lambda x: (-x['impressions'], x['ctr'], x['url'], x['query']))
