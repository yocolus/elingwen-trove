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

    def test_hemisphere_coordinate_labels(self):
        self.assertEqual(starleaf.format_latitude(31.23), "北纬 31.23°")
        self.assertEqual(starleaf.format_latitude(-33.87), "南纬 33.87°")
        self.assertEqual(starleaf.format_longitude(121.47), "东经 121.47°")
        self.assertEqual(starleaf.format_longitude(-70.5), "西经 70.50°")

    def test_utc_offset_format(self):
        self.assertEqual(starleaf.format_utc_offset(8), "UTC+8")
        self.assertEqual(starleaf.format_utc_offset(11), "UTC+11")
        self.assertEqual(starleaf.format_utc_offset(5.5), "UTC+5:30")
        self.assertEqual(starleaf.format_utc_offset(-5), "UTC-5")
        self.assertEqual(starleaf.format_utc_offset(0), "UTC+0")

    def test_version(self):
        self.assertEqual(starleaf.__version__, "0.8.0")

    def test_pyproject_entry_point(self):
        try:
            import tomllib
        except ImportError:  # Python 3.10
            self.skipTest("tomllib requires Python 3.11+")
        path = Path(__file__).resolve().parents[1] / "pyproject.toml"
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["project"]["name"], "starleaf")
        self.assertEqual(data["project"]["scripts"]["starleaf"], "starleaf:main")
        self.assertEqual(data["tool"]["setuptools"]["py-modules"], ["starleaf"])


class CityPresetTests(unittest.TestCase):
    def _args(self, **overrides):
        base = dict(
            city=None, date="2026-12-19", time="21:00",
            lat=None, lon=None, tz=None, place=None,
        )
        base.update(overrides)
        return Namespace(**base)

    def test_default_city_is_shanghai(self):
        args = starleaf.resolve_city_defaults(self._args())
        self.assertEqual(args.lat, 31.23)
        self.assertEqual(args.lon, 121.47)
        self.assertEqual(args.tz, 8.0)
        self.assertEqual(args.place, "上海 Shanghai")

    def test_city_defaults_tokyo(self):
        args = starleaf.resolve_city_defaults(self._args(city="tokyo"))
        self.assertEqual((args.lat, args.lon, args.tz, args.place),
                         (35.68, 139.69, 9.0, "东京 Tokyo"))

    def test_explicit_overrides_beat_city_preset(self):
        args = starleaf.resolve_city_defaults(
            self._args(city="tokyo", lat=10.0, tz=0.0, place="自定义地点")
        )
        self.assertEqual(args.lat, 10.0)
        self.assertEqual(args.lon, 139.69)
        self.assertEqual(args.tz, 0.0)
        self.assertEqual(args.place, "自定义地点")

    def test_dst_offsets(self):
        def off(city, month):
            return starleaf.city_timezone_offset(city, datetime(2026, month, 19, 21, 0))

        self.assertEqual(off("sydney", 1), 11.0)   # southern summer
        self.assertEqual(off("sydney", 7), 10.0)
        self.assertEqual(off("london", 7), 1.0)
        self.assertEqual(off("london", 12), 0.0)
        self.assertEqual(off("new-york", 7), -4.0)
        self.assertEqual(off("new-york", 12), -5.0)
        self.assertEqual(off("reykjavik", 7), 0.0)
        self.assertEqual(off("delhi", 12), 5.5)
        self.assertEqual(off("auckland", 1), 13.0)
        self.assertEqual(off("auckland", 7), 12.0)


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

    def test_southern_hemisphere_sample(self):
        args = Namespace(
            date="2026-12-19", time="21:00", lat=-33.87, lon=151.21, tz=11.0,
            place="悉尼 Sydney", title="今晚的星空", theme="dark", out="unused.svg",
        )
        svg, highlights, _ = starleaf.make_svg(args)
        self.assertIn("南纬 33.87°", svg)
        self.assertIn("东经 151.21°", svg)
        self.assertGreaterEqual(len(highlights), 3)
        dt = datetime.strptime("2026-12-19 21:00", "%Y-%m-%d %H:%M")
        lst, _ = starleaf.lst_hours(dt, 151.21, 11.0)
        # Very low stars (<3°) sit in the crowded horizon rim and may drop labels.
        missing = [
            s[1] for s in starleaf.STARS
            if starleaf.alt_az(s[3], s[4], -33.87, lst)[0] >= 3.0
            and s[1] and s[5] <= 1.9 and s[1] not in svg
        ]
        self.assertEqual(missing, [], f"Sydney: missing bright labels {missing}")
        # Southern-sky landmarks should be present in both lines and labels.
        for text in ("船底座", "孔雀座", "天鹤座", "凤凰座",
                     "波江座", "南三角座", "老人", "水委一", "孔雀十一"):
            self.assertIn(text, svg)

    def test_segments_cross(self):
        self.assertTrue(starleaf._segments_cross((0, 0), (10, 10), (0, 10), (10, 0)))
        self.assertFalse(starleaf._segments_cross((0, 0), (10, 0), (0, 5), (10, 5)))

    def test_output_parses_as_xml(self):
        import xml.etree.ElementTree as ET

        svg, _, _ = starleaf.make_svg(self._args("dark"))
        root = ET.fromstring(svg)
        self.assertTrue(root.tag.endswith("svg"))


