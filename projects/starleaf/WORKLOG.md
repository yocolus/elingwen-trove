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