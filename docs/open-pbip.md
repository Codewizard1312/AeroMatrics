# Open AeroMetrics in Power BI Desktop

1. Extract the entire `AeroMetrics-PBIP.zip` archive to a short Windows path such as `C:\AeroMetrics` (or clone this repository).
2. Keep `AeroMetrics.pbip`, `AeroMetrics.Report/` and `AeroMetrics.SemanticModel/` adjacent. Do not move the .pbip file by itself.
3. Install a current version of Microsoft Power BI Desktop for Windows. If your version requires it, enable **Power BI Project (.pbip)** and **Store reports using enhanced metadata format (PBIR)** in File > Options and settings > Options > Preview features, then restart Desktop.
4. Double-click `AeroMetrics.pbip` (or open it from Desktop). Click **Home > Refresh** to load the embedded 20-table snapshot into the local model cache. First load may take a little time.
5. Click the report pages or Ctrl+click the navigation buttons in Desktop edit mode. Test the filters and compare against the companion analytical source. Save a .pbix copy through Desktop if required.

The 12 report pages are native editable Power BI visuals, not HTML or report screenshots. The Power Query M partitions embed losslessly compressed CSVs so no data-folder parameters or credentials are needed. There is no prepopulated VertiPaq cache; refresh is required to populate it. This is the same curated data and semantic measures as the source project. Simulated operations/economics and public US national passenger series remain distinctly labeled; national data is not carrier- or route-level data. Static delay calibration bins do not respond to operational filters. The scenario slicer affects the scenario-based economics measures only.

## Validation and limitations

The native project definitions were validated statically against Microsoft's JSON schemas from microsoft/json-schemas commit `9466033818aa238128c918ea1082d5421a2d92d8`. All native visual field bindings, page navigation destinations, canvas bounds, non-overlap, measure/table/relationship counts and embedded data hashes passed. **Power BI Desktop is a Windows application; this environment has not opened the project, executed its DAX or Power Query M in Desktop, or rendered it.** The native layout and styling approximate the original design using editable visuals rather than pixel-identical browser graphics. Model semantics and Desktop render remain acceptance checks, so do not treat static validation as a successful Desktop launch. Bookmarks and drill-through pages described as optional in the older manual guide are not included.

Native base theme resource: Power BI CY19SU12, retrieved from the exported Adventure Works DW 2020 project in FabricTools/pbir-samples (commit `2713c2ed311583966df117e5b15632374b7b528d`, reference license in `docs/pbir-reference-LICENSE.txt`). AeroMetrics uses its own Midnight theme, layout, data and measures.

## Regenerate or validate

The full repo contains curated CSVs, source model metadata, definitions, analytical code and the build script. After updating the curated data with the existing Python pipeline, run `python scripts/build_pbip.py`, then refresh the report after opening in Power BI Desktop. Use a clean source checkout when regenerating. To repeat the JSON validation, install jsonschema, obtain Microsoft's JSON schema repository, and run `python scripts/validate_pbip.py /path/to/json-schemas`.