class SouthernCatalogTests(unittest.TestCase):
    def test_catalog_integrity(self):
        self.assertEqual(len(starleaf.CONSTELLATIONS), 31)
        self.assertGreaterEqual(len(starleaf.STARS), 140)
        keys = [s[0] for s in starleaf.STARS]
        self.assertEqual(len(keys), len(set(keys)))
        for key, cn, en, ra, dec, mag, color in starleaf.STARS:
            self.assertTrue(0.0 <= ra < 24.0, key)
            self.assertTrue(-90.0 <= dec <= 90.0, key)
            self.assertTrue(-2.0 < mag < 5.0, key)
            self.assertTrue(color.startswith("#") and len(color) == 7, key)
        for cn, en, chains in starleaf.CONSTELLATIONS:
            self.assertTrue(cn and en)
            for chain in chains:
                for key in chain:
                    self.assertIn(key, starleaf.STAR_BY_KEY, f"{en}: missing {key}")

    def test_new_southern_constellations(self):
        by_name = {en: cn for cn, en, _ in starleaf.CONSTELLATIONS}
        for en in ("Crux", "Centaurus", "Carina", "Vela", "Pavo", "Grus",
                   "Phoenix", "Triangulum Australe", "Eridanus"):
            self.assertIn(en, by_name)
        expected = {
            "Acrux": ("十字架二", -63.099), "Mimosa": ("十字架三", -59.689),
            "Gacrux": ("十字架一", -57.113), "RigilKentaurus": ("南门二", -60.835),
            "Hadar": ("马腹一", -60.373), "Canopus": ("老人", -52.696),
            "Miaplacidus": ("南船五", -69.717), "Peacock": ("孔雀十一", -56.735),
            "Alnair": ("鹤一", -46.961), "Achernar": ("水委一", -57.237),
            "Acamar": ("天园六", -40.305), "Atria": ("三角形三", -69.028),
        }
        for key, (cn, dec) in expected.items():
            s = starleaf.STAR_BY_KEY[key]
            self.assertEqual(s[1], cn)
            self.assertAlmostEqual(s[4], dec, places=2)
            self.assertLess(s[4], -30.0)

    def test_sydney_winter_crux_and_centaurus(self):
        args = Namespace(
            date="2026-06-21", time="21:00", lat=-33.87, lon=151.21, tz=10.0,
            place="悉尼 Sydney", title="今晚的星空", theme="dark", out="unused.svg",
        )
        svg, _, _ = starleaf.make_svg(args)
        for text in ("南十字座", "半人马座", "十字架二", "十字架三",
                     "十字架一", "南门二", "马腹一", "老人", "水委一"):
            self.assertIn(text, svg)

    def test_sydney_highlights_include_southern_figures(self):
        args = Namespace(
            date="2026-12-19", time="21:00", lat=-33.87, lon=151.21, tz=11.0,
            place="悉尼 Sydney", title="今晚的星空", theme="dark", out="unused.svg",
        )
        _, highlights, _ = starleaf.make_svg(args)
        names = [h[1] for h in highlights]
        self.assertTrue(any(n in names for n in ("凤凰座", "波江座", "天鹤座", "孔雀座")), names)


