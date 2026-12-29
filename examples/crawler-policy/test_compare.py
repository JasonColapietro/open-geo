import unittest
from compare import compare, read_wave


def sample(*pairs):
    rows = []
    for index, pair in enumerate(pairs):
        row = {"domain": f"{index}.example", "robots_readable": pair is not None}
        if pair is not None:
            row["policies"] = {
                "GPTBot": {"root_disallowed": pair[0]},
                "OAI-SearchBot": {"root_disallowed": pair[1]},
            }
        rows.append(row)
    return {"results": rows, "started_at": "2026-12-03", "method_version": 2, "method_sha256": "same"}


class CrossTab(unittest.TestCase):
    def test_missing_domains_are_never_counted_as_open(self):
        before = sample((True, False), None, (False, False))
        after = sample(None, (False, True), (True, True))
        after["results"].reverse()
        self.assertEqual([r[2:] for r in compare(before, after)], [
            [2, 1, 0, 0, 1], [2, 0, 1, 1, 0],
            [1, 0, 0, 0, 1], [1, 0, 0, 1, 0],
        ])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            read_wave(sample((None, False)))
        duplicate = sample(None)
        duplicate["results"] *= 2
        with self.assertRaises(ValueError):
            read_wave(duplicate)
        with self.assertRaises(ValueError):
            list(compare(sample(None), sample(None, None)))
        with self.assertRaises(ValueError):
            list(compare(sample(None), dict(sample(None), method_sha256="different")))
