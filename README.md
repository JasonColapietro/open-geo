# Open GEO · SEO and AI visibility audits by Suede

**Which page should you fix first?** Mark the pages that sell, book or collect inquiries. Open GEO ranks the problems it can prove, shows affected URLs and checks proposed edits against a copy of your pages. Bring dated AI answers to see where buyers get a competitor’s link instead.

[Run the revenue audit](skills/suede-revenue-audit/SKILL.md) · [View the sample report (PDF)](examples/revenue-audit.pdf) · [Star Suede Skills](https://github.com/JasonColapietro/suede-creator-skills)

## Run a free audit

Use Python 3.10+ from a fresh checkout of the current branch. The demo runs offline with no account, email, API key or package install.

```bash
git clone --depth 1 https://github.com/JasonColapietro/open-geo.git
cd open-geo
python3 -B skills/suede-revenue-audit/scripts/run.py --input skills/suede-revenue-audit/examples/demo.json --out demo-report
```

Open `demo-report/report.html`. The fictional guitar school has a sales page marked `noindex` and a broken link to pricing. Compare the two proposed changes with the original. The indexing decision stays with the site owner.

For a public site you manage, replace the domain and the sales paths below. This samples up to 20 pages by default. Use a fresh output directory for each run. Keep reports private because they include page source and any supplied data.

```bash
python3 -B skills/suede-revenue-audit/scripts/run.py --site https://example.com/ --sales /services --sales /book --out site-report
```

**Paste this into your agent after installing the current skills**

> Use suede-revenue-audit on [URL]. Find the pages where people buy or book. Verify the biggest obstacle, show the affected URLs and preview the safest edits. Compare my AI citations with named competitors if I supplied answers. Give me the first ten fixes worth making, how to check each one and a printable report. Leave production untouched.

**Want help with the findings?** [Run client audits in Suede Agent Studio](https://suedeai.app/seo-audit?utm_source=open_geo&utm_medium=github&utm_campaign=revenue_audit&utm_content=studio) or [request a free assessment from Suede Agency](https://suedeai.agency/assessment?utm_source=open_geo&utm_medium=github&utm_campaign=revenue_audit&utm_content=agency) for managed SEO and GEO work. Your audit stays local.

## Vibe code anything. Ship it properly.

### The most important skill ever made.

**The Open Web Foundation** checks what a generated site usually ships without: indexing, structured data, server-rendered content, real 404s, labels, security headers, migrations, tests and CI. It scores what it can measure and lists what still needs a person.

Run the demo with Node.js 22 or later. It has no dependencies.

```bash
node skills/open-web-foundation/scripts/foundation.mjs scan --dir skills/open-web-foundation/examples/before --out foundation/before
node skills/open-web-foundation/scripts/foundation.mjs scan --dir skills/open-web-foundation/examples/after --out foundation/after
node skills/open-web-foundation/scripts/foundation.mjs compare --before foundation/before/report.json --after foundation/after/report.json
```

The demo site goes from 28 to 100 on the 15 checks measured in both runs. Scan your own site with `--url https://example.com --repo .`.

**Install the skill, then hand it the repair**

```bash
npx skills add JasonColapietro/open-geo --skill open-web-foundation
```

> Use open-web-foundation to audit this entire website. Identify and implement every applicable missing production website foundation. Preserve the existing design and functionality. Fix confirmed issues, run regression tests, verify improvements and report anything unresolved.

**Keep it fixed in CI**

```yaml
- uses: actions/checkout@v4
- run: npm ci && npm run build
- uses: JasonColapietro/open-geo/skills/open-web-foundation@main
  with:
    dir: dist
    fail-on: critical
```

[See every check](skills/open-web-foundation/references/checks.md) · [CI setup](skills/open-web-foundation/references/ci.md) · [Framework benchmarks](skills/open-web-foundation/references/benchmarks.md)

## Reproduce a release check

[Original quickstart](https://skills.suedeai.ai/open-geo/#quickstart) · [Suede Skills Directory listing](https://suedeai.directory/plugins/#open-geo) · [Previous release 0.1.1](https://github.com/JasonColapietro/open-geo/releases/tag/v0.1.1)

<picture>
  <source media="(max-width: 640px)" srcset="examples/noindex-demo-portrait.png">
  <img src="examples/noindex-demo.png" alt="Open GEO compared two HTML revisions of Suede’s retired /dav/ page. The noindex field changed from false to true.">
</picture>

### HTML comparison

Two public revisions of Suede’s `/dav/` page show what a release check can catch. Suede deliberately retired the variant. Open GEO compared the same URL before and after and found two changes in the source HTML.

| Field | Before | After | Audit finding |
|---|---|---|---|
| `noindex` | `false` | `true` | An HTML robots indexing restriction was introduced. |
| `robots` | Empty | `noindex, nofollow` | Source metadata changed; review the intended change. |

In a new working directory, use Git, Bash, curl and Node.js 22 or later. The script downloads two checksum-verified HTML snapshots and runs the audit locally. It prints the report and saves the inputs and output in a new temporary directory each time.

```bash
git clone --depth 1 --branch v0.1.1 https://github.com/JasonColapietro/open-geo.git
cd open-geo
curl -fsSL https://raw.githubusercontent.com/JasonColapietro/open-geo/e524a3230c10ba034dbdc53f588db9c49f9d0a26/examples/noindex-demo.sh -o noindex-demo.sh
bash noindex-demo.sh
```

[Read the demo script](examples/noindex-demo.sh).

### Compare training and search access

[Reproduce the crawler policy table](examples/crawler-policy/README.md) from two snapshots of the same 1,000 domains. The example separates GPTBot and OAI-SearchBot rules and shows why equal sample sizes can hide a change in which sites were readable.

The audit reads saved HTML. Search Console and a dated sample of engine answers provide the separate evidence you need for indexing, traffic and citation claims. [Inspect the original site change](https://github.com/JasonColapietro/suede-creator-skills/commit/54442bc0dbff0b017bc5c8109c723d0779bb7365).

## Install in an agent

The revenue audit ships on the default branch. If your installation is pinned to v0.1.1, use a fresh checkout above or update your plugin. In Claude Code use `/open-geo:suede-revenue-audit`. In Codex use `$suede-revenue-audit`.

Viewing the page source and running this demo require no model account. Using an agent interactively requires your own configured session.

### Claude Code

Run these shell commands with Claude Code installed. Open a fresh session and ask `/open-geo:suede-seo-audit` to review a page or supplied HTML.

```bash
claude plugin marketplace add JasonColapietro/open-geo
claude plugin install open-geo@open-geo
claude plugin list
```

### Codex

Run this in the project you want to audit. The Skills CLI adds all 24 folders under `.agents/skills/`. Start Codex in that directory and ask `$suede-seo-audit` to review the supplied HTML.

```bash
npx --yes skills@1.9.1 add JasonColapietro/open-geo --agent codex --skill '*' -y
```

## Start here by job

- **Audit a site change.** Give [`suede-seo-audit`](skills/suede-seo-audit/SKILL.md) two HTML inventories. Review the changed fields, identify the person responsible for the release and decide whether each change was intentional.
- **Improve a page around a real query.** Give [`suede-copy`](skills/suede-copy/SKILL.md) the URL, the exact query from a dated search export and the reader’s task. Ask for a revised title, H1 and opening answer, then inspect the changes against the source.
- **Check visibility in search and AI answers.** Give [`suede-ai-seo`](skills/suede-ai-seo/SKILL.md) a dated prompt panel with the answers and cited URLs. Compare it with search performance for the same page and period. Keep missing observations marked unmeasured.

## The 24 skills

### Core SEO, GEO and AEO skills (9)

| Skill | What it does |
|---|---|
| [`suede-revenue-audit`](skills/suede-revenue-audit/SKILL.md) | Ranks sales-page issues, compares cited competitors and produces a printable report and staged edits. |
| [`open-web-foundation`](skills/open-web-foundation/SKILL.md) | Scans twelve production areas, repairs the gaps with framework recipes and proves the change with a before-and-after score. |
| [`suede-seo-audit`](skills/suede-seo-audit/SKILL.md) | Scored A-F audit across technical access, metadata, schema, links, E-E-A-T and generative search, with exact fixes. |
| [`suede-ai-seo`](skills/suede-ai-seo/SKILL.md) | Reviews evidence for AI citations on a fixed prompt panel, including crawler policy, entity consistency, citation-ready pages and prompt-panel measurement. |
| [`suede-visibility-grader`](skills/suede-visibility-grader/SKILL.md) | Grades one page A-F on findability, clarity, CTA, proof, AI citation readiness and design, with up to five ranked fixes. |
| [`suede-programmatic-seo`](skills/suede-programmatic-seo/SKILL.md) | Builds pages at scale with source models, templates, unique value, internal links, sitemaps and phased rollout. |
| [`suede-content-strategy`](skills/suede-content-strategy/SKILL.md) | Decides what to publish, refresh or stop: pillars, topic clusters, AI answer gaps, cadence and KPIs. |
| [`suede-directory-submissions`](skills/suede-directory-submissions/SKILL.md) | Selects and sequences startup, SaaS, AI and MCP directory listings, tracking submissions and verified backlinks. |
| [`suede-analytics`](skills/suede-analytics/SKILL.md) | Sets up GA4, GTM, key events, consent, UTMs and search and AI channels with readback proof. |

### SEO-adjacent skills (15): competitor pages, copy, PR, social, video, image SEO and ASO

| Skill | What it does |
|---|---|
| [`suede-competitors`](skills/suede-competitors/SKILL.md) | Writes alternative and versus pages from verified evidence, with fair comparisons and search-ready structure. |
| [`suede-competitor-profiling`](skills/suede-competitor-profiling/SKILL.md) | Profiles named competitors on positioning, pricing, product, reviews, search and AI visibility from public evidence. |
| [`suede-copy`](skills/suede-copy/SKILL.md) | Writes and sharpens conversion copy and explainers with answer-first SEO/AEO and a 70-point ship score. |
| [`suede-ship-copy`](skills/suede-ship-copy/SKILL.md) | Produces one high-stakes public draft with parallel research, claim audits, adversarial review and an evidence record. |
| [`suede-site-alchemy`](skills/suede-site-alchemy/SKILL.md) | Turns landing and product pages into measured conversion paths: hero, proof, CTAs, pricing and experiments. |
| [`suede-free-tools`](skills/suede-free-tools/SKILL.md) | Scopes calculators, graders and generators tied to your product, with an indexable tool page and schema. |
| [`suede-lead-magnets`](skills/suede-lead-magnets/SKILL.md) | Designs lead magnets: format, gating, an indexable companion page, delivery and a measurement plan. |
| [`suede-public-relations`](skills/suede-public-relations/SKILL.md) | Builds earned-media angles, media lists, pitches and press kits that feed search and AI citations. |
| [`suede-newsroom`](skills/suede-newsroom/SKILL.md) | Runs an AI editorial pipeline with six role contracts, a campaign record and performance feedback. |
| [`suede-social`](skills/suede-social/SKILL.md) | Plans, audits and drafts organic social: platform mix, calendars, short-video scripts, social search and listening. |
| [`suede-video`](skills/suede-video/SKILL.md) | Plans and produces marketing video: scripts, storyboards, programmatic rendering, export specs and video-search metadata. |
| [`suede-image`](skills/suede-image/SKILL.md) | Produces Open Graph images, heroes and social graphics with layout, rights, export sizes and image SEO. |
| [`suede-aso`](skills/suede-aso/SKILL.md) | Optimizes App Store listings: keywords, title, subtitle, description and screenshot fields from real evidence. |
| [`suede-marketing-loops`](skills/suede-marketing-loops/SKILL.md) | Turns repeatable marketing work, like a weekly ranking watch, into a complete loop spec with state and stop rules. |
| [`suede-product-marketing`](skills/suede-product-marketing/SKILL.md) | Builds versioned product marketing context: ICP, positioning, objections, customer language, proof and entity facts. |

`NOT FOR` routes that name skills outside this set resolve in the full [Suede creator skills pack](https://github.com/JasonColapietro/suede-creator-skills).

## FAQ

### What is Open GEO?

Suede maintains 24 skills for technical SEO, answer engine optimization (AEO), generative engine optimization (GEO) and related publishing work. The repository includes the instructions, supporting files and source-review tools under the [MIT license](LICENSE).

### What is generative engine optimization (GEO)?

Generative engine optimization makes your content easy for AI answer engines (ChatGPT, Perplexity, Gemini and Google AI Overviews) to retrieve, trust and cite. In Open GEO, `suede-ai-seo` covers AI crawler policy (including GPTBot), entity consistency, llms.txt, citation-ready pages, off-site evidence and prompt-panel measurement. `suede-seo-audit` grades generative search as one of its audit lanes.

### What is the difference between GEO, AEO and SEO?

SEO helps search engines crawl and understand a page. AEO helps readers and answer engines extract an answer. GEO examines how generative engines describe a topic and which sources they cite. Open GEO covers all three in one pack: scored SEO audits, answer-first copy, and AI citation work.

### How do I install Open GEO in Claude Code?

See the [Claude Code installation commands](#install-in-an-agent). After installing, invoke the audit with `/open-geo:suede-seo-audit`.

### How do I use one skill in a Codex project?

Use the project install below, then start a fresh Codex session in the same directory and name the skill in your prompt. Keep each complete skill folder together so reference files and scripts resolve. [Go to compatibility and installation](#install-in-an-agent).

### How do I get my website cited by ChatGPT and Perplexity?

Run `suede-ai-seo` to fix crawler access, align your entity facts, and turn key pages into citation-ready answers. Then run `suede-visibility-grader` to grade each page on AI citation readiness, with up to five ranked fixes.

## Versioning and updates

The revenue audit and The Open Web Foundation are maintained in this repository and listed in [LOCAL_SKILLS](LOCAL_SKILLS). Open GEO has its own [version](VERSION) and [release history](CHANGELOG.md). Each remaining skill is pinned to an exact upstream commit in [SOURCE.lock](SOURCE.lock). Refresh the set with `scripts/sync-from-pack.sh <pack-checkout> <ref>`, then run `npm test` with Node 22+ and Python 3.10+ to validate it.

## Read the book

[*The Screenshot: Why AI Recommends Your Competitors, and How to Fix It*](https://suedeai.ai/seo/book) is Jason Colapietro's eleven-chapter field manual on GEO and SEO: capture what answer engines say about your market, repair the sources behind those answers, and measure the result. Reading the chapters and downloading the PDF or EPUB requires a verified email.

## Who built Open GEO

Open GEO is built and maintained by Suede and Jason Colapietro, from [Suede's SEO, GEO and PR practice](https://suedeai.agency/).

## License

MIT, see [LICENSE](LICENSE).

Credits in [NOTICE.md](NOTICE.md).
