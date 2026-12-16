import datetime as dt
import json
import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_activity as ra  # noqa: E402

TODAY = dt.date(2026, 12, 16)
FIXTURE = os.path.join(HERE, "fixtures", "sample_activity.json")


def day(offset, count):
    return ((TODAY - dt.timedelta(days=offset)).isoformat(), count)


class Streaks(unittest.TestCase):
    def test_quiet_today_keeps_current_streak(self):
        days = [day(3, 1), day(2, 2), day(1, 5), day(0, 0)]
        self.assertEqual(ra.streaks(days, TODAY), (3, 3))

    def test_gap_breaks_current_streak(self):
        days = [day(5, 1), day(4, 1), day(3, 1), day(2, 0), day(1, 0), day(0, 0)]
        self.assertEqual(ra.streaks(days, TODAY), (0, 3))

    def test_active_today_counts(self):
        days = [day(1, 0), day(0, 4)]
        self.assertEqual(ra.streaks(days, TODAY), (1, 1))


class Render(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(FIXTURE, encoding="utf-8") as f:
            cls.raw = json.load(f)
        cls.s = ra.summarise(cls.raw, TODAY)
        cls.tmp = tempfile.mkdtemp()
        cls.paths = ra.write_all(cls.s, cls.tmp)

    def test_totals_add_up(self):
        self.assertEqual(self.s["public"] + self.s["private"], self.s["total"])
        self.assertEqual(self.s["private"], 40 + 210)
        self.assertAlmostEqual(sum(l["share"] for l in self.s["languages"]), 1, places=2)

    def test_private_repo_names_never_leak(self):
        for path in self.paths:
            with open(path, encoding="utf-8") as f:
                self.assertNotIn("FIXTURE-SECRET-REPO", f.read(), path)

    def test_svgs_are_valid_xml_without_scripts(self):
        svgs = [p for p in self.paths if p.endswith(".svg")]
        self.assertEqual(len(svgs), 4)
        for path in svgs:
            root = ET.parse(path).getroot()
            self.assertFalse([el for el in root.iter() if el.tag.endswith("script")], path)


if __name__ == "__main__":
    unittest.main()
