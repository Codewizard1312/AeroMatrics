> **Native PBIP now available:** follow [open-pbip.md](open-pbip.md) first. The manual TMDL assembly instructions below are retained as an alternative workflow.

# Windows setup (Power BI Desktop)

## Ready now
1. Extract the source archive into a short path (for a GitHub clone, also extract artifacts/AeroMetrics-generated-outputs.zip at the repository root or run python scripts/unpack_outputs.py), e.g. `C:\AeroMetrics`. Open `preview\AeroMetrics-demo.html` in a modern browser for the **offline HTML preview**, which is not a PBIX/PBIP.
2. Install Python 3.12 and current Power BI Desktop from Microsoft Store or https://powerbi.microsoft.com/desktop/. No Power BI Pro or paid service is necessary for local analysis.
3. From PowerShell in the project root, run `python -m pip install -r requirements.txt`, `python scripts/rebuild.py`, and `python -m unittest discover -s tests -v`. The bundled CSVs and model are already built, so rebuilding is optional. To check JS logic use Node.js and `node scripts/verify_preview_logic.js`.
4. Open `powerbi\theme\aerometrics-theme.json` as a report theme via View → Themes → Browse for themes. It is documented JSON but has not been imported by Desktop in this build.

## Accelerated native semantic-model creation
**This is a TMDL view script, not a validated PBIP or PBIX.** Use a new, blank Power BI Desktop file; `createOrReplace` is destructive to objects of the same names in an existing model.

- Run `python scripts/prepare_tmdl.py --data-root data/curated --out AeroMetrics_Model_Local.tmdl`. This substitutes the actual local rooted CSV directory. Do not use the hardcoded example root unmodified.
- In a current version supporting TMDL view, open a blank Power BI report. Enable the preview/feature if needed, then open TMDL view. Open the generated TMDL script in a text editor and paste it into a new TMDL script tab. Inspect the model changes / preview and use Apply. If an error appears, do not accept an incomplete model; use the fallback below and record the exact message.
- Review Model view. Confirm 20 tables, 48 many-to-one single-direction relationships, no automatically created competing links, and measures in the FactFlights home table. **Mark DimDate as a date table using Date manually**. Set DimMonth.MonthLabel sort by YearMonthSort. Day slicers filter daily facts only; Month slicers filter all month-keyed facts. Public national facts do not respond to airline, route or scenario slicers.
- Press Refresh. Inspect field types, date parsing, query errors, and row counts. Run `powerbi/dax/validation-query.dax` in DAX Query View and compare with `docs/oracle-totals.json`. Test one airline and route/month filter, missing data and eligible arrival denominators.
- Model view relationships blueprint: `powerbi/model-spec.json`. M partitions: `powerbi/powerquery/*.pq`. DAX measures: `powerbi/dax/measures.dax` (create separately if falling back).

### Supported fallback if TMDL Apply is unavailable
Power Query → New Source → Blank Query; create parameter RootFolder (Text) pointing to the absolute data/curated folder. For each of the 20 tables, create a blank query named after the file stem and paste its .pq file from `powerbi/powerquery/` into Advanced Editor. Close & Apply. Manually create only the relationship pairs specified in model-spec.json, one-to-many from dimension to fact (single direction). Apply DAX measures one at a time in FactFlights. This composes the same semantic-model design using supported desktop authoring, without relying on undocumented binary formats.

## Build the 12 native report pages
Use `powerbi/report-layout.json` for exact visual type/title, field/measure bindings, geometry, slicers and KPIs. Every business page has a 1600×900 canvas specification, 6 cards, 6 visual panels, shared navigation and labels. The offline preview illustrates the analytics but is not an exported Power BI report.

- Set each page Canvas settings → Type Custom → Width 1600, Height 900.
- Add a native Page Navigator in the 218px sidebar. Add text boxes for title, evidence scope and footer.
- Add the four relevant month/operator/route/origin slicers and scenario single-select slicer, ensuring that pages with independent national measures explicitly show unfiltered national scope. Scope scenario slicers only to scenario pages; daily source pages need daily-specific slicers if desired. Use Edit interactions. Remove unrelated interactions deliberately.
- Place native card and chart/matrix visuals at the given geometry. Use the exact measure catalog; on standard charts aggregate explicit measures and set proper units. Route maps use ranked route bars instead, since reliable coordinate data is not bundled. Reliability bins use the isolated DelayCalibration table, which is fixed and not filter-sensitive.
- Optional: create disconnected what-if tables and individual measures in `powerbi/dax/what-if-parameters.dax`, then use one-value slicers. Add a reset bookmark (data settings enabled), Back buttons, native drill-through page with route field, and a tooltip page if desired. Hidden pages must not alter the 12 visible business page count. These steps are native implementation work, not already tested.
- Validate every page at presentation size. Test no-data, scenario changes, filters, bookmarks, sorting, formatting and navigation; run Performance Analyzer; save/reopen. Capture actual report screenshots into `assets/screenshots/` only after native rendering.
- Save As Power BI Project (.pbip) with PBIR enhanced report format if supported. Save a genuine .pbix separately if required. Never rename the source files to .pbix.

## Desktop acceptance (not done here)
Use Power BI Desktop's own engine to validate model syntax, all DAX calculations, relationships, schema/version, visual queries and clipping. This Linux environment has no Power BI Desktop or compatible engine, so the TMDL script/theme and visual blueprint are not certified as importable/report-ready until this is performed. If any error occurs, capture the actual message and fix before publishing or claiming completion.

Microsoft references:
- https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview
- https://learn.microsoft.com/en-us/power-bi/developer/embedded/projects-enhanced-report-format
- https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-scripts
- https://learn.microsoft.com/en-us/power-bi/transform-model/tmdl-view
