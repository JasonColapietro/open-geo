# Open GEO

Suede's open SEO and GEO skill pack: 23 agent skills that get your site found in search and cited by AI answer engines.

**These are the same skills Suede and [Jason Colapietro](https://github.com/JasonColapietro) use for multimillion-dollar clients.**

Open GEO gives Claude Code, Codex and any other agent host the full playbook for modern search. Audit and fix technical SEO, earn citations in ChatGPT, Perplexity, Gemini and Google AI Overviews, scale programmatic pages, plan content, and ship the copy, PR, social and launch assets that build authority. Each skill is a self-contained directory your agent loads on demand, with the method, references and exact fixes built in.

## Install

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

## Skills

### Core SEO and GEO

| Skill | What it does |
|---|---|
| [`suede-seo-audit`](skills/suede-seo-audit/SKILL.md) | Scored A-F audit across technical access, metadata, schema, links, E-E-A-T and generative search, with exact fixes. |
| [`suede-ai-seo`](skills/suede-ai-seo/SKILL.md) | Wins AI citations in ChatGPT and Perplexity: crawler policy, entity consistency, citation-ready pages and prompt-panel measurement. |
| [`suede-visibility-grader`](skills/suede-visibility-grader/SKILL.md) | Grades one page A-F on findability, clarity, CTA, proof, AI citation readiness and design, with up to five ranked fixes. |
| [`suede-programmatic-seo`](skills/suede-programmatic-seo/SKILL.md) | Builds pages at scale with source models, templates, unique value, internal links, sitemaps and phased rollout. |
| [`suede-content-strategy`](skills/suede-content-strategy/SKILL.md) | Decides what to publish, refresh or stop: pillars, topic clusters, AI answer gaps, cadence and KPIs. |
| [`suede-directory-submissions`](skills/suede-directory-submissions/SKILL.md) | Selects and sequences startup, SaaS, AI and MCP directory listings, tracking submissions and verified backlinks. |
| [`suede-analytics`](skills/suede-analytics/SKILL.md) | Sets up GA4, GTM, key events, consent, UTMs and search and AI channels with readback proof. |

### SEO-adjacent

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

## Staying current

Every skill is pinned to an exact upstream commit in [SOURCE.lock](SOURCE.lock). Refresh the set with `scripts/sync-from-pack.sh <pack-checkout> <ref>`, then run `npm test` to validate it.

## Built by Suede

Open GEO comes from [Suede's SEO, GEO and PR practice](https://seo.suedeai.ai).

## License

MIT, see [LICENSE](LICENSE).

Credits in [NOTICE.md](NOTICE.md).
