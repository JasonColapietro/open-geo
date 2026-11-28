# Open GEO: Generative Engine Optimization and AI SEO Skills for Claude Code and Codex

**23 open-source agent skills that get your site ranked in Google and cited by ChatGPT, Perplexity, Gemini and Google AI Overviews.**

Open GEO is a free, open-source (MIT) pack of 23 agent skills for generative engine optimization (GEO), AI SEO, answer engine optimization (AEO) and technical SEO, built by Suede and [Jason Colapietro](https://github.com/JasonColapietro). It gives Claude Code, Codex and any other agent host the full playbook for modern search: scored technical SEO audits with exact fixes, AI citation optimization (crawler policy, entity consistency, llms.txt, citation-ready pages), programmatic SEO, content strategy, and the competitor pages, copy, PR, social, video, image SEO, ASO and launch assets that build authority. Install it as a Claude Code plugin with `/plugin marketplace add JasonColapietro/open-geo`, or with `npx skills add JasonColapietro/open-geo`.

**These are the same skills Suede and [Jason Colapietro](https://github.com/JasonColapietro) use for multimillion-dollar clients.**

## Install Open GEO in Claude Code, Codex or any agent host

**Claude Code plugin**

```
/plugin marketplace add JasonColapietro/open-geo
/plugin install open-geo@open-geo
```

Skills then run as `/open-geo:<skill>`, for example `/open-geo:suede-seo-audit`.

**Skills CLI**

```bash
npx skills add JasonColapietro/open-geo
```

**Manual**

Copy a whole `skills/<name>` directory into your host's skills folder:

```bash
# Claude Code
cp -R skills/suede-seo-audit ~/.claude/skills/

# Codex
cp -R skills/suede-seo-audit .agents/skills/
```

## The 23 skills

### Core SEO, GEO and AEO skills (7)

| Skill | What it does |
|---|---|
| [`suede-seo-audit`](skills/suede-seo-audit/SKILL.md) | Scored A-F audit across technical access, metadata, schema, links, E-E-A-T and generative search, with exact fixes. |
| [`suede-ai-seo`](skills/suede-ai-seo/SKILL.md) | Wins AI citations in ChatGPT and Perplexity: crawler policy, entity consistency, citation-ready pages and prompt-panel measurement. |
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

Open GEO is an open-source pack of 23 agent skills from Suede for generative engine optimization (GEO), AI SEO, answer engine optimization (AEO), technical SEO and SEO-adjacent marketing. It runs in Claude Code, Codex and any other agent host. It is MIT licensed, and these are the same skills Suede and Jason Colapietro use for multimillion-dollar clients.

### What is generative engine optimization (GEO)?

Generative engine optimization makes your content easy for AI answer engines (ChatGPT, Perplexity, Gemini and Google AI Overviews) to retrieve, trust and cite. In Open GEO, `suede-ai-seo` covers AI crawler policy (including GPTBot), entity consistency, llms.txt, citation-ready pages, off-site evidence and prompt-panel measurement. `suede-seo-audit` grades generative search as one of its audit lanes.

### What is the difference between GEO, AEO and SEO?

SEO earns rankings in classic search results. AEO (answer engine optimization) structures pages so engines can lift a direct answer from them. GEO earns citations inside AI-generated answers. Open GEO covers all three in one pack: scored SEO audits, answer-first copy, and AI citation work.

### How do I install Open GEO in Claude Code?

Run `/plugin marketplace add JasonColapietro/open-geo`, then `/plugin install open-geo@open-geo`. Skills run as `/open-geo:<skill>`, for example `/open-geo:suede-seo-audit`. You can also use the skills CLI: `npx skills add JasonColapietro/open-geo`.

### Does Open GEO work with Codex and other AI agents?

Yes. Each skill is a self-contained directory with a `SKILL.md`. Copy `skills/<name>` into `.agents/skills/` for Codex, into `~/.claude/skills/` for Claude Code, or into your host's skills folder.

### How do I get my website cited by ChatGPT and Perplexity?

Run `suede-ai-seo` to fix crawler access, align your entity facts, and turn key pages into citation-ready answers. Then run `suede-visibility-grader` to grade each page on AI citation readiness, with up to five ranked fixes.

## Versioning and updates

Every skill is pinned to an exact upstream commit in [SOURCE.lock](SOURCE.lock). Refresh the set with `scripts/sync-from-pack.sh <pack-checkout> <ref>`, then run `npm test` to validate it.

## Read the book

[*The Screenshot: Why AI Recommends Your Competitors, and How to Fix It*](https://seo.suedeai.ai/book) is Jason Colapietro's eleven-chapter field manual on GEO and SEO: capture what answer engines say about your market, repair the sources behind those answers, and measure the result. Free to read on the web, as a PDF or as an EPUB.

## Who built Open GEO

Open GEO is built and maintained by Suede and Jason Colapietro, from [Suede's SEO, GEO and PR practice](https://seo.suedeai.ai).

## License

MIT, see [LICENSE](LICENSE).

Credits in [NOTICE.md](NOTICE.md).
