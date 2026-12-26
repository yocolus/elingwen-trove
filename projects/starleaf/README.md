# Starleaf · 星笺

**Status:** v0.8.0 — planet hours inside the dark window (2026-12-26)

Starleaf is a **zero-dependency, offline Python tool** that turns any date, time, and place into a **printable one-page night-sky leaflet**: a circular all-sky chart plus a short "what to look for tonight" guide, with Chinese and English labels.

Worklog: [WORKLOG.md](WORKLOG.md)

## Quick start

Requires Python 3.10+ (standard library only).

```bash
python starleaf.py --date 2026-12-19 --time 21:00 --lat 31.23 --lon 121.47 --tz 8 \
  --place "上海 Shanghai" --theme print --out sky.svg

# Or just pick a city preset:
python starleaf.py --city tokyo --date 2026-12-19 --out tokyo.svg
python starleaf.py --list-cities
```

Optional: install it as a command from the `projects/starleaf` folder:

```bash
pip install .
starleaf --version
starleaf --date 2026-12-19 --time 21:00 --theme print --out sky.svg
```

Open `sky.svg` in a browser to inspect it, or print it to PDF at A4 size. Two themes: `dark` (screen / night) and `print` (light, ink-friendly). All options: `python starleaf.py --help`; version: `python starleaf.py --version`.

### City presets

`--city` fills in public city-centre coordinates, the place label, and the right timezone. `--list-cities` shows all 12 presets: Shanghai, Beijing, Tokyo, Singapore, Sydney, Auckland, London, Paris, Reykjavík, New York, Los Angeles, and New Delhi. Daylight saving for London, Paris, New York, Los Angeles, Sydney, and Auckland is handled by small built-in rules (no `tzdata` package needed). Explicit `--lat`, `--lon`, `--tz`, or `--place` values always override the preset.

Samples (21:00 local time unless noted):

- Shanghai winter — 2026-12-19: [dark preview](examples/starleaf-2026-12-19-shanghai-dark.png) · [dark SVG](examples/starleaf-2026-12-19-shanghai-dark.svg) · [print preview](examples/starleaf-2026-12-19-shanghai-print.png) · [print SVG](examples/starleaf-2026-12-19-shanghai-print.svg)
- Shanghai Christmas night (Mars, Jupiter, and Saturn above the horizon) — 2026-12-25 23:00: [dark preview](examples/starleaf-2026-12-25-shanghai-dark.png) · [dark SVG](examples/starleaf-2026-12-25-shanghai-dark.svg)
- Shanghai summer — 2026-06-21: [dark preview](examples/starleaf-2026-06-21-shanghai-dark.png) · [dark SVG](examples/starleaf-2026-06-21-shanghai-dark.svg)
- Sydney summer (southern hemisphere) — 2026-12-19: [dark preview](examples/starleaf-2026-12-19-sydney-dark.png) · [dark SVG](examples/starleaf-2026-12-19-sydney-dark.svg)
- Sydney winter (Crux and Centaurus high) — 2026-06-21: [dark preview](examples/starleaf-2026-06-21-sydney-dark.png) · [dark SVG](examples/starleaf-2026-06-21-sydney-dark.svg)
- Tokyo — 2026-12-19: [dark preview](examples/starleaf-2026-12-19-tokyo-dark.png) · [dark SVG](examples/starleaf-2026-12-19-tokyo-dark.svg)
- Reykjavík (high latitude) — 2026-12-19: [dark preview](examples/starleaf-2026-12-19-reykjavik-dark.png) · [dark SVG](examples/starleaf-2026-12-19-reykjavik-dark.svg)

The catalog now covers **31 constellations and 148 bright stars** across both hemispheres (v0.3.0 adds Crux, Centaurus, Carina, Vela, Pavo, Grus, Phoenix, Triangulum Australe, and Eridanus). Positions and magnitudes are approximate J2000 values; southern Chinese star names follow traditional Chinese star-name references.

