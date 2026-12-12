# Graph Report - strava-year-in-sport  (2026-12-12)

## Corpus Check
- 13 files · ~107,073 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 315 file(s) not represented in the graph (top: .gz 160, .gpx 113, .csv 40)
- WARNING: 315 of 534 files seen (59%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 119 nodes · 185 edges · 9 communities (8 shown, 1 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 21 edges (avg confidence: 0.86)
- Token cost: 124,216 input · 0 output

## Community Hubs (Navigation)
- Rendered Report Cards
- Template & Build Setup
- CLI Entry & Photos
- GPS Track Decoding
- Card Stats Computation
- Story Player Runtime
- Activities CSV Loading
- README Design Notes
- Editor/MCP Config

## God Nodes (most connected - your core abstractions)
1. `compute()` - 9 edges
2. `main()` - 8 edges
3. `README: strava-year-in-sport` - 8 edges
4. `Story Cards (Intro, Totals, Sports, Months, Rhythm, Running, Effort, Gear, Map, Photos, Summary)` - 8 edges
5. `D (embedded year data object)` - 8 edges
6. `read_all()` - 7 edges
7. `Activity` - 6 edges
8. `load()` - 6 edges
9. `render()` - 6 edges
10. `_read_fit()` - 6 edges

## Surprising Connections (you probably didn't know these)
- `prepare()` --references--> `Pillow (>=10)`  [INFERRED]
  year_in_sport/photos.py → requirements.txt
- `_read_fit()` --references--> `fitdecode (>=0.10)`  [INFERRED]
  year_in_sport/tracks.py → requirements.txt
- `Route Endpoint Trimming (200 m privacy)` --rationale_for--> `_trim()`  [INFERRED]
  README.md → year_in_sport/tracks.py
- `GPS Tracks Cache (.tracks-cache.json)` --rationale_for--> `read_all()`  [INFERRED]
  README.md → year_in_sport/tracks.py
- `render()` --shares_data_with--> `Data Injection Placeholder (/*__DATA__*/null, __TITLE__)`  [INFERRED]
  year_in_sport/render.py → year_in_sport/template.html

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Story card playback flow** — year_in_sport_template_frame, year_in_sport_template_show, year_in_sport_template_fittext, year_in_sport_template_countup, year_in_sport_template_story_player [EXTRACTED 1.00]
- **Report generation: stats -> render -> template** — year_in_sport_stats_compute, year_in_sport_render_render, year_in_sport_template_data_placeholder, year_in_sport_template_cards [INFERRED 0.85]
- **Year in Sport story card sequence** — 2026_report_index_card_intro, 2026_report_index_card_totals, 2026_report_index_card_sports, 2026_report_index_card_months, 2026_report_index_card_rhythm, 2026_report_index_card_running, 2026_report_index_card_effort, 2026_report_index_card_shoes, 2026_report_index_card_map, 2026_report_index_card_photos, 2026_report_index_card_summary [EXTRACTED 1.00]
- **Card activation flow (navigate, fit, count up)** — 2026_report_index_frame, 2026_report_index_show, 2026_report_index_fittext, 2026_report_index_countup, 2026_report_index_fmtcount [EXTRACTED 1.00]

## Communities (9 total, 1 thin omitted)

### Community 0 - "Rendered Report Cards"
Cohesion: 0.12
Nodes (22): bars() horizontal bar chart, Effort card, Intro card, Route map card (SVG paths), Month by month card, Moments (photos) card, Rhythm card, Running card (+14 more)

### Community 1 - "Template & Build Setup"
Cohesion: 0.13
Nodes (17): 2026 Year in Sport Report (index.html), Build Command: python -m year_in_sport 2026, Generated Report (2026/report/index.html), fitdecode (>=0.10), Pillow (>=10), template.html (story player page), bars(), Story Cards (Intro, Totals, Sports, Months, Rhythm, Running, Effort, Gear, Map, Photos, Summary) (+9 more)

### Community 2 - "CLI Entry & Photos"
Cohesion: 0.14
Nodes (3): main(), prepare(), render()

### Community 3 - "GPS Track Decoding"
Cohesion: 0.24
Nodes (6): _dist_m(), read_all(), _read_fit(), _read_gpx(), read_track(), _trim()

### Community 4 - "Card Stats Computation"
Cohesion: 0.28
Nodes (7): Activity, _brief(), compute(), _fmt_pace(), _longest_streak(), _map(), _part_of_day()

### Community 5 - "Story Player Runtime"
Cohesion: 0.22
Nodes (6): cards story slide list, countUp(), fitText(), fmtCount(), frame() animation loop, show()

### Community 6 - "Activities CSV Loading"
Cohesion: 0.33
Nodes (3): first_name(), load(), _num()

### Community 7 - "README Design Notes"
Cohesion: 0.29
Nodes (5): README: strava-year-in-sport, 2026 Activities Folder (activities.csv, GPX/FIT, media), Strava Account Export (export_135638375), Story-style Year in Sport Recap, Route Map SVG with draw animation

## Knowledge Gaps
- **9 isolated node(s):** `Story-style Year in Sport Recap`, `Strava Account Export (export_135638375)`, `2026 Activities Folder (activities.csv, GPX/FIT, media)`, `2026 Year in Sport Report (index.html)`, `Effort card` (+4 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 34 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Story Cards (Intro, Totals, Sports, Months, Rhythm, Running, Effort, Gear, Map, Photos, Summary)` connect `Template & Build Setup` to `Card Stats Computation`, `README Design Notes`?**
  _High betweenness centrality (0.113) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `compute()` (e.g. with `Activity` and `Story Cards (Intro, Totals, Sports, Months, Rhythm, Running, Effort, Gear, Map, Photos, Summary)`) actually correct?**
  _`compute()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Story-style Year in Sport Recap`, `Strava Account Export (export_135638375)`, `2026 Activities Folder (activities.csv, GPX/FIT, media)` to the rest of the system?**
  _9 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Rendered Report Cards` be split into smaller, more focused modules?**
  _Cohesion score 0.12121212121212122 - nodes in this community are weakly interconnected._
- **Why does `main()` connect `CLI Entry & Photos` to `GPS Track Decoding`, `Card Stats Computation`, `Activities CSV Loading`?**
  _High betweenness centrality (0.109) - this node is a cross-community bridge._
- **Should `Template & Build Setup` be split into smaller, more focused modules?**
  _Cohesion score 0.12631578947368421 - nodes in this community are weakly interconnected._
- **Why does `compute()` connect `Card Stats Computation` to `Template & Build Setup`, `CLI Entry & Photos`?**
  _High betweenness centrality (0.100) - this node is a cross-community bridge._