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