Labels use collision-aware placement: labels avoid other labels *and* star dots, using faint leader lines when a star sits in a crowded patch. All visible named stars brighter than magnitude 2.0 are labelled on the two Shanghai sample nights (and brighter than 1.9 above 3° altitude on both Sydney samples); a few stars within 3° of the horizon may be left unlabelled.

A new v0.4 layer adds **14 curated deep-sky landmarks** — galaxies, nebulae, and clusters such as M31, M42, M45, the Double Cluster, 47 Tucanae, and the Large Magellanic Cloud. Any above 10° altitude gets a distinct rose-coloured symbol and short code on the chart. Since v0.6, the small Deep-sky legend under the horizon names **every visible object** (highest first, wrapping onto a second line when needed), and the terminal output lists the full visible set rather than stopping at six.

A v0.5 layer puts the **Moon** on the chart at its computed sky position (only when above the horizon), drawn as a phase-shaped glyph whose lit fraction and waxing/waning side follow the phase, with a bilingual “月亮 Moon” label. The panel now also reports tonight’s **astronomical dark window** (when the Sun is below −18°; e.g. Shanghai on 2026-12-19: 18:21 → 05:21 · 11h 00m) — or says plainly when there is none (white night, midnight sun, or polar night) — and whether the Moon is above or below the horizon at the chosen time. The terminal output prints the Moon’s altitude/direction and the dark window as well. Sun and Moon positions come from low-precision analytical models (Sun to about 0.01°, Moon to a fraction of a degree); dark-window times are local wall-clock estimates and ignore daylight-saving changes inside the night.

Since v0.7, the five **naked-eye planets** — Mercury, Venus, Mars, Jupiter, and Saturn — are plotted on the chart whenever they are above the horizon at the chosen moment, with teal ring-and-dot markers (Saturn gets a little ring) and collision-aware bilingual labels such as “土星 Saturn”. The CLI prints each visible planet’s compass direction and altitude. Positions come from Keplerian elements plus the main Jupiter/Saturn perturbations, good to roughly 1° — a friendly pointer, not an almanac. “Above the horizon” does not account for twilight glare, daylight, weather, or local obstructions; Uranus and Neptune are not included. On the Christmas-night Shanghai sample above, Mars, Jupiter, and Saturn are all up at 23:00.

Since v0.8, the sheet also answers **when** to look: a slim teal line under the highlights lists each planet’s hours above the horizon *inside tonight’s astronomical dark window*, e.g. for Shanghai on 2026-12-25 (dark from 18:24 to 05:24): `行星时段 Planets · 土星 18:24–00:13 · 木星 21:01–05:24 · 火星 21:57–05:24 · 金星 03:15–05:24`. A planet above the horizon for the whole dark window is shown as `整夜`; if none is up, the line says so, and nights without an astronomical dark window (white night, polar day, polar night) omit it. The CLI prints the same timetable. Hours come from a 10-minute altitude scan with bisection for horizon crossings, using a geometric 0° horizon — so twilight glare, weather, and local obstructions are still not considered.

## The problem

If you are taking a family, a class, or a small group outside to look at the stars, the hardest question is rarely "what is a nebula?" — it is **"what can we actually see tonight, from here, and where do we look?"**

Most existing star tools are wonderful, but they are built for a different job:

- full planetarium apps are heavy and screen-bound — a phone screen also ruins dark-adapted eyes;
- chart libraries are made for programmatic plotting, not for handing a ready A4 sheet to fifteen people;
- static printable maps usually show the whole celestial sphere, not *this location at this hour*.

Starleaf aims to fill that small gap: **one command, one sheet, ready to print or share**.

## Who it is for

- **Primary:** teachers, parents, and star-party volunteers who want a simple bilingual handout for a specific night and location.
- **Secondary:** beginner stargazers who want an offline sheet that works without a battery; educators and developers who want a small SVG generator they can read, fork, and adapt.

## V1 scope

**In scope**

