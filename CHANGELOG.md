# Changelog

All notable changes to Open GEO are documented in this file. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses
[Semantic Versioning](https://semver.org/).

## 0.2.0 — Unreleased

### Added

- [The Open Web Foundation](skills/open-web-foundations/SKILL.md) scans a live URL, a build folder or a
  repository across twelve production areas. It ships a zero-dependency scanner, repair recipes for seven
  stacks, before-and-after comparison and a GitHub Action.
- [Suede Revenue Audit](skills/suede-revenue-audit/SKILL.md) brings a local HTML report,
  optional public HTTPS sampling, search and citation comparisons, and reviewable edits.
- Open GEO maintains this workflow in [LOCAL_SKILLS](LOCAL_SKILLS). Pack refreshes
  continue to verify and replace only upstream entries in [SOURCE.lock](SOURCE.lock).

## 0.1.1 — 2026-11-27

### Changed

- LICENSE names Suede as the copyright holder (MIT terms unchanged).
- README, plugin and marketplace descriptions lead with GEO, AI SEO and AEO
  search terms, add an FAQ, note client use, and link the book
  *The Screenshot*.

## 0.1.0 — 2026-11-27

### Added

- 23 original SEO, GEO, AEO and SEO-adjacent agent skills under `skills/`, vendored from
  [JasonColapietro/suede-creator-skills](https://github.com/JasonColapietro/suede-creator-skills)
  and pinned to pack commit `b94c9717` (v0.19.4) in `SOURCE.lock`.
- Core SEO/GEO skills (7):
  - `suede-seo-audit`
  - `suede-ai-seo`
  - `suede-visibility-grader`
  - `suede-programmatic-seo`
  - `suede-content-strategy`
  - `suede-directory-submissions`
  - `suede-analytics`
- SEO-adjacent skills (16):
  - `suede-competitors`
  - `suede-competitor-profiling`
  - `suede-copy`
  - `suede-ship-copy`
  - `suede-site-alchemy`
  - `suede-free-tools`
  - `suede-lead-magnets`
  - `suede-public-relations`
  - `suede-newsroom`
  - `suede-social`
  - `suede-video`
  - `suede-image`
  - `suede-aso`
  - `suede-marketing-loops`
  - `suede-launch-packaging`
  - `suede-product-marketing`
- Claude Code plugin marketplace (`.claude-plugin/marketplace.json`) and plugin
  manifest (`.claude-plugin/plugin.json`) publishing the `open-geo` plugin.
- Validator and CI workflow that check the skill set and manifests.
- Sync script that refreshes `skills/` from the pinned pack commit.
