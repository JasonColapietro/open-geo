#!/usr/bin/env python3
"""Open GEO revenue audit. Python 3.10+, standard library only."""
import argparse
from copy import deepcopy
import http.client
import json
from pathlib import Path
import sys

from audit import inspect
from crawl import crawl
from report import render
from source import url


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def save(data, out):
    report, changes = inspect(data)
    after = deepcopy(data)
    changed = {u: html for u, html, _ in changes}
    for row in after['pages']:
        u = url(row['url'], report['origin'] + '/')
        if u in changed:
            row['html'] = changed[u]
    if changes:
        after.pop('titles', None)
        preview, _ = inspect(after)
        report['previewCounts'] = {a['code']: a['count'] for a in preview['actions']}
    out.mkdir(mode=0o700, exist_ok=False)
    write(out / 'input.json', data)
    write(out / 'report.json', report)
    (out / 'report.html').write_text(render(report), encoding='utf-8')
    if changes:
        write(out / 'proposed.json', after)
        for i, (address, _, diff) in enumerate(changes, 1):
            (out / f'change-{i:02}.diff').write_text(address + '\n' + diff, encoding='utf-8')
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument('--input', help='Offline JSON inventory')
    source.add_argument('--site', help='Public HTTPS start URL to sample')
    p.add_argument('--sales', action='append', help='Priority URL or path, repeatable')
    p.add_argument('--limit', type=int, default=20, help='Page budget for --site (1 to 100)')
    p.add_argument('--evidence', help='Optional JSON with search, answers, performance, competitors or titles')
    p.add_argument('--out', required=True, type=Path, help='New directory with an existing parent')
    args = p.parse_args()
    if args.out.exists() or not args.out.parent.is_dir():
        p.error('Choose a new directory with an existing parent')
    if not 1 <= args.limit <= 100:
        p.error('Use --limit between 1 and 100')
    try:
        evidence = load(args.evidence) if args.evidence else {}
        if not isinstance(evidence, dict) or set(evidence) - {'search', 'answers', 'performance', 'titles', 'competitors'}:
            raise ValueError('Unexpected evidence fields')
        if args.site:
            data = crawl(args.site, args.sales or [], args.limit)
        else:
            data = load(args.input)
            if args.sales:
                data['strategic'] = args.sales
        data.update(evidence)
        r = save(data, args.out)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, http.client.HTTPException) as exc:
        p.error(f'Check source and input format. {exc}')
    print(f"{r['measured']} URLs · {len(r['actions'])} issue groups · {len(r['staged'])} staged pages")
    for i, a in enumerate(r['actions'][:10], 1):
        print(f"{i}. {a['title']} ({a['count']}) — {next(iter(a['evidence']))}")
    print('Open', args.out / 'report.html')


if __name__ == '__main__':
    main()
