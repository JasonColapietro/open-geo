# Can a site block training while allowing search?

On December 3, 2026, 103 of 497 readable robots.txt files disallowed GPTBot at the root. Of those 103, 48 left OAI-SearchBot unblocked and 55 disallowed both. That distinction matters when a publisher wants to restrict model training and keep appearing in search.

The [AI search statistics](https://suedeai.agency/research/ai-search-statistics) give the individual counts. This example counts the overlap from the same [two public snapshots](https://suedeai.ai/blog/ai-crawler-access-index). The sample covers the first 1,000 domains on [Tranco PY96J](https://tranco-list.eu/list/PY96J), including infrastructure domains. A recorded policy only describes the root URL. To check whether requests actually reached a site, [verify the crawler in server logs](https://suedeai.agency/guides/verify-ai-crawlers).

## Reproduce the table

Run these commands from this directory with Python 3.10 or newer. The script reads local files and makes no network requests.

```sh
curl -fsSL https://suedeai.ai/data/ai-crawler-access-index-2026-09-20.json -o september.json
curl -fsSL https://suedeai.ai/data/ai-crawler-access-index-2026-12-03.json -o december.json
python3 compare.py september.json december.json > observed.csv
diff -u results.csv observed.csv
python3 -B -m unittest test_compare
```

Compare the [expected results](results.csv) by row. The last four columns count mutually exclusive policies. Add the GPTBot-only and both-disallowed columns to recover the GPTBot total.

Use the readable rows for each date separately. Use the matched rows for changes over time. Both dates had 497 readable files, but only 480 domains were readable on both dates. Within those 480, the number disallowing GPTBot rose from 98 to 102 and the number disallowing OAI-SearchBot fell from 56 to 55. These small differences describe this sample. Unreadable files contribute to neither count.

## Which rules applied to OAI-SearchBot?

A check for the bot's name alone would miss 23 of the 55 root blocks for OAI-SearchBot in the December 3 sample. It would also turn up 57 files that named the bot and left the root unblocked.

| December 3, 2026 · OAI-SearchBot | Root disallowed | Root not disallowed | Total |
|---|---:|---:|---:|
| Named group | 32 | 57 | 89 |
| No named group | 23 | 385 | 408 |
| All readable files | 55 | 442 | 497 |

The [published parser](https://suedeai.ai/data/ai-crawler-access-index-method-v2.py) merges groups matching the product token. Without a named group it looks for a wildcard group. In the [four-token CSV](groups.csv), `fallback_disallowed` counts wildcard blocks. The `fallback_not_disallowed` column also includes files with no applicable group. An unblocked root tells us nothing about a specific article path, a firewall decision or a publisher's intent.

Run the following from this directory after downloading the two snapshots above.

```sh
python3 -B groups.py september.json december.json > observed-groups.csv
diff -u groups.csv observed-groups.csv
python3 -B -m unittest test_groups
```

Each date uses its own readable files. Counts across tokens can include the same domain. The domain sample includes infrastructure providers and does not represent news publishers as a group.
