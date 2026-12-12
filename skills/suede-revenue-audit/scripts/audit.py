"""Group observed problems, rank by sales relevance and produce staged edits."""
from collections import defaultdict, deque
from difflib import unified_diff
from html import escape, unescape
import re

from evidence import citations, day, label, search
from source import Page, origin, url

# Impact tiers are editorial triage, never estimated dollars or ranking predictions.
RULES = {
    'http': (5, 'Restore unavailable pages', 'Restore the intended content or map a retired URL to its closest replacement.', 'Fetch again and check the final status and destination.'),
    'noindex': (5, 'Confirm indexing intent', 'For a public offer, remove the blocking robots directive at its source. Keep deliberate exclusions.', 'Check the response header and rendered head, then inspect the URL in Search Console.'),
    'canonical': (4, 'Resolve canonical conflicts', 'Choose the preferred live URL. Align the head, sitemap and internal links with it.', 'Inspect the canonical in source and the Google-selected URL separately.'),
    'broken': (4, 'Repair internal links', 'Replace the broken destination with a working equivalent or remove the link.', 'Follow the exact link from its source and confirm the expected page opens.'),
    'render': (4, 'Check content that appears after rendering', 'Serve the main heading and offer in the initial HTML where practical.', 'Compare fresh source with rendered HTML on this template.'),
    'discovery': (4, 'Connect sales pages to the site', 'Add a descriptive link from a related, reachable category or service page.', 'Recrawl from the homepage and verify a followable path.'),
    'title': (3, 'Give each page a distinct title', 'Use one title describing the specific offer and audience. Supply approved wording to stage a replacement.', 'Compare the new title against the other sampled pages.'),
    'redirect': (2, 'Link directly to final destinations', 'Verify intent and replace redirecting internal links with their final working URLs.', 'Follow each new link and confirm a direct successful response.'),
    'heading': (2, 'Review the main heading', 'Put the buyer’s task in a clear visible heading and check the outline.', 'Read the rendered heading order on mobile.'),
    'schema': (2, 'Repair invalid JSON-LD', 'Correct the JSON syntax in the emitting template. Preserve verified facts and reviews.', 'Parse the new block and validate the relevant schema type.'),
    'performance': (3, 'Investigate mobile performance', 'Inspect the named resource in a mobile trace and fix the measured delay or shift.', 'Repeat the same measurement on the same template and device.'),
    'description': (1, 'Write a useful search snippet', 'Summarize the offer, supporting proof and next step in one specific description.', 'Inspect the updated head and monitor query clicks separately.'),
    'alt': (1, 'Review images missing alt attributes', 'Describe meaningful images. Use an empty alt attribute for decorative ones.', 'Check the rendered accessible name.'),
    'query': (3, 'Investigate search demand with no clicks', 'Check the actual results for this query, intent and position before changing the page title or offer.', 'Compare clicks for this exact page and query over equivalent periods.'),
}


