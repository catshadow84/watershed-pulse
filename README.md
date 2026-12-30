# Watershed Pulse

#### Video Demo: https://youtu.be/5wCbT6i-QS8
![Watershed Pulse home page: a map of five freshwater sites above a table of their satellite scores, community scores and status](docs/map.png)

#### Description:

Watershed Pulse is a Flask and SQLite web application built for the CS50x final project to monitor freshwater sites by comparing saved sample satellite fixtures against community shoreline reports using a transparent heuristic disagreement rule. Rather than presenting automated water-quality verdicts or replacing laboratory monitoring, the application surfaces where remote-sensing fixtures and local observations diverge so users can inspect the underlying records side by side.

A persistent banner at the top of the interface states that all readings and seeded observations in `watershed.db` are sample fixture data for demonstration and educational testing only, and do not constitute water-safety, environmental-compliance, or public-health advice.

The seeded dataset covers five freshwater demo sites chosen to exercise every branch of the evaluation logic: **Lake Qaraoun** (`Disagree`), **Lake Erie** (`Agree`), **Lake Tahoe** (`Agree`), **Litani River** (`No satellite reading`), and **Kouris Reservoir** (`Too few reports to judge`). Each shoreline report is scored on a 0–100 scale using additive symptom weights: `green_water` (+40), `bad_smell` (+30), and `dead_fish` (+30). When evaluating a site, `scoring.py` filters reports to a ±14-day window around the site's latest satellite reading. Sites with no reading return `no_satellite`, and their community score averages the reports from the 14 days up to the latest one; sites with fewer than 2 reports inside the window return `insufficient`; otherwise, the absolute difference between the satellite score and community score determines `disagree` (>= 30 points) or `agree` (< 30 points).

The backend uses Flask with session-based authentication (adapted from C$50 Finance) and SQLite (`watershed.db`) across four tables: `users`, `sites`, `readings`, and `reports`. During initialization, `seed.py` creates the SQLite database file with Python's built-in `sqlite3` module and applies `schema.sql` before opening `cs50.SQL`, avoiding first-run missing-file or missing-table errors. The frontend uses Bootstrap 5 and Leaflet with `L.circleMarker` pins, popups, and a table summary. Because public raster tile servers returned HTTP 403 blocks and API-key watermarks during development in Codespaces, the map renders pins over an offline CSS grid canvas so demos remain deterministic without external tile dependencies.

#### Project Structure

- `app.py`: Flask routes, authentication flow, map/detail views, and report submission.
- `helpers.py`: `login_required` decorator and `apology` response helper.
- `scoring.py`: Symptom scoring weights, ±14-day window filtering, and site status evaluation.
- `schema.sql`: SQLite table definitions for `users`, `sites`, `readings`, and `reports`.
- `seed.py`: Deterministic database creation and idempotent fixture seeding.
- `templates/`: `layout.html`, `index.html`, `site.html`, `login.html`, `register.html`, `apology.html`.
- `tests/test_scoring.py`: Unit tests covering score weights, window boundaries, missing satellite data, and disagreement thresholds.

#### Setup & Usage

```bash
cd watershed-pulse
pip install -r requirements.txt
rm -f watershed.db
python3 seed.py
PYTHONPATH=. pytest -v
flask --app app run --debug
```

#### Changes Since the CS50x Submission

- The gap is now calculated from the exact community average. Rounding first could push a gap just under 30 over the threshold.
- Sites with no satellite reading now use a 14-day window too, instead of every report ever made.
- The site page shows which reports count toward the score.
- Reports dated in the future are rejected.
- "Disagree" pins are drawn on top, so nearby sites no longer hide them on the map.
- Tests now cover the exact window and threshold edges.

#### Related Work

This project grew out of [AquaVision Lebanon](https://github.com/catshadow84/aquavision-lebanon), a water quality monitoring pipeline for Lebanese freshwater sites. Watershed Pulse does not use its data: every reading here is a sample.

#### Use of AI

I used Claude (Anthropic) to help narrow the project's scope, choose the demo sites and design the disagreement rule. After submission, Claude also reviewed the code and wrote the changes listed above, including the new tests.
