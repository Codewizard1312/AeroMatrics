![AeroMetrics conceptual project cover](assets/aerometrics-linkedin.png)

# AeroMetrics — Enterprise Aviation Intelligence

**Author:** Ayush Bhushan · Data Analyst / AI-ML Engineer portfolio

A local-first analytics engineering and predictive intelligence project for airline operations, passenger traffic, disruptions, fleet and scenario-based commercial planning. AeroMetrics combines a reproducible Python/SQLite pipeline, a Power BI semantic-model authoring kit, and a separate 12-page offline analytics preview.

**Native Power BI project:** open [AeroMetrics.pbip](AeroMetrics.pbip) in current Power BI Desktop on Windows, keeping the adjacent report and semantic model folders together. Use **Home > Refresh** to load the bundled data. All 426 PBIP/PBIR definition files, visual bindings, page navigation and embedded data hashes passed static validation; Power BI Desktop execution and rendering remain unverified. See the [PBIP opening guide](docs/open-pbip.md).

## Start here

- [Download compressed offline preview and SQLite database](artifacts/AeroMetrics-generated-outputs.zip) — extract with python scripts/unpack_outputs.py, or unzip at the repository root. Open preview/AeroMetrics-demo.html in a browser. It has 12 page views, six cards and panels per page, year/operator/route filters, reset, predefined/custom scenarios and retrospective threshold adjustment. This is **not a Power BI report**.
- [Windows/Power BI setup and native acceptance steps](docs/setup-windows.md)
- [Power BI TMDL View authoring script](powerbi/AeroMetrics_Model.tmdl)
- [Data source manifest](data/source_manifest.csv) · [Data dictionary](docs/data-dictionary.md)
- [Verification](docs/verification.md) · [Test log](docs/test-results.txt)

## Scope and data integrity

Aviation data is fragmented across flight-level, monthly traffic, sampled fares and accounting sources. This project keeps those grains separate.

| Evidence class | Included scope |
|---|---|
| PUBLIC | 48 monthly published US scheduled-airline passenger observations, Jan 2022–Dec 2025, domestic + international, rounded millions. Source: US DOT Bureau of Transportation Statistics |
| SIMULATED | 32,880 scheduled demo legs (Jan 2023–Dec 2025), 11,053 traffic cells, 39,565 cause rows, 33,159 scenario cells, 8,000 survey responses; four fictional operators and illustrative directed routes |
| DERIVED | National forecast/backtest, trained delay scores from synthetic data, aggregates and curated dimension outputs |

The flight, capacity, accounting, fare, customer and fuel records in the default demonstration are not real airline performance. No synthetic route record is linked to public national totals. Full BTS On-Time / T-100 downloads were not available in the restricted workspace; a tested schema-adapter/reference importer is provided for user-exported public CSVs. Real geography, weather, full route profitability and actual tickets are not claimed. The national forecast origin is frozen at December 2025, not live forecasting.

