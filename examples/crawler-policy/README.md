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
