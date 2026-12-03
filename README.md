# Open GEO: SEO, GEO and AEO skills for reviewing a site

Catch a page that picked up a `noindex` directive before you sign off a release. Suede’s Open GEO gives SEO leads 23 skills for inspecting site changes, improving pages and reviewing evidence from AI answers.

**[Install Open GEO and run the audit](https://skills.suedeai.ai/open-geo/#quickstart)** · [Suede Skills Directory listing](https://suedeai.directory/plugins/#open-geo) · [Release 0.1.1](https://github.com/JasonColapietro/open-geo/releases/tag/v0.1.1)

Suede maintains all 23 Open GEO skills in its main skills repository. [Star Suede Skills](https://github.com/JasonColapietro/suede-creator-skills).

<picture>
  <source media="(max-width: 640px)" srcset="examples/noindex-demo-portrait.png">
  <img src="examples/noindex-demo.png" alt="Open GEO compared two HTML revisions of Suede’s retired /dav/ page. The noindex field changed from false to true.">
</picture>

## Quickstart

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

The audit reads saved HTML. Search Console and a dated sample of engine answers provide the separate evidence you need for indexing, traffic and citation claims. [Inspect the original site change](https://github.com/JasonColapietro/suede-creator-skills/commit/54442bc0dbff0b017bc5c8109c723d0779bb7365).

## Install in an agent

Viewing the page source and running this demo require no model account. Using an agent interactively requires your own configured session.

### Claude Code

Run these shell commands with Claude Code installed. Open a fresh session and ask `/open-geo:suede-seo-audit` to review a page or supplied HTML.

```bash
claude plugin marketplace add JasonColapietro/open-geo
claude plugin install open-geo@open-geo
claude plugin list
```

### Codex

Run this in the project you want to audit. The Skills CLI adds all 23 folders under `.agents/skills/`. Start Codex in that directory and ask `$suede-seo-audit` to review the supplied HTML.

```bash
npx --yes skills@1.9.1 add JasonColapietro/open-geo --agent codex --skill '*' -y
```

## Start here by job

- **Audit a site change.** Give [`suede-seo-audit`](skills/suede-seo-audit/SKILL.md) two HTML inventories. Review the changed fields, identify the person responsible for the release and decide whether each change was intentional.
- **Improve a page around a real query.** Give [`suede-copy`](skills/suede-copy/SKILL.md) the URL, the exact query from a dated search export and the reader’s task. Ask for a revised title, H1 and opening answer, then inspect the changes against the source.
- **Check visibility in search and AI answers.** Give [`suede-ai-seo`](skills/suede-ai-seo/SKILL.md) a dated prompt panel with the answers and cited URLs. Compare it with search performance for the same page and period. Keep missing observations marked unmeasured.

## The 23 skills

### Core SEO, GEO and AEO skills (7)

| Skill | What it does |
|---|---|
| [`suede-seo-audit`](skills/suede-seo-audit/SKILL.md) | Scored A-F audit across technical access, metadata, schema, links, E-E-A-T and generative search, with exact fixes. |
| [`suede-ai-seo`](skills/suede-ai-seo/SKILL.md) | Reviews evidence for AI citations on a fixed prompt panel, including crawler policy, entity consistency, citation-ready pages and prompt-panel measurement. |
| [`suede-visibility-grader`](skills/suede-visibility-grader/SKILL.md) | Grades one page A-F on findability, clarity, CTA, proof, AI citation readiness and design, with up to five ranked fixes. |
| [`suede-programmatic-seo`](skills/suede-programmatic-seo/SKILL.md) | Builds pages at scale with source models, templates, unique value, internal links, sitemaps and phased rollout. |
| [`suede-content-strategy`](skills/suede-content-strategy/SKILL.md) | Decides what to publish, refresh or stop: pillars, topic clusters, AI answer gaps, cadence and KPIs. |
| [`suede-directory-submissions`](skills/suede-directory-submissions/SKILL.md) | Selects and sequences startup, SaaS, AI and MCP directory listings, tracking submissions and verified backlinks. |
| [`suede-analytics`](skills/suede-analytics/SKILL.md) | Sets up GA4, GTM, key events, consent, UTMs and search and AI channels with readback proof. |

### SEO-adjacent skills (16): competitor pages, copy, PR, social, video, image SEO, ASO and launch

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
| [`suede-launch-packaging`](skills/suede-launch-packaging/SKILL.md) | Packages software releases: README, release notes, install commands, proof links and clean-install verification. |
| [`suede-product-marketing`](skills/suede-product-marketing/SKILL.md) | Builds versioned product marketing context: ICP, positioning, objections, customer language, proof and entity facts. |

`NOT FOR` routes that name skills outside this set resolve in the full [Suede creator skills pack](https://github.com/JasonColapietro/suede-creator-skills).

## FAQ

### What is Open GEO?

Suede maintains 23 skills for technical SEO, answer engine optimization (AEO), generative engine optimization (GEO) and related publishing work. The repository includes the instructions, supporting files and source-review tools under the [MIT license](LICENSE).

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

The skill cards describe the upstream Suede Skills release. Open GEO has its own [version](VERSION) and [release history](CHANGELOG.md). Every skill is pinned to an exact upstream commit in [SOURCE.lock](SOURCE.lock). Refresh the set with `scripts/sync-from-pack.sh <pack-checkout> <ref>`, then run `npm test` to validate it.

## Read the book

[*The Screenshot: Why AI Recommends Your Competitors, and How to Fix It*](https://suedeai.ai/seo/book) is Jason Colapietro's eleven-chapter field manual on GEO and SEO: capture what answer engines say about your market, repair the sources behind those answers, and measure the result. Reading the chapters and downloading the PDF or EPUB requires a verified email.

## Who built Open GEO

Open GEO is built and maintained by Suede and Jason Colapietro, from [Suede's SEO, GEO and PR practice](https://suedeai.agency/).

## License

MIT, see [LICENSE](LICENSE).

Credits in [NOTICE.md](NOTICE.md).
