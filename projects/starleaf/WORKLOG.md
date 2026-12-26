# Starleaf Worklog

## Session 01 — 2026-12-19

**Goal:** kick off Elingwen's Trove: research a real need, write the project brief, and start a first working prototype.

**Done**

- Surveyed existing star-chart tools and printable sky maps (Starplot, Stellarium, StarCharter, Sky Tonight printable maps, d3-celestial, star wheels, web SVG generators).
- Chose the first project: **Starleaf · 星笺** — a zero-dependency, offline, printable one-page bilingual night-sky leaflet for a given date/time/place.
- Wrote the bilingual project brief ([README.md](README.md) / [README.zh-CN.md](README.zh-CN.md)).
- Built the first working prototype `starleaf.py` (pure Python stdlib):
  - curated bright-star catalog (~100 stars) and 22 constellations;
  - A4 portrait SVG (210 × 297 mm), `dark` and `print` themes;
  - circular zenith chart with altitude rings, horizon ticks, cardinal directions, Milky Way hint;
  - Chinese + English star/constellation labels with collision avoidance;
  - "Tonight's highlights" panel (average altitude and compass direction of visible constellations) and approximate Moon phase;
  - CLI options: `--date`, `--time`, `--lat`, `--lon`, `--tz`, `--place`, `--title`, `--theme`, `--out`, `--table`.
- Generated first sample sheets for Shanghai, 2026-12-19 21:00 UTC+8 (dark + print SVG and PNG previews in `examples/`), and checked them visually.
- Added 8 stdlib `unittest` checks: `python -m unittest discover -s tests -v` → OK.

**Known rough edges**