def inspect(data):
    root = url(data['origin'])
    if not root:
        raise ValueError('Supply a valid origin')
    root = origin(root)
    def resolve(value):
        u = url(value, root + '/')
        if not u or origin(u) != root:
            raise ValueError('Page addresses must share the site origin')
        return u
    if not isinstance(data.get('strategic', []), list):
        raise ValueError('Provide strategic as a list')
    strategic = {resolve(u) for u in data.get('strategic', [])}
    rows, pages = {}, {}
    notes = list(data.get('notes', []))
    if not data['pages']:
        raise ValueError('Supply at least one page')
    for row in data['pages']:
        u = resolve(row['url'])
        if u in rows:
            raise ValueError('Duplicate URL ' + u)
        status = row.get('status')
        if status is not None and (type(status) is not int or not 100 <= status <= 599):
            raise ValueError('Invalid HTTP status')
        rows[u] = dict(row, url=u)
        if 'html' in row and status in (None, 200):
            pages[u] = Page(rows[u])
        elif not status or status == 200:
            raise ValueError('Missing HTML for ' + u)
    for u in sorted(strategic - rows.keys()):
        notes.append('Priority page unmeasured — ' + u)
    if not strategic:
        notes.append('No sales pages marked. Priority uses issue severity only.')
    panel = citations(data.get('answers', []), root, data.get('competitors', []))
    searches = search(data.get('search', []), resolve)
    findings, graph, titles = defaultdict(dict), defaultdict(set), defaultdict(list)
    incoming, edits, inventory = defaultdict(set), defaultdict(list), []
    def add(code, u, fact):
        facts = findings[code].setdefault(u, [])
        if fact not in facts:
            facts.append(fact)
    for u, row in rows.items():
        status = row.get('status')
        if status and status >= 400:
            add('http', u, f'HTTP {status}')
        elif u in strategic and status and 300 <= status < 400:
            add('canonical', u, f"Priority URL redirects to {row.get('location') or 'unknown'}")
    replacements = {resolve(k): label(v) for k, v in data.get('titles', {}).items()}
    if replacements.keys() - pages.keys():
        raise ValueError('A title edit needs a measured HTML page')
    for u, p in pages.items():
        row = rows[u]
        if len(p.titles) != 1 or not p.titles[0]:
            add('title', u, f'Title elements with text: {sum(bool(x) for x in p.titles)} of {len(p.titles)}')
        else:
            titles[p.titles[0].casefold()].append(u)
        if u in replacements and len(p.title_spans) == 1:
            start, end = p.title_spans[0]
            if '<' not in row['html'][start:end]:
                edits[u].append((start, end, escape(replacements[u], quote=False)))
        if not any(p.descriptions):
            add('description', u, 'No nonempty description found')
        if len(p.h1) != 1 or not p.h1[0]:
            add('heading', u, f'Nonempty H1s: {sum(bool(h) for h in p.h1)} of {len(p.h1)}')
        if 'rendered' in row and not any(p.h1) and any(Page(dict(row, html=row['rendered'])).h1):
            add('render', u, 'H1 present only in supplied rendered snapshot')
        directives = p.robots + [row.get('xRobots', '')]
        for value in directives:
            if re.search(r'(?:^|[,:\s])(noindex|none)(?:$|[,\s])', value, re.I):
                add('noindex', u, 'Review directive and crawler scope: ' + value)
        if len(p.canonicals) > 1 or (p.canonicals and (not p.canonicals[0] or
                (u in strategic and p.canonicals[0] != u) or
                (rows.get(p.canonicals[0], {}).get('status') or 0) >= 300)):
            add('canonical', u, 'Canonical targets: ' + str(p.canonicals))
        if p.invalid:
            add('schema', u, f'{p.invalid} unparseable JSON-LD block(s)')
        missing = sum('alt' not in img for img in p.images)
        if missing:
            add('alt', u, f'{missing} image(s) without alt')
        for a in p.links:
            target = a['target']
            if not target or target == u or origin(target) != root:
                continue
            if a['follow']:
                graph[u].add(target)
                incoming[target].add(u)
            dest = rows.get(target, {})
            code = dest.get('status') or 0
            anchor = ' '.join(a['text'].split()) or '(empty)'
            if code >= 400:
                add('broken', u, f'{anchor} → {target} · HTTP {code}')
            elif code in (301, 302, 303, 307, 308):
                final = url(dest.get('location'), target)
                add('redirect', u, f'{anchor} → {target} · {code} → {final or "unknown"}')
                if (code in (301, 308) and final in pages and rows[final].get('status') == 200
                        and a['simple'] and not any(c in a['href'] or c in final for c in '?#')
                        and final != u and p.base == u):
                    # Only replace a quoted href in first attribute position. Never touch scripts or text.
                    match = re.match(r"""<a\s+href\s*=\s*(["'])(.*?)\1""", a['raw'], re.I | re.S)
                    if match and unescape(match[2]) == a['href']:
                        edits[u].append((a['offset'] + match.start(2), a['offset'] + match.end(2), escape(final)))
    for same in titles.values():
        if len(same) > 1:
            for u in same:
                add('title', u, f'Same title on {len(same)} pages: {pages[u].titles[0]}')
    depth, queue = {}, deque()
    if root + '/' in pages:
        depth[root + '/'] = 0
        queue.append(root + '/')
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            if v in pages and v not in depth:
                depth[v] = depth[u] + 1
                queue.append(v)
    for u, p in pages.items():
        if u in strategic and depth and (u not in depth or depth[u] > 3):
            add('discovery', u, f'Sampled links from home: {depth.get(u, "no direct HTML path found")}')
        inventory.append(dict(url=u, template=p.row.get('template', 'unspecified'), title=p.titles,
                              h1=p.h1, schema=sorted(p.schema), depth=depth.get(u),
                              incoming=sorted(incoming[u]), status=p.row.get('status')))
    for metric in data.get('performance', []):
        add('performance', resolve(metric['url']), ' · '.join([day(metric['date']), label(metric['device']),
            label(metric['opportunity']), label(metric['resource'])]))
    for r in searches:
        if r['impressions'] >= 100 and r['clicks'] == 0:
            add('query', r['url'], f"{r['query']} · 0/{r['impressions']} clicks/impressions · {r['start']} – {r['end']}")
    for u in replacements:
        if len(pages[u].title_spans) == 1 and '<' not in rows[u]['html'][slice(*pages[u].title_spans[0])]:
            continue
        notes.append('Title replacement needs manual review — ' + u)
    actions = []
    for code, evidence in findings.items():
        weight, title, fix, verify = RULES[code]
        sales = sorted(strategic.intersection(evidence))
        evidence = {k: evidence[k] for k in sorted(evidence, key=lambda u: (u not in strategic, u))}
        actions.append(dict(code=code, title=title, tier=weight, fix=fix, verify=verify,
                            sales=sales, count=len(evidence), evidence=evidence))
    actions.sort(key=lambda a: (-int(bool(a['sales'])), -a['tier'], -len(a['sales']), -a['count'], a['code']))
    changes = []
    for u, operations in edits.items():
        before = after = rows[u]['html']
        for i, j, value in sorted(operations, reverse=True):
            after = after[:i] + value + after[j:]
        if before != after:
            changes.append((u, after, ''.join(unified_diff((before+'\n').splitlines(True),
                (after+'\n').splitlines(True), 'before.html', 'after.html', n=1))))
    return dict(origin=root, sample=data.get('sample', False), captured=data.get('captured'),
                synthetic=data.get('synthetic', False), strategic=sorted(strategic), inventory=inventory,
                measured=len(rows), notes=notes, skipped=data.get('skipped', []), search=searches,
                citations=panel, actions=actions, staged=[x[0] for x in changes]), changes
