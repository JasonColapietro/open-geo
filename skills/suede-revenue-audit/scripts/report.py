"""A printable report. No scripts, tracking pixels, remote fonts or embedded source HTML."""
from html import escape
from urllib.parse import urlsplit


def e(value):
    return escape(str(value))


CSS = """
*{box-sizing:border-box}body{margin:0;background:#f5f4ee;color:#142e2b;font:16px/1.5 system-ui,sans-serif}
main{max-width:1020px;margin:auto;padding:30px clamp(16px,4vw,42px);overflow-wrap:anywhere}
header,footer,.row{display:flex;justify-content:space-between;gap:14px;align-items:center;flex-wrap:wrap}
header,footer{border-bottom:1px solid #b4bfb6;padding:12px 0;font-size:14px}
.brand{letter-spacing:-1px;font-size:23px;font-weight:800}small,.label{font:700 12px/1.6 monospace;letter-spacing:1px;text-transform:uppercase}
h1,h2,h3,p{margin:0}h1{font:normal clamp(32px,6vw,60px)/1.08 Georgia,serif;letter-spacing:-.035em;margin:10px 0 18px}
h2{font-size:25px;letter-spacing:-.7px;margin:36px 0 12px}h3{font-size:19px}
.hero{padding:34px 0 25px}.hero p{max-width:650px;font-size:18px}
.band,.options,.pair{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.band{background:#143a33;color:#f6ffef;border-radius:14px;padding:24px}.band strong{display:block;font:44px/1.1 Georgia;color:#c8ef8b}
article,.box{border:1px solid #cdd6cd;background:white;border-radius:12px;padding:20px;margin:10px 0;break-inside:avoid}
article h3{display:flex;gap:12px;align-items:baseline}b{color:#126052}.num{font:17px monospace;color:#537c6b}
.fact{border-left:3px solid #98c56d;padding-left:14px;margin:15px 0}.url,summary{font-size:14px;color:#335c50}summary{cursor:pointer}
.pair,.options{grid-template-columns:1fr 1fr}.pair small{display:block;color:#3a655b}.muted,footer{font-size:14px;color:#435d54}
li+li,p+p{margin-top:6px}ul{padding-left:20px}.options .box{display:flex;flex-direction:column;gap:12px}
a{display:block;background:#153c34;color:white;text-decoration:none;padding:12px 16px;border-radius:8px;text-align:center;font-weight:650;margin-top:auto}
.options .box:last-child a{background:#cdf393;color:#143a33}a:hover{text-decoration:underline}
.demo{background:#ffe1ac;padding:8px;text-align:center}.label{color:#347562}
@media(max-width:640px){.options,.pair{grid-template-columns:1fr}.band{padding:16px;gap:9px;font-size:13px}.band strong{font-size:32px}article,.box{padding:15px}.row{gap:6px}}
@media print{body{background:white;font-size:11pt}main{padding:0}.band,a,.options .box:last-child a{color:#142e2b;background:white;border:1px solid}.band strong{color:inherit}h2{break-after:avoid}.options{break-inside:avoid}a:after{content:attr(data-site);display:block;font-size:10pt}}
"""


def action(a, number):
    details = list(a['evidence'].items())
    u, facts = details[0]
    other = ''.join(f'<li>{e(address)} · {e(f)}</li>' for address, items in details for f in items)
    expand = f'<details><summary>All observations</summary><ul>{other}</ul></details>' if sum(len(v) for _, v in details) > 1 else ''
    return f"""<article><div class="row"><h3><span class="num">{number:02}</span>{e(a['title'])}</h3>
    <small>URLs {a['count']} · Sales {len(a['sales'])}</small></div>
    <div class="fact"><div class="url">{e(u)}</div>{e(facts[0])}{expand}</div>
    <div class="pair"><div><small>Fix</small>{e(a['fix'])}</div><div><small>Verify</small>{e(a['verify'])}</div></div></article>"""


def panel(c):
    if not c:
        return '<div class="box">Unmeasured. Save dated answers and their source URLs for the same buyer questions, engines and markets.</div>'
    change = 'No matching earlier sample.'
    if c['matched']:
        m = c['matched']
        change = (f"Matched sample · {m['before']}/{m['n']} answers on {m['date']} "
                  f"and {m['now']}/{m['n']} on {c['date']}.")
    domains = ', '.join(f'{e(h)} ({n})' for h, n in c['otherDomains'][:6]) or 'None observed'
    peers = ', '.join(f'{e(h)} ({n}/{c["n"]})' for h, n in c['competitors'].items())
    benchmark = f'<p><b>Named competitors</b> · {peers}</p>' if peers else ''
    gaps = ''.join(f"<li><b>{e(g['prompt'])}</b> · {e(g['engine'])} / {e(g['locale'])}<br>{e(', '.join(g['domains']))}</li>" for g in c['gaps'][:5])
    extra = f'<h3>Questions where other sites got the citation</h3><ul>{gaps}</ul><p>Check the cited pages for original data or comparisons buyers need. Retest the same questions after updating your page.</p>' if gaps else ''
    return f"""<div class="box"><p><b>{c['cited']} of {c['n']} supplied answers cited this host on {c['date']}.</b> {change}</p>
        {benchmark}<p>Other sources by answer count · {domains}</p><p class="muted">A cited domain may be a publisher or directory. Confirm competitors separately.</p></div>{extra}"""


