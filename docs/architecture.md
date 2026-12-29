# Architecture

AeroMetrics is local-first and reproducible. CSV + SQLite + scikit-learn avoid paid databases or APIs.

```mermaid
flowchart LR
    A[Public BTS national months] --> B[Public national forecast]
    C[Seeded synthetic flight and traffic generation] --> D[Normalized curated stars]
    E[Optional user BTS flight and T-100 CSVs] --> D
    D --> F[SQLite views and quality gates]
    D --> G[Chronological delay classification]
    D --> H[Illustrative scenario economics]
    D --> I[CSV import-ready fact and dimension tables]
    B --> I
    G --> I
    H --> I
    I --> J[Power BI TMDL authoring script]
    I --> K[Offline HTML preview — 12 pages]
    J --> L[Native Power BI Desktop assembly and verification — pending]
```

Public national data never joins simulated route/airline facts; it shares only a date key for independent time selection. The Month dimension filters month-keyed facts; Date filters daily facts without relating Date to Month (prevents ambiguous filter paths). Dimension-to-fact relationships only, no fact-to-fact relationships, no synthetic scenario values represented as accounting data. In imported public mode, the synthetic survey is intentionally unlinked from actual airlines/routes.

The delay model stores held-out probabilities, a selected validation threshold, independent baseline metrics and a serialized training pipeline. National demand forecast is deterministic and reproducible from the public CSV and method version; it does not need a pickled artifact.

The offline preview includes a client-side fixed set of data (self-contained HTML), rendering 12 page views, year/operator/route filters, reset and scenario presets/custom sliders; all inputs update only appropriate scopes. Browser rendering was unavailable in the selected container (Chromium wrapper references a missing binary). Node logic tests exercise every page, filtered state, preset/custom scenario, threshold and no-data selection; they do not prove CSS layout or visual fidelity in a real browser.