class DeepSkyTests(unittest.TestCase):
    def test_catalog_integrity(self):
        self.assertEqual(len(starleaf.DEEP_SKY), 14)
        codes = [obj[0] for obj in starleaf.DEEP_SKY]
        self.assertEqual(len(codes), len(set(codes)))
        for code, cn, en, kind, ra, dec, mag in starleaf.DEEP_SKY:
            self.assertTrue(code and cn and en)
            self.assertIn(kind, starleaf.DEEP_SKY_KINDS)
            self.assertTrue(0.0 <= ra < 24.0, code)
            self.assertTrue(-90.0 <= dec <= 90.0, code)
            self.assertTrue(-2.0 < mag < 12.0, code)

    def test_visibility_depends_on_location(self):
        dt = datetime(2026, 12, 19, 21, 0)
        lst_sh, _ = starleaf.lst_hours(dt, 121.47, 8.0)
        lst_sy, _ = starleaf.lst_hours(dt, 151.21, 11.0)
        sh = {obj[0] for obj, _, _ in starleaf.visible_deep_sky(31.23, lst_sh)}
        sy = {obj[0] for obj, _, _ in starleaf.visible_deep_sky(-33.87, lst_sy)}
        self.assertIn("M42", sh)
        self.assertIn("M45", sh)
        self.assertNotIn("47Tuc", sh)  # far-southern object never rises in Shanghai
        self.assertIn("47Tuc", sy)
        self.assertIn("LMC", sy)

    def test_svg_has_markers_and_legend(self):
        args = Namespace(
            date="2026-12-19", time="21:00", lat=31.23, lon=121.47, tz=8.0,
            place="上海 Shanghai", title="今晚的星空", theme="dark", out="unused.svg",
        )
        svg, _, _ = starleaf.make_svg(args)
        self.assertIn('data-dso="M42"', svg)
        self.assertIn('data-dso="M45"', svg)
        self.assertNotIn('data-dso="47Tuc"', svg)
        self.assertIn("深空彩蛋 Deep-sky", svg)
        self.assertIn("M45 昴星团", svg)
        self.assertIn("M33 三角座星系", svg)
        self.assertIn("#e3a8c5", svg)  # deep-sky accent in dark theme

    def test_legend_lists_every_visible_deep_sky(self):
        dt = datetime(2026, 12, 19, 21, 0)
        lst, _ = starleaf.lst_hours(dt, 121.47, 8.0)
        visible = starleaf.visible_deep_sky(31.23, lst)
        self.assertEqual(len(visible), 7)
        lines = starleaf.deep_sky_legend_lines(visible)
        self.assertEqual(len(lines), 1)
        self.assertLessEqual(starleaf._legend_text_width(lines[0], 11.5), 860.0)
        joined = "\n".join(lines)
        args = Namespace(
            date="2026-12-19", time="21:00", lat=31.23, lon=121.47, tz=8.0,
            place="上海 Shanghai", title="今晚的星空", theme="dark", out="unused.svg",
        )
        svg, _, _ = starleaf.make_svg(args)
        for obj, _, _ in visible:
            entry = f"{obj[0]} {obj[1]}"
            self.assertIn(entry, joined)
            self.assertIn(entry, svg)
        # The three highest used to be the whole legend; the two faintest
        # visible objects (M81, M44) must now be named too.
        self.assertIn("M81 波德星系", svg)
        self.assertIn("M44 鬼星团", svg)

    def test_legend_wraps_cleanly_when_nine_objects_are_visible(self):
        dt = datetime(2026, 1, 1, 22, 0)
        lst, _ = starleaf.lst_hours(dt, -21.94, 0.0)
        visible = starleaf.visible_deep_sky(64.15, lst)
        self.assertEqual(len(visible), 9)
        lines = starleaf.deep_sky_legend_lines(visible)
        self.assertEqual(len(lines), 2)
        for line in lines:
            self.assertLessEqual(starleaf._legend_text_width(line, 11.5), 860.0)
        joined = "\n".join(lines)
        for obj, _, _ in visible:
            self.assertIn(f"{obj[0]} {obj[1]}", joined)
        args = Namespace(
            date="2026-01-01", time="22:00", lat=64.15, lon=-21.94, tz=0.0,
            place="雷克雅未克 Reykjavík", title="今晚的星空", theme="dark", out="unused.svg",
        )
        svg, _, _ = starleaf.make_svg(args)
        import xml.etree.ElementTree as ET
        ET.fromstring(svg)
        for line in lines:
            self.assertIn(line, svg)

    def test_southern_sample_includes_southern_deep_sky(self):
        args = Namespace(
            date="2026-12-19", time="21:00", lat=-33.87, lon=151.21, tz=11.0,
            place="悉尼 Sydney", title="今晚的星空", theme="print", out="unused.svg",
        )
        svg, _, _ = starleaf.make_svg(args)
        self.assertIn('data-dso="47Tuc"', svg)
        self.assertIn('data-dso="LMC"', svg)
        self.assertIn("47Tuc 杜鹃座47", svg)
        self.assertIn("LMC 大麦哲伦云", svg)
        self.assertIn("#7a3f62", svg)  # print theme deep-sky ink