def render(r):
    host = e(urlsplit(r['origin']).hostname)
    actions = r['actions']
    sales = len({u for a in actions for u in a['sales']})
    hero = 'No flags in the supplied checks' if not actions else e(actions[0]['title'])
    intro = 'Check missing evidence before drawing conclusions.'
    if actions:
        first = actions[0]
        intro = f"Start with {e(next(iter(first['evidence'])))}. {e(first['fix'])}"
    cards = ''.join(action(a, i) for i, a in enumerate(actions[:10], 1))
    if len(actions) > 10:
        cards += f"<p>See report.json for {len(actions)-10} additional issue groups.</p>"
    search = ''.join(f"""<li><b>{e(s['query'])}</b> · {s['clicks']} clicks from {s['impressions']} impressions
        ({s['ctr']}%)<br><span class="url">{e(s['url'])} · {s['start']} – {s['end']}</span></li>""" for s in r['search'][:5])
    search = f'<ul>{search}</ul>' if search else 'Unmeasured. Supply dated page and query counts to identify missed clicks.'
    notes = list(r['notes']) + [' · '.join(item) for item in r['skipped']]
    notes = ''.join(f'<li>{e(n)}</li>' for n in notes)
    demo = '<div class="demo"><small>Demo · fictional business and observations</small></div>' if r['synthetic'] else ''
    mode = 'Public HTTPS sample' if r['sample'] else 'Supplied evidence'
    staged = f"<p>{len(r['staged'])} page previews saved locally. Review the changes before applying them.</p>" if r['staged'] else ''
    if r['staged'] and 'previewCounts' in r:
        cleared = [a['title'] for a in actions if a['code'] not in r['previewCounts']]
        if cleared:
            staged += '<p>Flags absent from the edited copy · ' + e(' / '.join(cleared)) + '</p>'
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer">
    <meta name="robots" content="noindex"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
    <title>{host} · Open GEO revenue audit</title><style>{CSS}</style></head>
    <body><main>{demo}<header><span class="brand">Suede / Open GEO</span><span>{host} &nbsp; · &nbsp; {mode}</span></header>
    <section class="hero"><div class="label">SEO &amp; AI visibility &nbsp; / &nbsp; First action</div><h1>{hero}</h1><p>{intro}</p></section>
    <div class="band"><div><strong>{r['measured']}</strong>URLs reviewed</div><div><strong>{sales}</strong>Sales pages flagged</div>
    <div><strong>{len(actions)}</strong>Issue groups</div></div>
    <h2>What to fix first</h2><p class="muted">Sales pages come first, then severity and reach. Counts reflect this sample only.</p>
    {cards}{staged}<h2>Search demand</h2><div class="box">{search}</div>
    <h2>AI citations</h2>{panel(r['citations'])}
    <h2>Scope and gaps</h2><p>{len(r['inventory'])} HTML pages · {len(r['strategic'])} designated sales URLs · {e(r['captured'] or 'No capture time supplied')}</p>
    <p>Source checks alone cannot establish Google indexing, rankings or business results. Confirm trust signals, mobile layout and indexing with independent evidence.</p>
    <ul>{notes}</ul>
    <h2>Who will own the next check?</h2><p>Keep running Open GEO locally for free, or choose how Suede can help.</p>
    <div class="options"><section class="box"><small>Run it yourself</small><h3>Suede Agent Studio</h3>
    <p>Check another site, turn findings into client work and manage follow-ups in one place.</p>
    <a data-site="suedeai.app/seo-audit" href="https://suedeai.app/seo-audit?utm_source=open_geo&amp;utm_medium=report&amp;utm_campaign=revenue_audit&amp;utm_content=studio">Run a Studio audit →</a></section>
    <section class="box"><small>Have us handle it</small><h3>Suede Agency</h3>
    <p>Get a free assessment of where buyers find competitors. Ask Suede to plan, implement and verify the fixes.</p>
    <a data-site="suedeai.agency/assessment" href="https://suedeai.agency/assessment?utm_source=open_geo&amp;utm_medium=report&amp;utm_campaign=revenue_audit&amp;utm_content=agency">Request an assessment →</a></section></div>
    <footer>Open GEO by Suede · The report stays local. Neither link submits your audit.</footer></main></body></html>"""
