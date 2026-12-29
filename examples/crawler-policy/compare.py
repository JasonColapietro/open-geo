"""Compare declared root policies in two Suede AI Crawler Access Index exports."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path
import sys

AGENTS = ("GPTBot", "OAI-SearchBot")


def read_wave(data, agents=AGENTS):
    """Return every domain, retaining missing observations as None."""
    if data["method_version"] != 2:
        raise ValueError("Expected method version 2")
    domains = {}
    for row in data["results"]:
        name = row["domain"].lower()
        if not name or name in domains:
            raise ValueError("Empty or duplicate domain")
        if row["robots_readable"] is False:
            domains[name] = None
            continue
        pair = tuple(row["policies"][agent].get("root_disallowed") for agent in agents)
        if row["robots_readable"] is not True or not all(type(v) is bool for v in pair):
            raise ValueError("Incomplete robots policy")
        domains[name] = pair
    return domains


def compare(before, after):
    if before["method_sha256"] != after["method_sha256"]:
        raise ValueError("Different methods")
    waves = [read_wave(d) for d in (before, after)]
    if waves[0].keys() != waves[1].keys():
        raise ValueError("Different domain samples")
    matched = {name for name in waves[0] if all(w[name] is not None for w in waves)}
    for cohort, names in (("readable", waves[0].keys()), ("matched", matched)):
        for data, wave in zip((before, after), waves):
            counts = Counter(wave[k] for k in names if wave[k] is not None)
            yield [
                data["started_at"][:10], cohort, sum(counts.values()),
                counts[True, False], counts[False, True],
                counts[True, True], counts[False, False],
            ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exports", type=Path, nargs=2, metavar="FILE")
    args = parser.parse_args()
    rows = list(compare(*(json.loads(p.read_text(encoding="utf-8")) for p in args.exports)))
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["date", "sample", "domains", "gptbot_only", "oai_searchbot_only",
                  "both_disallowed", "neither_disallowed"])
    out.writerows(rows)