- Pure Python 3 standard library — one script (or small package), no required `pip install`, no network, no catalog downloads; an optional console entry point is available for convenience.
- CLI: `python starleaf.py --date 2026-12-19 --time 21:00 --lat 31.23 --lon 121.47 --tz 8 --place "上海 Shanghai" --title "今晚的星空" --theme print --out sky.svg`.
- Output: A4 portrait SVG (210 × 297 mm ratio), two themes: `dark` (screen / night) and `print` (ink-friendly light paper).
- A circular zenith chart with bright stars, major constellation lines, Chinese and English star/constellation names, deep-sky landmark symbols, horizon directions, and altitude rings.
- A short "Tonight" panel generated from the chart: a few constellations above the horizon, grouped by compass direction.
- Approximate Moon phase and position, the five naked-eye planets when above the horizon (added in v0.7.0), their hours inside the astronomical dark window (added in v0.8.0), an astronomical dark-window estimate for the night (white night / polar day / polar night are labelled), and the local date/time/location footer.
- Honest disclaimer: bright-star positions are approximate (about 1° or better), intended for casual stargazing and teaching — not for navigation or precise ephemerides.

**Out of scope for V1**

- Uranus, Neptune, comets, satellites, eclipses, meteor-shower forecasting, moonrise/moonset timetables, and full-day planet rise/set/transit tables (v0.8 adds only the hours above the horizon inside the dark window); a full deep-sky catalog (v0.4 adds 14 curated landmarks only).
- All 88 constellations or a full star catalog; the curated set covers 31 constellations and 148 bright stars, now spanning both hemispheres (it was northern-biased in v0.1).
- Interactive GUI, website, mobile app, server, or installation wizard.
- High-precision ephemerides or third-party astronomy dependencies.

## How Starleaf is different

| Tool | What it does well | What leaves room for Starleaf |
|---|---|---|
| **Starplot** (Python library) | Full-featured SVG/PNG star charts, zenith/horizon/optic plots, Chinese labels, label collision handling | A full Python library with a data stack (DuckDB + Ibis) and catalog/font setup; aimed at programmable charts, not a ready-to-print bilingual one-pager |
| **Stellarium** (desktop app) | Realistic planetarium, huge catalogs, sky cultures | Heavy desktop app for interactive exploration; not a printable handout |
| **StarCharter** (CLI, C) | Powerful vector charts (SVG/PDF/PNG), evolved star catalogs, used by In-The-Sky.org | Unix-like platforms, last public release 1.0 in 2019, configuration-heavy; not a drop-in zero-install handout tool for a teacher on Windows/macOS |
| **Sky Tonight printable maps** | Free A4/A3 PDF/300 DPI PNG star maps | Static J2000 reference maps — no observing date/time or local horizon; English/Latin labels |
| **d3-celestial / web generators** | Interactive browser sky maps; Chinese constellations supported | Needs a browser/network and interactive use; not an offline print-first one-page leaflet |
| **Star wheels / planispheres** | Hands-on paper astronomy activity | Static latitude wheel; not generated for tonight's date, time, and location |

**Starleaf's bet:** the smallest useful unit is not an interactive planetarium or a configurable scientific chart, but a **beautiful, correct-enough, bilingual A4 leaflet** generated in one command with zero installation friction.

## V1 success criteria

- Runs on a clean Python 3.10+ environment with zero third-party packages.
- One command produces a readable A4 portrait SVG in under a second.
- At least 12 constellations and the brightest ~50 stars, bilingual labels, readable in both dark and print themes.
- Includes a sample output and a short usage section in the root README.
- Basic tests check Julian date, local sidereal time, and altitude/azimuth against known reference values.
- Tagged `v0.1.0` once the above holds.

## Roadmap

