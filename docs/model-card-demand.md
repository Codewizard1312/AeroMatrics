# National passenger forecast model card

**Data:** 48 published monthly US scheduled-airline domestic + international passenger observations, Jan 2022–Dec 2025, rounded millions. This is not simulated route traffic and is not extrapolated to individual carriers/routes.

**Comparison:** Seasonal naive (prior-year same month), trailing 3-month mean and seasonal drift. Training start Jan 2022. For Jan–Jun 2025 validation, the December 2024 origin uses history through Dec 2024. Seasonal naive has lowest validation MAE (1.433M vs 6.567M moving average and 4.658M seasonal drift). Select before testing. Test forecast origin Jun 2025, test Jul–Dec 2025. Actual held-out MAE 1.150M, RMSE 1.432M, WAPE 1.391%. The selected method is the baseline — no claim of improvement over seasonal naive.

**Uncertainty:** pooled pre-test rolling-origin absolute errors, empirical 90th percentile half-width 5.6 million; bounded lower forecast at zero. Coverage was 6/6 on the small holdout; this does not guarantee future 90% coverage. Forecast vintage is Dec 31 2025, Jan–Jun 2026 point and interval estimates. This is a reproducibility exercise frozen at an older historical origin, not live estimates or claims about actual 2026 demand.

Source tables and manifest: `data/README.md`. Model method/metrics: `models/metrics/demand.json`; scored backtest and forecast: `data/curated/FactDemandForecast.csv`.
