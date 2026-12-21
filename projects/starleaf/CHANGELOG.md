# Starleaf changelog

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