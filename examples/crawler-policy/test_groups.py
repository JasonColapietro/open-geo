import unittest

from groups import summarize


def wave(*pairs):
    rows = []
    for index, pair in enumerate(pairs):
        row = {"domain": f"{index}.example", "robots_readable": pair is not None}
        if pair is not None:
            row["policies"] = {"GPTBot": dict(zip(("named_group", "root_disallowed"), pair))}
        rows.append(row)
    return {"started_at": "2026-12-03", "method_version": 2, "results": rows}


class GroupCounts(unittest.TestCase):
    def test_only_readable_files_are_counted(self):
        data = wave(None, (True, True), (True, False), (False, False), (False, True), (False, True))
        self.assertEqual(list(summarize(data, ["GPTBot"])), [
            ["2026-12-03", "GPTBot", 5, 3, 1, 2, 1, 1],
        ])

    def test_rejects_incomplete_policies(self):
        for pair in [(True,), (None, False), (False, 0), (1, True)]:
            with self.subTest(pair=pair), self.assertRaises(ValueError):
                list(summarize(wave(pair), ["GPTBot"]))

    def test_rejects_duplicates_and_other_methods(self):
        data = wave((True, False))
        with self.assertRaises(ValueError):
            list(summarize(dict(data, method_version=1), ["GPTBot"]))
        data["results"] *= 2
        with self.assertRaises(ValueError):
            list(summarize(data, ["GPTBot"]))