class MoonAndDarknessTests(unittest.TestCase):
    def _args(self, **overrides):
        base = dict(
            date="2026-12-19", time="21:00", lat=31.23, lon=121.47, tz=8.0,
            place="上海 Shanghai", title="今晚的星空", theme="dark", out="unused.svg",
        )
        base.update(overrides)
        return Namespace(**base)

    def test_sun_position_at_solstices(self):
        ra_val, dec_val = starleaf.sun_equatorial(datetime(2026, 12, 21, 12, 0))
        self.assertAlmostEqual(ra_val, 18.0, delta=0.05)
        self.assertAlmostEqual(dec_val, -23.44, delta=0.15)
        ra_jun, dec_jun = starleaf.sun_equatorial(datetime(2026, 6, 21, 12, 0))
        self.assertAlmostEqual(ra_jun, 6.0, delta=0.05)
        self.assertAlmostEqual(dec_jun, 23.44, delta=0.15)

    def test_moon_position_sample_and_full_moon(self):
        ra, dec = starleaf.moon_equatorial(datetime(2026, 12, 19, 13, 0))
        self.assertAlmostEqual(ra, 1.47, delta=0.15)
        self.assertAlmostEqual(dec, 14.16, delta=0.5)
        # Near full moon (2026-12-24) the Moon sits opposite the Sun.
        ra2, dec2 = starleaf.moon_equatorial(datetime(2026, 12, 24, 0, 0))
        sra, _ = starleaf.sun_equatorial(datetime(2026, 12, 24, 0, 0))
        antisolar_ra = (sra + 12.0) % 24.0
        dra = abs(((ra2 - antisolar_ra + 12.0) % 24.0) - 12.0)
        self.assertLess(dra, 0.6)
        self.assertGreater(dec2, 15.0)
        self.assertLess(dec2, 35.0)

    def test_dark_window_shanghai_winter(self):
        win = starleaf.dark_window(datetime(2026, 12, 19, 21, 0), 31.23, 121.47, 8.0)
        self.assertEqual(win["status"], "dark")
        self.assertEqual(win["dusk"].strftime("%Y-%m-%d %H:%M"), "2026-12-19 18:21")
        self.assertEqual(win["dawn"].strftime("%Y-%m-%d %H:%M"), "2026-12-20 05:21")
        self.assertAlmostEqual(win["minutes"], 660.0, delta=1.0)
        line = starleaf.dark_window_summary(win)
        self.assertEqual(line, "天文暗夜 Dark window · 18:21 → 05:21 · 11h 00m")

    def test_dark_window_sydney_summer(self):
        win = starleaf.dark_window(datetime(2026, 12, 19, 21, 0), -33.87, 151.21, 11.0)
        self.assertEqual(win["status"], "dark")
        self.assertEqual(win["dusk"].strftime("%Y-%m-%d %H:%M"), "2026-12-19 21:48")
        self.assertEqual(win["dawn"].strftime("%Y-%m-%d %H:%M"), "2026-12-20 03:55")
        self.assertAlmostEqual(win["minutes"], 367.0, delta=1.5)

    def test_dark_window_reykjavik_seasons(self):
        winter = starleaf.dark_window(datetime(2026, 12, 19, 21, 0), 64.15, -21.94, 0.0)
        self.assertEqual(winter["status"], "dark")
        self.assertEqual(winter["dusk"].strftime("%H:%M"), "18:57")
        self.assertEqual(winter["dawn"].strftime("%H:%M"), "07:53")
        self.assertAlmostEqual(winter["minutes"], 776.0, delta=1.5)
        summer = starleaf.dark_window(datetime(2026, 6, 21, 21, 0), 64.15, -21.94, 0.0)
        self.assertEqual(summer["status"], "twilight")
        self.assertIsNone(summer["dusk"])
        self.assertIsNone(summer["dawn"])
        self.assertEqual(summer["minutes"], 0.0)
        self.assertIn("白夜 White night", starleaf.dark_window_summary(summer))

    def test_dark_window_polar_day_and_night(self):
        polar_day = starleaf.dark_window(datetime(2026, 6, 21, 21, 0), 80.0, 0.0, 0.0)
        self.assertEqual(polar_day["status"], "polar-day")
        self.assertIn("极昼", starleaf.dark_window_summary(polar_day))
        polar_night = starleaf.dark_window(datetime(2026, 12, 21, 21, 0), 86.0, 0.0, 0.0)
        self.assertEqual(polar_night["status"], "polar-night")
        self.assertEqual(polar_night["minutes"], 1440.0)
        self.assertIn("极夜", starleaf.dark_window_summary(polar_night))

    def test_moon_lit_path(self):
        self.assertIsNone(starleaf.moon_lit_path(100, 100, 10, 0.01))
        self.assertEqual(starleaf.moon_lit_path(100, 100, 10, 0.5), "")
        self.assertTrue(starleaf.moon_lit_path(100, 100, 10, 0.34).startswith("M 100.0 90.0"))
        self.assertTrue(starleaf.moon_lit_path(100, 100, 10, 0.66).startswith("M 100.0 110.0"))

    def test_svg_moon_marker_and_dark_window(self):
        svg, _, _ = starleaf.make_svg(self._args())
        self.assertIn('class="moon"', svg)
        self.assertIn('data-phase="waxing-gibbous"', svg)
        self.assertIn('data-illum="77"', svg)
        self.assertIn("月亮 Moon", svg)
        self.assertIn("月亮在地平线上", svg)
        self.assertIn("天文暗夜 Dark window · 18:21 → 05:21 · 11h 00m", svg)
        self.assertIn('fill="#f7e4a6"', svg)

    def test_svg_hides_moon_below_horizon(self):
        svg, _, _ = starleaf.make_svg(self._args(date="2026-12-09"))
        self.assertNotIn('class="moon"', svg)
        self.assertNotIn("月亮 Moon", svg)
        self.assertIn("月亮在地平线下", svg)

    def test_svg_white_night_in_print_theme(self):
        svg, _, _ = starleaf.make_svg(self._args(
            date="2026-06-21", lat=64.15, lon=-21.94, tz=0.0,
            place="雷克雅未克 Reykjavík", theme="print",
        ))
        self.assertIn("白夜 White night", svg)
        self.assertIn("月亮 Moon", svg)
        self.assertIn('fill="#9a6428"', svg)


