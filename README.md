# BMI706 · Measles Observatory

An interactive dashboard for exploring measles incidence and vaccination coverage by country, year and WHO region. It has three linked views: a **Global map**, **Trends per country** and a **Regional comparison**. It is built with JavaScript and [D3.js](https://d3js.org), and runs entirely in the browser; Python prepares the data and serves the files.

**Live demo:** https://bmi706deploy.onrender.com (hosted on Render's free plan, so the first load after a quiet period can take up to a minute)

## Install and run

Requires Git and Python 3 (tested with 3.14.2). 

```sh
git clone https://github.com/megancoden/bmi706.git
cd bmi706/measles-observatory
python3 server.py
```

Open http://127.0.0.1:8000 (press Ctrl+C to stop; use `--port 8001` if 8000 is busy). To run a specific release, run `git checkout v1.0` (or another tag) first.

The production version on Render uses Flask and gunicorn. All Python dependencies are pinned in `requirements.txt` (`pip install -r requirements.txt`, then `gunicorn app:app`).

## Data

The cleaned dataset is committed in `dist/`, so the app runs straight after cloning. To download the WHO data yourself and rebuild it (standard library only):

```sh
python3 download_who_data.py   # saves 3 WHO tables to ../../data
python3 build_who_data.py      # writes dist/who_measles.csv and dist/who_measles_official.csv
```

Both scripts accept `--data-dir PATH`. If the download fails with `CERTIFICATE_VERIFY_FAILED` on macOS, run *Install Certificates.command* in your Python folder in `/Applications` once.

| File | WHO source (immunization data API) | Used for |
| --- | --- | --- |
| `who_measles_incidence_rate.csv` | `MT_AD_INC_RATE_LONG` | Measles cases per million, plus WHO's official global and regional estimates |
| `who_measles_coverage_mcv.csv` | `MT_AD_COV_NATIONAL_LONG` | MCV1 and MCV2 coverage (WUENIC estimates) |
| `who_countries_income.csv` | `REF_COUNTRIES` | WHO region, income group, development status, Gavi eligibility |

**Data terms.** Data © World Health Organization ([WHO Immunization Data portal](https://immunizationdata.who.int/global/wiise-detail-page/measles-reported-cases-and-incidence)), accessed 1 December 2026, used under WHO's [dataset terms](https://www.who.int/about/policies/publishing/data-policy/terms-and-conditions). The underlying data are reported by WHO Member States. WHO does not endorse this dashboard.

## Architecture overview

**Components**

- **Data scripts:** `download_who_data.py` fetches the WHO tables, and `build_who_data.py` cleans and joins them into the CSVs the app loads.
- **Frontend (`dist/`):** `index.html` and `style.css` hold the layout. `app.js` holds all the logic and draws the maps and charts with D3. `assets/` contains D3 and the world map boundaries.
- **Servers:** `server.py` serves `dist/` locally, and `app.py` (Flask) does the same on Render.

**Data flow**

```text
WHO API ──download_who_data.py──▶ raw CSVs ──build_who_data.py──▶ dist/who_measles*.csv
   ──▶ browser loads CSVs + world map ──▶ filter by page settings ──▶ summarise ──▶ map / trends / regional views
```

The build step keeps measles incidence and WUENIC MCV1/MCV2 coverage, and attaches each country's region, income group, development status and Gavi status. It writes one row per country and year. In the browser, `app.js` keeps the settings in one `state` object. Every change calls `render()`, which filters the data, computes summaries and redraws the current view.

**The three views**

- **Global map:** a world map colored by measles incidence or vaccination coverage (MCV1 or MCV2) for one year, or both maps side by side. A year slider with play shows change over time, and filters narrow it by income group, Gavi eligibility or development status.
- **Trends per country:** one country's measles incidence and vaccination coverage over time, in two stacked charts for a chosen range of years.
- **Regional comparison:** two regions (or Global) side by side, each with coverage and incidence over time. Below them, bar charts compare all six WHO regions for a single year.

**How the views are linked**

- Clicking a country on the Global map opens Trends per country for that country.
- Hovering a year on one trend chart highlights that year on both charts.
- On Regional comparison, the region dropdowns, small map and charts highlight the same regions.
- The current view and settings are saved in the URL, so the browser's Back and Forward buttons work and links can be shared.

## Releases

| Tag | Description |
| --- | --- |
| `v0.1` | Prototype used in our user study |
| `v1.0` | Final version, revised after the user study |

## AI use statement

We used **Claude Code** to help implement interface changes based on user-study feedback, write the data download script, and draft parts of this README. Team members decided what to build and reviewed and tested every change. 

## Third-party libraries and licenses

| Library or asset | Version | License |
| --- | --- | --- |
| [D3](https://d3js.org) (vendored in `dist/assets/`) | 7.9.2 | ISC |
| [Flask](https://flask.palletsprojects.com) and its dependencies: Werkzeug, Jinja2, MarkupSafe, itsdangerous, click | 3.1.3 (see `requirements.txt`) | BSD-3-Clause |
| [blinker](https://blinker.readthedocs.io) (Flask dependency) | 1.9.0 | MIT |
| [gunicorn](https://gunicorn.org) | 27.0.1 | MIT |
| [DM Sans](https://fonts.google.com/specimen/DM+Sans), [Manrope](https://fonts.google.com/specimen/Manrope) fonts (Google Fonts) | — | SIL Open Font License 1.1 |
| [geo-countries](https://github.com/datasets/geo-countries) map boundaries (Natural Earth) | — | ODC-PDDL (public domain) |