Public source references: [BTS Jan 2022–Jan 2025](https://www.bts.gov/newsroom/monthly-passengers-us-scheduled-airlines-domestic-international-january-2022-january-2025) and [BTS Dec 2022–Dec 2025](https://www.bts.gov/newsroom/monthly-passengers-us-scheduled-airlines-domestic-international-december-2022-december). See [Data README](data/README.md) for exact import scopes and links.

## Architecture

![AeroMetrics pipeline](docs/architecture.png)

- Python/pandas normalization, deterministic generated demo, source manifest with hashes, schema/quality checks.
- SQLite curated tables, numbered staging, dimensions, facts, business views, and quality scripts; CTEs, weighted ratios, period comparisons, window functions and route ranks.
- scikit-learn chronological model development and serialized delay model, deterministic real-data national forecasting.
- Power Query M CSV partitions, 20-table TMDL authoring script, 48 single-direction relationship definitions, 101 DAX measures, dark navy theme, 12 native PBIR pages and their reproducible layout blueprints.
- Responsive offline HTML portfolio demo, 12 views, independent national and scenario scopes; no external API, credentials or runtime service.

![Grouped semantic model](docs/model-diagram.png)

## 12 report page specifications

All Power BI layout specs define 1600×900 canvases, navigation, page-level source labels, six cards and six panels. The offline analytics preview implements the 12 corresponding business views, using local JavaScript rather than the Power BI rendering engine.

| # | Page | Analytical focus |
|---:|---|---|
| 1 | Executive & Airline Performance | Scheduled, OTP, cancellation, weighted loads and route scorecard |
| 2 | Passenger Traffic Intelligence | Segment passengers, seats, RPM/ASM and load factor |
| 3 | Airport Operations | Departure and non-diverted arrival proxies, local hour, rates |
| 4 | Flight Delay Intelligence | Eligible delay causes, severity and held-out risk |
| 5 | Cancellation & Disruption | Scheduled denominator, reasons and disruption patterns |
| 6 | Route Profitability | SIMULATED economics, fare/capacity/fuel scenarios |
| 7 | Fleet Utilization | Aircraft groups, hours and observed/demo aircraft-day |
| 8 | Fuel & Sustainability | SIMULATED fuel volume/cost and combustion CO₂ |
| 9 | Ticket Pricing & Revenue | SIMULATED weighted fare, yield, variance |
| 10 | Customer Experience | SIMULATED rating, complaint, satisfaction and NPS |
| 11 | Seasonal Demand | Real national series plus independent demo route capacity |
| 12 | Predictive Intelligence & Strategy | Public national forecast, synthetic delay model, scenario review |

See [dashboard guide](docs/dashboard-guide.md) and [exact visual layout](powerbi/report-layout.json). Native screenshots are intentionally absent; only capture authentic Desktop screenshots after opening and refreshing the PBIP in Power BI Desktop.

## Predictive evaluation

### Delay classifier — SIMULATED operations only

Target: eligible noncancelled, nondiverted arrival delay ≥15 min. Pre-departure static schedule features; no outcome leakage. Compared logistic regression and histogram gradient boosting, selected on validation PR AUC. Held-out Jul 20–Dec 31 2025 (4,840 simulated records); threshold 0.22 selected on validation.

| Metric | Histogram gradient boosting | Base-rate baseline |
|---|---:|---:|
| PR AUC | 0.3899 | 0.2504 |
| ROC AUC | 0.6594 | 0.5000 |
| Precision | 0.3358 | 0.2504 |
| Recall | 0.6848 | 1.0000 |
| F1 | 0.4506 | 0.4005 |
| Brier score (lower better) | 0.1762 | 0.1877 |

Held-out subgroup metrics by operator, origin and season are included in [delay metrics](models/metrics/delay.json). This is a methodological demonstration, not proven real-world accuracy. See [delay model card](docs/model-card-delay.md).

### National demand forecasting — PUBLIC statistics

Selected seasonal naive over trailing moving average and seasonal drift on Jan–Jun 2025 validation. Held-out July–December 2025: **MAE 1.15M**, RMSE 1.432M, WAPE 1.391%, empirical interval coverage 6/6 test months. Seasonal naive is also the baseline, so there is no improvement claim over baseline. 90th-percentile pre-test residual interval half width 5.6M; a six-month holdout does not establish future coverage. Forecast vintage Dec 2025, Jan–Jun 2026. See [demand metrics](models/metrics/demand.json) and [model card](docs/model-card-demand.md).

## Computed example insights

- PUBLIC: the 2025 sum of the published rounded monthly US scheduled-airline passenger series is 972.0M; July 2025 is the maximum in this four-year series (92.2M). The monthly values include both domestic and international traffic.
- SIMULATED: the demo has 32,150 eligible arrivals, 24,237 on-time arrivals (75.39%), and weighted seat load factor 79.65% (4,121,005 segment passengers / 5,173,996 seats). These are **not** observations of US airlines.
- SIMULATED: baseline route contribution is derived from the stated fare/fuel/fixed/variable costs. A 15% fuel-price stress increases fuel spend by exactly 15% at fixed capacity and other assumptions, which is checked in the tests. This does not represent actual airline accounting or price elasticity.

The numeric check totals are in [oracle-totals.json](docs/oracle-totals.json).

## Reproduce from a clean checkout

Requirements: Python 3.12, modern browser, SQLite via Python standard library. Node.js is optional for offline UI logic tests. No billing or API keys.

    python -m pip install -r requirements.txt
    python scripts/rebuild.py
    python -m unittest discover -s tests -v
    node --check preview/app.js
    node scripts/verify_preview_logic.js

Windows: run scripts/rebuild.ps1 or the commands above. Curated CSVs and the serialized model are bundled. The ready SQLite DB and self-contained HTML are preserved byte-for-byte in artifacts/AeroMetrics-generated-outputs.zip to fit GitHub upload limits. Extract the archive at the repository root (or run python scripts/unpack_outputs.py); the HTML preview does not require Python to open. The rebuild command also regenerates both outputs. Config: [default.json](config/default.json). CI workflow is included, locally equivalent tests run; remote CI execution is not claimed.

Optional real operational mode: obtain proper public BTS exports and follow [data ingestion instructions](data/README.md). The public-source importer has fixture coverage but not real large-file integration verification. Do not redistribute raw archives without review; keep them in ignored data/raw.

Power BI: use [setup guide](docs/setup-windows.md), current Desktop version and blank report. Markdown/JSON source assets are not PBIR definitions; no fake PBIX is generated.

## Verification and status

31 automated unittest tests passed; independent SQL business totals, data-quality checks and 9 SQL gates passed. Node DOM/canvas mock checks every preview page, filter-reset, scenario controls, threshold change and empty state. A Chromium launch was attempted but no binary was available. The native PBIP source now exists and passes static JSON schema, binding, geometry and snapshot-integrity tests. Power BI Desktop rendering, TMDL/M parsing, native DAX execution and refresh are pending; optional bookmarks/drill-through and a PBIX export are not included.

GitHub repository: [Codewizard1312/AeroMatrics](https://github.com/Codewizard1312/AeroMatrics), chosen by the project owner. Review the repository history for source-delivery evidence. Public Power BI publication and online gallery were not attempted; local delivery is free.

## Technical stack

Power BI authoring (TMDL, DAX, Power Query M), Python 3.12, pandas, NumPy, SQLite SQL, scikit-learn, joblib, Matplotlib diagram generation, HTML/CSS/JavaScript, unittest, optional Playwright/Chromium validation, CI workflow.

[LinkedIn text](docs/LinkedIn-description.md) and [rights/attribution](LICENSE.md). No open-source licence chosen on the owner's behalf.