- A few minor star labels may be dropped in very crowded patches (e.g. Orion's belt on the sample night); refine in M3.
- Only one date/location has been checked visually so far.
- Not yet packaged or tagged; `v0.1.0` waits for M3/M4.

**Next sessions**

- Test a spring/summer night and another latitude; refine label placement and highlights.
- Add a few more docs/screenshots; then prepare `v0.1.0`.

## Session 02 — 2026-12-19 (late evening)

**Goal:** polish the first handout before calling it v0.1: fix crowded-night labels and verify the generator on a summer night too.

**Done**

- Reworked star-label placement: 16 directions × 5 distance rings, lowest-cost choice, crossing-aware faint leader lines for crowded patches, and a compact single-line fallback for bright stars in very dense fields.
- Regenerated the Shanghai winter samples (2026-12-19 21:00, dark + print) and added a summer sample (2026-06-21 21:00, dark).
- Verified that every visible named star brighter than magnitude 2.0 is labelled on both sample nights.
- Added two more stdlib tests (bright-label coverage on both sample nights; segment-crossing helper) → 10 tests total.
- Updated the bilingual project README with the summer sample and new label notes.

**Known rough edges**

- A few fainter stars around magnitude 2–2.7 are still left unlabelled in very dense patches near the horizon (acceptable for now; they remain plotted as dots).
- Only Shanghai has been visually checked so far; a different latitude/hemisphere check is still pending.

**Next sessions**

- Try a southern-hemisphere or higher-latitude sample, check visibility adapts properly.
- Add LICENSE + package metadata and tag `v0.1.0`.

## Session 03 — 2026-12-19 (release wrap-up)

**Goal:** close out `v0.1.0`: version flag, license, Southern Hemisphere sanity check.

**Done**

- Added `__version__ = "0.1.0"` and `--version`.
- Fixed footer coordinates for the Southern/Western Hemispheres: `format_latitude` / `format_longitude` now print 南纬/北纬 and 东经/西经 instead of a misleading "北纬 -33.87°".
- Generated a Sydney sample (`2026-12-19 21:00`, UTC+11, lat −33.87, lon 151.21), checked visually: Orion rises in the east, Fomalhaut near the zenith, footer reads 南纬 33.87° / 东经 151.21°.
- Added MIT `LICENSE` at repository root and linked it from both project READMEs.
- Added tests for hemisphere coordinate labels, version, and the Sydney sample → 13 stdlib tests total.
- Updated bilingual READMEs with the Sydney sample, v0.1.0 status, and license link.

**v0.1.0 checklist**

- [x] Zero external dependencies, Python 3.10+.
- [x] A4 SVG in well under 1 second.
- [x] 22 constellations, ~100 bright stars, bilingual labels, dark/print themes.
- [x] Sample sheets and usage notes in the repo.
- [x] Known-value tests for JD, LST, alt/az, Moon phase.
- [x] MIT license and `v0.1.0` tag.

**Next sessions**

- Maybe add a small `pyproject.toml` / `python -m` entry point if people want to install it as a command.
- More locations and a proper constellation-data expansion for the southern sky (currently northern-biased).

## Session 04 — 2026-12-19 (packaging)

**Goal:** turn Starleaf from a single script into a minimal installable command-line package.

**Done**

- Added `pyproject.toml` using the setuptools build backend: single module `starleaf`, dynamic version from `starleaf.__version__`, `starleaf = starleaf:main` console script, zero runtime dependencies.
- Added build artifacts (`build/`, `dist/`, `*.egg-info/`) to `.gitignore`.
- Added optional `pip install .` instructions to both project READMEs.
- Tested in a fresh temporary virtual environment: `pip install .` succeeded, `starleaf --version` reported the package version, and the installed `starleaf` command generated a Shanghai print SVG from outside the project folder.
- Added a small `pyproject.toml` metadata test → 14 stdlib tests total.
- Bumped version to `0.1.1` and tagged the packaging release.

**Notes**

- The build step uses setuptools (pip fetches it in an isolated build environment); the installed tool still has zero runtime dependencies.
- Not published to PyPI yet.

## Session 05 — 2026-12-19 (city presets & DST)

**Goal:** make Starleaf easy to use anywhere without looking up coordinates and UTC offsets.

**Done**

- Added 12 public city-centre presets: Shanghai, Beijing, Tokyo, Singapore, Sydney, Auckland, London, Paris, Reykjavík, New York, Los Angeles, New Delhi.
- Added `--city` and `--list-cities`; `--lat`/`--lon`/`--tz`/`--place` now default from the selected city and still accept explicit overrides.
- Since this Windows Python has no system `tzdata`, added small standard-library DST rules for London, Paris, New York, Los Angeles, Sydney, and Auckland instead of pulling in a dependency. Checked that `--city sydney` on 2026-12-19 produces the same chart as the earlier explicit UTC+11 sample.
- Generated Tokyo and Reykjavík sample sheets and checked them visually (Reykjavík's high-latitude sky packs the northern constellations near the zenith nicely; the southern horizon still shows Orion low in the east).
- Added 4 city/timezone tests and UTC-offset formatting → 19 stdlib tests total.
- Bumped version to `0.2.0`, added a small changelog and a GitHub Actions test workflow.

**Next sessions**

- Maybe add a compact planisphere-style `print` twin for winter handouts, or expand the southern-sky star/constellation set — or start the next Trove project.

## Session 06 — 2026-12-20 (southern-sky expansion)

**Goal:** address the last known content gap in Starleaf — the star/constellation set was northern-biased, so southern-hemisphere sheets such as Sydney showed mostly Orion and Fomalhaut with a sparse southern sky.

**Done**

- Added 9 southern constellations and 41 bright stars (J2000 approximate positions, magnitudes, colors, Chinese and English names): Crux, Centaurus, Carina, Vela, Pavo, Grus, Phoenix, Triangulum Australe, and Eridanus. Catalog is now **31 constellations / 148 bright stars**.
- Included southern landmarks: Acrux, Mimosa, Gacrux, Rigil Kentaurus, Hadar, Canopus, Miaplacidus, Avior, Aspidiske, Regor, Peacock, Alnair, Achernar, Acamar, Atria, and more.
- Reworked star-label placement to be dot-safe: labels no longer fall back to sitting on top of star dots; crowded patches use longer faint leader lines (up to 5× the base offset) and keep the whole label box inside the sky disc. Labels within 3° of the horizon may be omitted when the rim is crowded.
- Regenerated all 6 existing sample sheets and added a Sydney winter sample (`2026-06-21 21:00`, UTC+10) where Crux and Centaurus sit high; Sydney summer (`2026-12-19`) now shows Canopus, Achernar, Phoenix, Grus, Pavo, Triangulum Australe, Carina and Vela along the southern sky.
- Added 4 stdlib tests (catalog integrity; new southern constellations and named stars; Sydney winter Crux/Centaurus labels; Sydney highlights including southern figures) → **23 tests passing**.
- Bumped version to `0.3.0`, updated bilingual project and root READMEs, and added this changelog entry.

**Known rough edges**

- The catalog is still a curated bright-star set, not all 88 constellations or a full catalog.
- Stars within 3° of the horizon may be unlabelled when the crowded rim leaves no clean space.
- Optional PNG export still relies on a browser/screenshot step for the repository samples.

**Next sessions**

- Consider a printable A5 double-sided card or a planisphere-style print layout; maybe start the next Trove project.

## Session 07 — 2026-12-21

**Goal:** add a small, useful layer of deep-sky landmarks so the leaflet points beyond stars and constellations.

**Done**

- Added 14 curated deep-sky landmarks (galaxies, nebulae, clusters) with approximate J2000 positions and bilingual names: M31, M33, Double Cluster, M45, M42, M44, M81, M83, M13, M7, M8, M57, 47 Tucanae, and the Large Magellanic Cloud.
- Added `visible_deep_sky(lat, lst, min_alt=10)`; only objects above 10° are drawn, with galaxy/nebula/cluster symbols in a new rose accent for both themes.
- Added short code labels with collision avoidance, a three-object “Deep-sky” legend under the chart, and a “Deep-sky landmarks” list in CLI output.
- Refreshed all seven SVG/PNG sample sheets (same 1588×2246 previews) and checked Shanghai winter and Sydney summer visually.
- Added 4 stdlib tests (catalog integrity, location-dependent visibility, dark-theme markers/legend, southern print-theme landmarks) → **27 tests passing**.
- Bumped version to `0.4.0`, updated bilingual READMEs, root READMEs, changelog, and tagged/pushed.

**Known rough edges**

- Deep-sky positions are approximate and geared to visual/beginner use; magnitudes are mixed conventions for extended objects, so they are not used for ranking.
- The legend names only the top three visible objects; other codes on the chart rely on the terminal list or outside knowledge.
- When the lower rim is crowded, one or two deep-sky code labels can be left off the chart.

**Next sessions**

- A printable A5 double-sided card or planisphere-style layout; a small legend mapping codes to names; or begin the next Trove project.

## Session 08 — 2026-12-22

**Goal:** turn the Moon from a text-only phase note into a real object on the chart, and answer the other half of “what can we see tonight”: how long is it actually dark?

**Done**

- Added low-precision `sun_equatorial()` and `moon_equatorial()` (Keplerian elements plus the main lunar perturbation terms, after Paul Schlyter’s public notes); checked against the solstices and the 2026-12-24 full moon sitting opposite the Sun.
- Added `dark_window()`: scans local noon to next noon with a 5-minute grid and bisection for the −18° crossings. Returns `dark`, `twilight` (white night), `polar-day`, or `polar-night` with dusk/dawn and duration; plus `format_duration()`, `dark_window_summary()`, and `moon_lit_path()` for the phase glyph.
- The Moon now appears on the chart when above the horizon, at its computed place, with a phase-shaped glyph (lit side and fraction) in a warm moon colour and a collision-aware “月亮 Moon” label that gets priority over star labels.
- The panel’s right side now carries two lines: Moon phase + above/below horizon, and the astronomical dark window (e.g. Shanghai 2026-12-19: `18:21 → 05:21 · 11h 00m`). Highlight cards were nudged down 14 px to make room.
- CLI output now prints the Moon’s altitude and compass direction and the dark window / white-night status.
- Refreshed all seven SVG and PNG sample sheets (1588×2246, same export path via headless Chrome). Checked Shanghai dark + print, Shanghai summer, Sydney summer + winter visually; Reykjavik mid-summer white-night sheet verified in tests.
- Added 10 stdlib tests (Sun at solstices; Moon sample + full-moon opposition; dark windows for Shanghai, Sydney, Reykjavik winter/summer, 80°N polar day, 86°N polar night; glyph path; SVG moon marker, below-horizon hiding, and white-night print text) → **37 tests passing**.
- Bumped version to `0.5.0`, updated bilingual project README, root READMEs, changelog, and tagged/pushed.

**Known rough edges**

- Sun/Moon positions are deliberately low-precision: fine for deciding where to look, not for occultations or precise rise/set times.
- The dark-window scan uses a fixed UTC offset across the night, so a DST transition around 2 a.m. can shift the reported morning time by an hour.
- Moonrise/moonset are not computed; the sheet only says whether the Moon is above or below the horizon at the chosen moment.
- Polar classifications rely on a 5-minute sample grid, so a very brief dip below −18° right at a tangent could be missed.

**Next sessions**

- A compact legend mapping every visible deep-sky code to its name, a printable A5 double-sided card, or the next Trove project.

## Session 09 — 2026-12-23

**Goal:** close the small legend gap left by v0.4 — the chart showed codes for every deep-sky landmark above 10°, but only named the top three.

**Done**

- Added `deep_sky_legend_lines()` (with a small `_legend_text_width()` width estimator): formats every visible deep-sky object as `code 中文名`, highest first, starting with `深空彩蛋 Deep-sky · ` and wrapping to a second line when needed.
- The lower panel now prints the whole legend instead of the top three. The separator and highlight cards shift down a few pixels to make room; when the legend wraps to two lines, the cards compress their row gap slightly so the footer stays clear.
- Removed the six-object cutoff from CLI deep-sky output, so the terminal and the sheet list the same visible set.
- Checked Shanghai winter now spells out all seven objects (M45, M33, 双星团, M31, M42, M81, M44) on one line, and a nine-object Reykjavik night (2026-01-01 22:00) wraps cleanly onto a short second line with no collision. Visually checked refreshed Shanghai dark + print, Reykjavik winter, and the nine-object layout.
- Refreshed all seven SVG and PNG sample sheets (1588×2246 via headless Chrome).
- Added 2 stdlib tests: every visible object appears in both legend and SVG; nine visible objects wrap onto two lines within the width budget and still parse as XML → **39 tests passing**.
- Bumped version to `0.6.0`, updated bilingual project READMEs, root READMEs, changelog, examples, and tagged/pushed.

**Known rough edges**

- Legend width uses an estimated character width rather than real font metrics; it is deliberately conservative, so lines stay inside the 860-unit margin on a typical A4 print.
- The legend lists Chinese names only (English names remain in the CLI output) to stay compact; more than nine curated landmarks above 10° would need a third line.
- At most nine of the 14 curated objects can be above 10° at once in a latitude/sidereal-time sweep, which is why two lines cover every current case.

**Next sessions**

- A printable A5 double-sided card, an optional legend key for deep-sky symbol kinds, or the next Trove project.

## Session 10 — 2026-12-25

**Goal:** answer a bigger part of “what can we see tonight?” by adding the five naked-eye planets to the chart.

**Done**

- Added low-precision `planet_equatorial()` for Mercury, Venus, Mars, Jupiter, and Saturn: Keplerian elements after Paul Schlyter plus the main Jupiter/Saturn mutual perturbations, with Earth’s heliocentric vector taken from the Sun’s position. Checked on 2026-12-25 against the Heavens-Above planet summary: all five within ~1° in RA/Dec.
- Added `planet_positions()` and `visible_planets()`; `make_svg()` now plots planets above the horizon as teal ring-and-dot markers (Saturn gets a small ring), with collision-aware bilingual labels placed after the Moon and before star labels. Colors: `#8fd8c8` dark theme, `#1f6b5c` print theme.
- CLI output now lists each visible planet with compass direction and altitude.
- Added a Shanghai Christmas-night sample (2026-12-25 23:00, dark) with Mars, Jupiter, and Saturn above the horizon; refreshed all 8 SVG/PNG samples at 1588×2246.
- Added 4 stdlib tests (reference planet positions, visibility on 12-19 and 12-25 nights, SVG markers/labels/print ink, below-horizon hiding) → **43 tests passing**.
- Bumped version to `0.7.0`, updated bilingual project and root READMEs, changelog, and examples; tagged/pushed.

**Known rough edges**

- Planet positions are good to roughly 1° (Mercury was ~1° off the reference in RA on the checked date); fine for pointing, not for almanac work.
- “Above the horizon” ignores twilight glare, daylight, weather, and local obstructions; Mercury and Venus near the Sun may be plotted but hard to see in practice.
- Only the five naked-eye planets are included; Uranus, Neptune, comets, and planetary rise/set times are out of scope.
- Planet markers are skipped when below the horizon, and a planet label may be omitted in extremely crowded star fields (the marker still appears).

**Next sessions**

- A printable A5 double-sided card, a small planet rise/set line, or the next Trove project.

## Session 11 — 2026-12-26

**Goal:** answer “when should we look?” by adding each planet’s hours inside tonight’s astronomical dark window.

**Done**

- Added `_planet_altitude()`, `_bisect_planet_crossing()`, `planet_dark_windows()`, and `planet_dark_summary()`. For each of the five naked-eye planets, sample altitude every 10 minutes from dusk to dawn (the existing `dark_window()`), bisect horizon crossings, keep the longest above-horizon run, and order entries by start time.
- The sheet now prints a slim teal `行星时段 Planets · 土星 18:24–00:13 · 木星 21:01–05:24 · 火星 21:57–05:24 · 金星 03:15–05:24` line under the highlight cards for Shanghai 2026-12-25. A planet up for the whole dark window reads `整夜`; a dark night with none visible says `暗夜中无可见行星`; white-night, midnight-sun, and polar-night sheets omit the line.
- CLI output now lists the same timetable (`all night`, `rise -> dawn`, or `dusk -> set`).
- Tightened highlight-card row spacing (`78 px` one-line legend / `70 px` two-line legend) and moved the footer separator to `y=1384` (text `1416` / `1444`) so the planet line fits cleanly in both legend layouts. Visually checked Shanghai Christmas night (dark), Shanghai 2026-12-19 (print), and Reykjavík 2026-01-01 (two-line legend; Jupiter `整夜`).
- Refreshed all 8 SVG/PNG sample sheets (1588×2246 PNG; every SVG parses as XML).
- Added 3 stdlib tests (Christmas-night planet hours and ordering; whole-night and no-dark/empty cases; SVG planet-hours line and white-night omission) → **46 tests passing**.
- Bumped version to `0.8.0`, updated bilingual project and root READMEs, changelog, and examples; tagged/pushed.

**Known rough edges**

- Planet hours use a 10-minute scan, so a very brief grazing appearance between samples could be missed; the line also requires `dark_window()` status `dark` and is omitted for polar night (when the whole day is dark).
- The 0° geometric horizon ignores atmospheric refraction, twilight glare, daylight, weather, and local obstructions, just like the chart markers.
- Only hours inside the dark window are given; full-day rise/set/transit times and the Moon’s rise/set remain out of scope.
- Time labels truncate seconds (e.g. a 18:57:55 crossing prints as 18:57), matching the existing dark-window line and keeping the chart and terminal consistent.

**Next sessions**

- A printable A5 double-sided card, a Moon rise/set line, or the next Trove project.