class PlanetTests(unittest.TestCase):
    def test_planet_positions_close_to_reference(self):
        # Reference positions (Heavens-Above planet summary, 2026-12-25 ~13 UT).
        ref = {
            "mercury": (17 + 54 / 60 + 23.7 / 3600, -(24 + 36 / 60 + 50 / 3600)),
            "venus": (14 + 59 / 60 + 59.0 / 3600, -(13 + 37 / 60 + 33 / 3600)),
            "mars": (10 + 45 / 60 + 1.3 / 3600, 11 + 12 / 60 + 57 / 3600),
            "jupiter": (9 + 55 / 60 + 47.9 / 3600, 13 + 33 / 60 + 49 / 3600),
            "saturn": (0 + 32 / 60 + 20.3 / 3600, 0 + 47 / 60 + 6 / 3600),
        }
        positions = starleaf.planet_positions(datetime(2026, 12, 25, 13, 0))
        self.assertEqual([p[0] for p in positions],
                         ["mercury", "venus", "mars", "jupiter", "saturn"])
        for key, cn, en, ra, dec in positions:
            rra, rdec = ref[key]
            dra_h = abs(((ra - rra + 12) % 24) - 12)
            self.assertLess(dra_h, 0.08, key)   # within ~1.2° of arc
            self.assertLess(abs(dec - rdec), 0.35, key)
            self.assertTrue(cn and en)

    def test_visible_planets_sample_night(self):
        vis = starleaf.visible_planets(datetime(2026, 12, 19, 21, 0),
                                       31.23, 121.47, 8.0)
        self.assertEqual([p[0] for p in vis], ["saturn"])
        sat = vis[0]
        self.assertAlmostEqual(sat[5], 44.2, delta=1.0)
        self.assertAlmostEqual(sat[6], 235.6, delta=2.0)
        vis_xmas = starleaf.visible_planets(datetime(2026, 12, 25, 23, 0),
                                            31.23, 121.47, 8.0)
        self.assertEqual([p[0] for p in vis_xmas], ["mars", "jupiter", "saturn"])
        for p in vis_xmas:
            self.assertGreater(p[5], 10.0)
            self.assertLess(p[5], 30.0)

    def test_svg_planets_on_christmas_night(self):
        args = Namespace(
            date="2026-12-25", time="23:00", lat=31.23, lon=121.47, tz=8.0,
            place="上海 Shanghai", title="今晚的星空", theme="dark", out="unused.svg",
        )
        svg, _, _ = starleaf.make_svg(args)
        for key, label in (("mars", "火星 Mars"), ("jupiter", "木星 Jupiter"),
                           ("saturn", "土星 Saturn")):
            self.assertIn(f'data-planet="{key}"', svg)
            self.assertIn(label, svg)
        self.assertIn("#8fd8c8", svg)
        import xml.etree.ElementTree as ET
        ET.fromstring(svg)
        args.theme = "print"
        svg_print, _, _ = starleaf.make_svg(args)
        self.assertIn("#1f6b5c", svg_print)
        self.assertNotIn("#8fd8c8", svg_print)

    def test_svg_hides_planets_below_horizon(self):
        args = Namespace(
            date="2026-12-19", time="21:00", lat=31.23, lon=121.47, tz=8.0,
            place="上海 Shanghai", title="今晚的星空", theme="dark", out="unused.svg",
        )
        svg, _, _ = starleaf.make_svg(args)
        self.assertIn('data-planet="saturn"', svg)
        self.assertIn("土星 Saturn", svg)
        self.assertNotIn('data-planet="jupiter"', svg)
        self.assertNotIn("木星 Jupiter", svg)

    def test_planet_dark_windows_christmas_night(self):
        dt = datetime(2026, 12, 25, 23, 0)
        win = starleaf.dark_window(dt, 31.23, 121.47, 8.0)
        windows = starleaf.planet_dark_windows(dt, 31.23, 121.47, 8.0, win)
        self.assertEqual([e["key"] for e in windows],
                         ["saturn", "jupiter", "mars", "venus"])
        by_key = {e["key"]: e for e in windows}
        # Saturn is already up at dusk and sets after midnight.
        self.assertEqual(by_key["saturn"]["start"].strftime("%H:%M"), "18:24")
        self.assertEqual(by_key["saturn"]["end"].strftime("%H:%M"), "00:13")
        self.assertFalse(by_key["saturn"]["whole_night"])
        # Jupiter and Mars rise before midnight and stay up until dawn.
        self.assertEqual(by_key["jupiter"]["start"].strftime("%H:%M"), "21:01")
        self.assertEqual(by_key["jupiter"]["end"].strftime("%H:%M"), "05:24")
        self.assertEqual(by_key["mars"]["start"].strftime("%H:%M"), "21:57")
        self.assertEqual(by_key["mars"]["end"].strftime("%H:%M"), "05:24")
        # Venus rises in the pre-dawn hours and is still up at dawn.
        self.assertEqual(by_key["venus"]["start"].strftime("%H:%M"), "03:15")
        self.assertEqual(by_key["venus"]["end"].strftime("%H:%M"), "05:24")
        summary = starleaf.planet_dark_summary(windows, win)
        self.assertTrue(summary.startswith("行星时段 Planets · "))
        self.assertIn("土星 18:24–00:13", summary)
        self.assertIn("木星 21:01–05:24", summary)
        self.assertIn("金星 03:15–05:24", summary)

    def test_planet_dark_windows_whole_night_and_no_dark(self):
        dt = datetime(2026, 1, 1, 22, 0)
        win = starleaf.dark_window(dt, 64.15, -21.94, 0.0)
        windows = starleaf.planet_dark_windows(dt, 64.15, -21.94, 0.0, win)
        jupiter = next(e for e in windows if e["key"] == "jupiter")
        self.assertTrue(jupiter["whole_night"])
        self.assertIn("木星 整夜", starleaf.planet_dark_summary(windows, win))
        # White night in Reykjavik summer: no astronomical dark window, no planet hours.
        summer = datetime(2026, 6, 21, 21, 0)
        win_summer = starleaf.dark_window(summer, 64.15, -21.94, 0.0)
        self.assertEqual(win_summer["status"], "twilight")
        self.assertEqual(starleaf.planet_dark_windows(summer, 64.15, -21.94, 0.0, win_summer), [])
        self.assertEqual(starleaf.planet_dark_summary([], win_summer), "")
        # A dark night with no planets up gives an explicit empty line, not ''.
        fake_win = {"status": "dark", "dusk": datetime(2026, 1, 1, 18, 0),
                    "dawn": datetime(2026, 1, 2, 6, 0)}
        self.assertEqual(starleaf.planet_dark_summary([], fake_win),
                         "行星时段 Planets · 暗夜中无可见行星")

    def test_svg_planet_hours_line(self):
        args = Namespace(
            date="2026-12-25", time="23:00", lat=31.23, lon=121.47, tz=8.0,
            place="上海 Shanghai", title="今晚的星空", theme="dark", out="unused.svg",
        )
        svg, _, _ = starleaf.make_svg(args)
        self.assertIn("行星时段 Planets · 土星 18:24–00:13", svg)
        self.assertIn("火星 21:57–05:24", svg)
        self.assertIn("金星 03:15–05:24", svg)
        import xml.etree.ElementTree as ET
        ET.fromstring(svg)
        # White-night sheets have no dark window and therefore no planet-hours line.
        summer = Namespace(
            date="2026-06-21", time="21:00", lat=64.15, lon=-21.94, tz=0.0,
            place="雷克雅未克 Reykjavík", title="今晚的星空", theme="print", out="unused.svg",
        )
        svg_summer, _, _ = starleaf.make_svg(summer)
        self.assertNotIn("行星时段 Planets", svg_summer)


if __name__ == "__main__":
    unittest.main()