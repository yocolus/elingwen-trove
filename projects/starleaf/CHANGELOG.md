# Starleaf changelog

## v0.8.0 — 2026-12-26

- Add a slim `行星时段 Planets` line under the highlights showing each planet’s above-horizon hours inside tonight’s astronomical dark window (10-minute altitude scan plus bisection), with `整夜` for planets up all dark window and explicit empty wording when none is up; nights without a dark window omit the line.
- Print the same planet timetable in CLI output (all night, rise → dawn, or dusk → set).
- Tighten highlight-card row spacing and shift the footer slightly down to make room without colliding with two-line deep-sky legends.
- Refresh all 8 SVG/PNG sample sheets (1588×2246 PNG).
- Expand the stdlib test suite to 46 tests (Christmas-night planet hours and ordering, whole-night/no-dark cases, SVG planet-hours line and white-night omission).

## v0.7.0 — 2026-12-25

- Plot the five naked-eye planets (Mercury, Venus, Mars, Jupiter, Saturn) on the chart when above the horizon, with teal ring-and-dot markers (Saturn gets a small ring) and collision-aware bilingual labels.
- Print each visible planet’s compass direction and altitude in the CLI output.
- Add a Shanghai Christmas-night sample (2026-12-25 23:00) showing Mars, Jupiter, and Saturn together; refresh all 8 SVG/PNG sample sheets (1588×2246 PNG).
- Expand the stdlib test suite to 43 tests (reference planet positions, visibility, chart markers and labels, print-theme ink, below-horizon hiding).

## v0.6.0 — 2026-12-23

- Spell out every visible deep-sky landmark in the chart legend (highest first), wrapping onto a compact second line when the sky shows up to nine objects; no visible code is left unexplained.
- Print the complete visible deep-sky list in CLI output (removing the old six-object cutoff).
- Refresh all seven SVG and PNG sample sheets.
- Expand the stdlib test suite to 39 tests (full-legend coverage, line-width limits, and a nine-object two-line wrap case).

## v0.5.0 — 2026-12-22

- Plot the Moon at its computed position on the chart (when above the horizon) with a phase-shaped glyph (lit fraction plus waxing/waning side) and a bilingual “月亮 Moon” label.
- Add an astronomical dark-window line for the chosen night (Sun below −18°) with explicit white-night, midnight-sun, and polar-night wording, and show whether the Moon is above or below the horizon at the chosen time.
- Print Moon altitude/direction and the dark window in CLI output.
- Refresh all seven SVG and PNG sample sheets.
- Expand the stdlib test suite to 37 tests (solar/lunar positions, twilight windows across latitudes, Moon glyph paths, SVG Moon markers, white-night text).

## v0.4.0 — 2026-12-21

- Add 14 curated deep-sky landmarks (galaxies, nebulae, clusters) with distinct rose-coloured chart symbols and short codes; visible objects above 10° are shown, with the top three named in a small legend.
- Print visible deep-sky landmarks in the CLI output alongside constellation highlights.
- Refresh all seven SVG and PNG sample sheets.
- Expand the stdlib test suite to 27 tests (catalog integrity, location-dependent visibility, SVG markers/legend, print theme).

## v0.3.0 — 2026-12-20

- Expand the catalog across both hemispheres: add 9 southern constellations (Crux, Centaurus, Carina, Vela, Pavo, Grus, Phoenix, Triangulum Australe, Eridanus) and 41 bright stars — 31 constellations and 148 stars in total.
- Add a Sydney winter sample (2026-06-21, Crux and Centaurus high) and refresh every existing example.
- Make star-label placement dot-safe: labels avoid star dots as well as other labels, using longer faint leader lines in crowded fields; a few stars within 3° of the horizon may be left unlabelled.
- Expand the stdlib test suite to 23 tests (catalog integrity, southern landmarks, Sydney summer/winter label coverage).

## v0.2.0 — 2026-12-19

- Add 12 public city-centre presets via `--city` and `--list-cities`.
- Add standard-library daylight-saving rules for London, Paris, New York, Los Angeles, Sydney, and Auckland.
- Add Tokyo and Reykjavík sample sheets.
- Expand test suite to 19 tests.

## v0.1.1 — 2026-12-19

- Add `pyproject.toml` and the `starleaf` console entry point.
- Verify `pip install .` in a fresh virtual environment.

## v0.1.0 — 2026-12-19

- First release: zero-dependency A4 bilingual night-sky leaflet generator.
- 22 constellations, ~100 bright stars, `dark` and `print` themes.
- Collision-aware labels, tonight's highlights, approximate Moon phase.
- Winter, summer, and Southern Hemisphere sample sheets.
- MIT license and `--version`.