"""Count named and fallback root policies in Suede's public method-v2 exports."""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

from compare import read_wave

AGENTS = ("GPTBot", "OAI-SearchBot", "PerplexityBot", "ClaudeBot")


def summarize(data, agents=AGENTS):
    # Reuse the sample and root-policy checks in the cross-tabulation.
    read_wave(data, agents)
    readable = [row["policies"] for row in data["results"] if row["robots_readable"]]
    for agent in agents:
        counts = Counter()
        for policies in readable:
            policy = policies[agent]
            named = policy.get("named_group")
            if type(named) is not bool:
                raise ValueError("Missing or invalid named_group")
            counts[named, policy["root_disallowed"]] += 1
        yield [data["started_at"][:10], agent, len(readable),
               counts[True, True] + counts[False, True],
               counts[True, True], counts[False, True],
               counts[True, False], counts[False, False]]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exports", type=Path, nargs="+", metavar="FILE")
    files = parser.parse_args().exports
    rows = [row for f in files for row in summarize(json.loads(f.read_text(encoding="utf-8")))]
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["date", "token", "readable", "root_disallowed", "named_disallowed",
                  "fallback_disallowed", "named_not_disallowed", "fallback_not_disallowed"])
    out.writerows(rows)
