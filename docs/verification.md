# AeroMetrics delivery verification — 29 December 2026 (IST)

**Conclusion:** analytics source and offline demonstration completed for the available environment. Native Power BI report, real operational BTS archive integration, actual visual rendering, GitHub upload and online publication are not complete. No genuine PBIP/PBIX or actual Power BI screenshot exists in this package.

## Environment and evidence

- Linux development workspace; Python 3.12.16, pandas 2.2.3, NumPy 2.3.5, scikit-learn 1.8.0, joblib 1.5.3; SQLite standard library; Node.js 24.24.0.
- Microsoft Power BI Desktop unavailable, no Power BI/Tabular engine. Public Microsoft sources document TMDL createOrReplace, M partitions and PBIR formats; generated TMDL and theme are **not engine/schema-import verified**.
- Direct full BTS archive acquisition unavailable in restricted network. Public 48-month national monthly data transcribed from two official BTS tables; operations and scenario data are seeded explicitly SIMULATED. Optional real-source CSV ingestion tested on small fixtures; not on actual full archives.
- The original AeroMetrics spelling returned HTTP 404; the project owner selected Codewizard1312/AeroMatrics. Repository metadata confirmed write access and an initial README-only commit. Source upload evidence is recorded in the repository history; no online deployment is claimed.
- Browser UI gate attempted via python scripts/verify_preview.py; failed to start Chromium: system wrapper targets missing /usr/lib/chromium/chromium (exit code 127). No browser screenshots fabricated. Node mock tests the actual embedded HTML data and application script, but cannot validate CSS/layout or actual browser rendering.

## Test ledger

| Gate | Command / evidence | Outcome |
|---|---|---|
| Rebuild | python scripts/rebuild.py; docs/rebuild-results.txt | PASS; 32,880 flight legs, 11,053 traffic cells, 39,565 delay-cause rows, 33,159 economics rows, 48 national months |
| Python data integrity | docs/data-quality.json | PASS; uniqueness, eligibility, key integrity, capacity, economics identities, public separation |
| SQLite | docs/sql-quality.json | PASS; 9 independent SQL gates and oracle totals |
| Unittest | python -m unittest discover -s tests -v; docs/test-results.txt | PASS; 31/31 |
| ML model reproduction | test_ml.py + serialized model + metrics | PASS; chronological partitions, no target leakage, predictions reproduced, subgroup totals checked, national forecast and intervals reproduced |
| Static authoring references | test_report_structure.py | PASS; 20 tables, 48 FK/PK validated links, 101 named formula definitions, 12 pages/72 card bindings/72 visual specs, geometry and field references |
| DAX execution | docs/oracle-totals.json + dax/validation-query.dax | BLOCKED, no tabular engine; independent source oracle available |
| TMDL/PBIR native structure | powerbi/AeroMetrics_Model.tmdl + model-spec.json + report-layout.json | TMDL authored from documented syntax; native apply blocked, PBIP/PBIR not produced |
| Offline preview logic | node --check preview/app.js; node scripts/verify_preview_logic.js; docs/preview-logic-verification.json | PASS; 12 pages, 6 KPIs and 6 panels each, filters/reset, scenario preset/custom, threshold, empty state |
| Visual browser/Desktop check | original verify_preview.py browser test attempt | BLOCKED; Chromium binary missing, no Windows Desktop |
| Source confidentiality | raw directory empty, no API keys/credentials needed, fictional operators, source attribution and licence status | PASS for bundled demo scope |
| GitHub & cloud deployment | Owner-selected Codewizard1312/AeroMatrics; initial repository inspection | TARGET VERIFIED; source delivery tracked in Git history; online deployment not attempted |

## Native page status (12 visible page layouts)

All 12 authoring page specs have 1600 × 900 canvases, six KPIs, six visual specs, validated static field and measure references, no geometry overlap and matching offline preview logic. **No native page rendered or DAX executed**. Data test indicates static/Python/SQL evidence available; not native execution.

| Page | Source | Authoring layout + offline implementation | Data + static bindings | Desktop check |
|---|---|---|---|---|
| Executive | SIMULATED flight + traffic | Complete | PASS | Blocked |
| Passenger traffic | SIMULATED monthly traffic | Complete | PASS | Blocked |
| Airport operations | SIMULATED flight | Complete | PASS | Blocked |
| Flight delays | SIMULATED flight/cause + held-out risk | Complete | PASS | Blocked |
| Cancellation | SIMULATED flight | Complete | PASS | Blocked |
| Route profitability | SIMULATED economics | Complete | PASS | Blocked |
| Fleet utilization | SIMULATED traffic/flight | Complete | PASS | Blocked |
| Fuel | SIMULATED economics; EPA factor | Complete | PASS | Blocked |
| Ticket pricing | SIMULATED fare + economics | Complete | PASS | Blocked |
| Customer experience | SIMULATED survey | Complete | PASS | Blocked |
| Seasonal demand | PUBLIC national + separate SIMULATED traffic | Complete | PASS | Blocked |
| Predictive strategy | PUBLIC & DERIVED national / SIMULATED delay model | Complete | PASS | Blocked |

## Actual model evidence

- Delay classifier: held-out 4,840 simulated records, Jul 20–Dec 31 2025; PR AUC 0.3899 vs 0.2504 base-rate; ROC AUC 0.6594 vs 0.50; precision 0.3358; recall 0.6848; F1 0.4506 vs 0.4005; Brier 0.1762. Validation-selected threshold 0.22. This is not validated on authentic flight data.
- National passenger seasonal naive: validation Jan–Jun 2025; held-out Jul–Dec 2025; MAE 1.15 million, RMSE 1.432 million, WAPE 1.3911%; baseline identical because selected method was seasonal naive. Empirical interval half width 5.6M and coverage 6/6 test months. Forecast origin Dec 2025, six-month horizon, not a current forecast. Machine-readable metrics/model cards supplied.

## Open work and actions

1. Run Power BI Desktop on Windows. Follow setup-windows.md; apply TMDL to a blank file, refresh, validate DAX against oracle, assemble visuals from report-layout.json and confirm all native acceptance gates. Only then save actual .pbip/.pbix and genuine screenshots.
2. Open the offline HTML preview in an actual browser, inspect all pages and mobile behavior. If local Playwright/Chromium installed, run verify_preview.py; update verification with real evidence. Do not substitute mock assertions for visual inspection.
3. Download aligned BTS operational and traffic exports if real flight-level analytics are desired. Confirm source identity/grain/coverage; adapt importer for large-data chunking or SQL staging. Retrain and evaluate on public operations; never cite the synthetic delay model as real accuracy. Add verified airport metadata before native geographic visuals.
4. Repository: https://github.com/Codewizard1312/AeroMatrics, selected by the owner. Avoid paid Power BI service or paid trials; optional GitHub Pages demonstration must be separately reviewed and verified.

The requested zero-cost approach uses already available local Python and offline HTML. No paid services, credentials, fabricated report files or unverified deployment links were used.

## Repository packaging
The generated SQLite database and self-contained HTML preview exceeded the connector transport limit and are included as byte-identical compressed members of artifacts/AeroMetrics-generated-outputs.zip. The accompanying SHA-256 manifest and scripts/unpack_outputs.py validate and restore both outputs. All source inputs, curated CSVs, documentation, Power BI authoring files and trained model remain directly present.
