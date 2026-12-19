# -*- coding: utf-8 -*-
"""Small stdlib-only checks for Starleaf's core calculations and output."""
import math
import sys
import unittest
from argparse import Namespace
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import starleaf  # noqa: E402


class AstronomyTests(unittest.TestCase):
    def test_julian_day_j2000(self):
        self.assertAlmostEqual(
            starleaf.julian_day_utc(datetime(2000, 1, 1, 12, 0)), 2451545.0, places=6
        )

    def test_lst_shanghai_sample(self):
        lst, utc = starleaf.lst_hours(datetime(2026, 12, 19, 21, 0), 121.47, 8.0)
        self.assertAlmostEqual(lst, 2.97, delta=0.03)
        self.assertEqual(utc, datetime(2026, 12, 19, 13, 0))

    def test_polaris_altitude_near_latitude(self):
        lst, _ = starleaf.lst_hours(datetime(2026, 12, 19, 21, 0), 121.47, 8.0)
        alt, az = starleaf.alt_az(2.530, 89.264, 31.23, lst)
        self.assertAlmostEqual(alt, 31.23, delta=1.0)

    def test_moon_phase_sample_night(self):
        frac, illum, cn, en = starleaf.moon_phase(datetime(2026, 12, 19, 21, 0), 8.0)
        self.assertGreater(frac, 0.0)
        self.assertLess(frac, 0.5)  # waxing before the 2026-12-24 full moon
        self.assertAlmostEqual(illum, 0.77, delta=0.08)
        self.assertEqual(cn, "盈凸月")
        self.assertEqual(en, "Waxing Gibbous")

    def test_direction_names(self):
        self.assertEqual(starleaf.direction_name(0), ("北", "N"))
        self.assertEqual(starleaf.direction_name(135), ("东南", "SE"))
        self.assertEqual(starleaf.direction_name(270), ("西", "W"))


class SvgTests(unittest.TestCase):
    def _args(self, theme="dark"):
        return Namespace(
            date="2026-12-19", time="21:00", lat=31.23, lon=121.47, tz=8.0,
            place="上海 Shanghai", title="今晚的星空", theme=theme, out="unused.svg",
        )

    def test_make_svg_a4_and_content(self):
        svg, highlights, moon = starleaf.make_svg(self._args("dark"))
        self.assertTrue(svg.startswith("<svg "))
        self.assertIn('width="210mm"', svg)
        self.assertIn('height="297mm"', svg)
        self.assertIn("今晚的星空", svg)
        self.assertIn("今晚看什么", svg)
        self.assertIn("猎户座", svg)
        self.assertGreaterEqual(len(highlights), 3)
        self.assertEqual(moon[0], "盈凸月")

    def test_print_theme_has_no_glow_filter_usage(self):
        svg, _, _ = starleaf.make_svg(self._args("print"))
        self.assertIn('width="210mm"', svg)
        # The filter is defined in defs, but print stars should not reference it.
        self.assertNotIn('filter="url(#glow)"', svg)

    def test_bright_star_labels_present_on_sample_nights(self):
        for date in ("2026-12-19", "2026-06-21"):
            args = self._args("dark")
            args.date = date
            svg, _, _ = starleaf.make_svg(args)
            dt = datetime.strptime(f"{date} 21:00", "%Y-%m-%d %H:%M")
            lst, _ = starleaf.lst_hours(dt, 121.47, 8.0)
            missing = [
                s[1] for s in starleaf.STARS
                if starleaf.alt_az(s[3], s[4], 31.23, lst)[0] >= 1
                and s[1] and s[5] <= 2.0 and s[1] not in svg
            ]
            self.assertEqual(missing, [], f"{date}: missing bright labels {missing}")

    def test_segments_cross(self):
        self.assertTrue(starleaf._segments_cross((0, 0), (10, 10), (0, 10), (10, 0)))
        self.assertFalse(starleaf._segments_cross((0, 0), (10, 0), (0, 5), (10, 5)))

    def test_output_parses_as_xml(self):
        import xml.etree.ElementTree as ET

        svg, _, _ = starleaf.make_svg(self._args("dark"))
        root = ET.fromstring(svg)
        self.assertTrue(root.tag.endswith("svg"))


if __name__ == "__main__":
    unittest.main()