- **M1 — Research & brief (2026-12-19, done):** survey existing tools, define the niche and V1 boundary, scaffold the project folder.
- **M2 — Core generator (2026-12-19, prototype done):** single-file `starleaf.py` (22 constellations, ~100 bright stars), A4 layout, dark/print themes, highlights panel, Moon phase, CLI, sample SVGs + PNG previews, 10 stdlib tests.
- **M3 — Handout polish (2026-12-19, done):** collision-aware labels with leader lines; winter + summer + Southern Hemisphere samples; label-placement tests.
- **M4 — v0.1.0 release (2026-12-19, done):** `--version`, MIT license, README usage and example sheets, GitHub tag.
- **M5 — v0.1.1 installable package (2026-12-19, done):** `pyproject.toml`, `starleaf` console entry point, fresh-venv `pip install .` check, 14 stdlib tests, GitHub tag.
- **M6 — v0.2.0 city presets (2026-12-19, done):** 12 public city-centre presets, `--city`, `--list-cities`, built-in standard-library DST rules, Tokyo + Reykjavík samples, 19 stdlib tests, GitHub tag.
- **M7 — v0.3.0 southern-sky expansion (2026-12-20, done):** 9 southern constellations and 41 bright stars added (31 constellations, 148 stars total); dot-safe labels with longer leader lines; refreshed all samples and added a Sydney winter sample; 23 stdlib tests, GitHub tag.
- **M8 — v0.4.0 deep-sky landmarks (2026-12-21, done):** 14 curated galaxies, nebulae, and clusters with rose-coloured chart symbols, short codes, a three-object legend, and CLI output; refreshed all 7 SVG/PNG samples; 27 stdlib tests, GitHub tag.
- **M9 — v0.5.0 Moon on the chart & dark hours (2026-12-22, done):** the Moon is plotted at its computed sky position with a phase-shaped glyph and label when above the horizon; a dark-window line shows astronomical twilight limits (or white night / midnight sun / polar night) plus Moon above/below horizon, and CLI output; refreshed all 7 SVG/PNG samples; 37 stdlib tests, GitHub tag.
- **M10 — v0.6.0 full deep-sky legend (2026-12-23, done):** every visible deep-sky landmark is named under the horizon (wrapped onto up to two compact lines), the CLI prints all visible objects, all 7 SVG/PNG samples refreshed, 39 stdlib tests, GitHub tag.
- **M11 — v0.7.0 naked-eye planets (2026-12-25, done):** Mercury, Venus, Mars, Jupiter, and Saturn plotted above the horizon with teal ring-and-dot markers, Saturn’s ring, collision-aware bilingual labels, and CLI direction/altitude output; added a Shanghai Christmas-night sample with three planets; refreshed all 8 SVG/PNG samples; 43 stdlib tests, GitHub tag.
- **M12 — v0.8.0 planet hours in the dark window (2026-12-26, done):** a compact `行星时段 Planets` line under the highlights lists each planet’s above-horizon hours inside the astronomical dark window (or `整夜` / none), matching new CLI output; footer shifted slightly to make room and highlight cards tightened for two-line deep-sky legends; refreshed all 8 SVG/PNG samples; 46 stdlib tests, GitHub tag.
- **Later (not promised):** more constellations, optional PNG export via system tools, printable double-sided A5 card, the next Trove project.

## Research sources

- Starplot: <https://starplot.dev/about/> · <https://starplot.dev/installation/> · <https://starplot.dev/changelog/>
- Stellarium: <https://stellarium.org/zh_CN/>
- StarCharter / In-The-Sky.org utilities: <https://in-the-sky.org/> · <https://dcford.org.uk/>
- Sky Tonight printable maps: <https://sky-tonight.com/zh/printable-maps/stars>
- d3-celestial: <https://www.npmjs.com/package/d3-celestial>
- Lawrence Hall of Science star wheels: <https://lawrencehallofscience.org/activities/star-wheels/>
- Whiz.tools SVG constellation viewer: <https://whiz.tools/zh/specialty-tools/visible-constellation-predictor-svg-map>
- Low-precision Sun/Moon position and twilight math (after Paul Schlyter’s notes): <https://www.stjarnhimlen.se/comp/ppcomp.html>
- Heavens-Above planet summary (spot-check reference for the 2026-12-25 planet test): <https://www.heavens-above.com/PlanetSummary.aspx>

## License

MIT — see [LICENSE](../../LICENSE).