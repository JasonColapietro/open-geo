# Evidence guide

Use [demo.json](examples/demo.json) as a working example. Python 3.10+ includes everything needed. No model, package installation or API key is required for the script.

## Choose a source

- `--site` requests public HTML for one HTTPS origin on port 443. Start with the final preferred domain. The sampler requests robots.txt, tries one plain XML sitemap and visits up to 20 page candidates serially by default. Use `--limit 1` through `--limit 100`. Supply `--sales /path` repeatedly to put key pages first. It checks basic robots rules, conservatively skips wildcard exclusions, ignores outside origins and query links, caps individual responses at 2 MB and stops on rate limits. It cannot render JavaScript, interpret every robots extension or exhaust a sitemap index. Only point it at public, read-only pages you are authorized to sample.
- `--input` reads local JSON with `origin`, `pages` and optional `strategic` paths. Use complete HTML, including the head. Include the homepage for path analysis. A page needs `url` and `html` or a known non-200 `status`. Optional fields include `template`, `xRobots`, `rendered` (HTML string), numeric `status` and redirect `location`. Missing status stays unknown. Use one entry per URL. Add `captured` for the capture date. Existing Open GEO pages.json files work. The raw HTML checks are heuristic. Supply separately measured indexing and performance evidence to the agent.
- `--evidence` reads a second JSON object. Keys below replace their corresponding input fields. All are optional. Dates use YYYY-MM-DD. Use verified data, without credentials or personal client details.

| Field | What to provide |
|---|---|
| `search` | Array of page/query observations with `url`, `query`, `start`, `end`, `clicks`, `impressions`. Use comparable, prefiltered query data. Zero clicks on 100+ impressions is a review trigger. It proves neither lost sales nor ranking potential. |
| `answers` | One row per `date`, `engine`, `locale` and exact `prompt`, with `sources` as a list of cited HTTP(S) URLs. An empty array records a completed answer without citations. Omit failed requests. Use separate files for different run settings. |
| `competitors` | Array of known competitor website URLs. Counts use exact hostnames with a leading www removed. Each host counts once per answer. Only the two latest dates and identical questions, engines and locales enter the matched trend. See report.json for the exact cited links on missed questions. |
| `performance` | Array of verified findings with `url`, `date`, `device`, `opportunity` (include the measurement) and `resource`. The script groups your observations. It does not run Lighthouse. |
| `titles` | Map of path or URL to approved replacement text. Edits need exactly one simple title element. |

## Use the outputs

- **report.html** is a printable summary with up to ten issue groups. Use Print → Save as PDF. The two optional Suede links contain fixed campaign attribution. Opening the file sends nothing.
- **report.json** includes every group, page evidence, incoming links, schema types, citation counts and remaining issue counts for the proposed copy. Reach counts distinct URLs in each group. Order uses designated sales-page involvement, severity tier, sales URL count, total affected count and a stable rule ID. Missing observations never count as successful tests.
- **input.json** holds the captured source and optional evidence. Keep private.
- **proposed.json** and **change-NN.diff** appear only when edits are possible. The script stages supplied titles and simple quoted first-attribute links through one observed permanent redirect to a sampled same-origin 200 page. It skips ambiguous links, fragments and parameters. The diffs are previews against HTML captures, not deployable CMS patches. Discard the proposed copy to undo. Never deploy page snapshots directly.

To verify a local preview, rerun with `--input audit-02/proposed.json --out preview-check`. To verify a real release, repeat the original capture with a fresh output directory. Compare the same pages, prompts and time windows.
