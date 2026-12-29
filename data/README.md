# Data sources and evidence classes

## Included public data
`public/bts_passengers_monthly.csv` — 48 monthly observations, Jan 2022–Dec 2025, rounded **millions of passengers** on U.S. scheduled airlines (domestic + international), not seasonally adjusted. The two BTS statistical tables overlap; the 2022 values are from the January 2022–January 2025 figure; 2023–2025 values were cross-checked/filled from December 2022–December 2025. Source:
- https://www.bts.gov/newsroom/monthly-passengers-us-scheduled-airlines-domestic-international-january-2022-january-2025
- https://www.bts.gov/newsroom/monthly-passengers-us-scheduled-airlines-domestic-international-december-2022-december

This is **not** domestic-only T-100 route data and does not join or reconcile to the simulated route population. Forecasts use only this aggregate series, and are frozen at Dec 2025 to demonstrate historical out-of-time evaluation.

## Included synthetic demonstration
The default build creates 2023–2025 flight legs using a random seed, fictional operators, illustrative route identifiers/distances and realistic-looking but invented delay distributions. The traffic cells are separately aggregated from simulated operated departure counts and invented capacity assumptions. No claim is made that these are actual airline observations. The economics, fuel, fares and customer survey are scenarios; all carry SIMULATED flags. Airport codes are illustrative real-world identifiers with no asserted observed operations, airport coordinates or actual airport congestion.

## Public operational ingestion
Full BTS flight and T-100 archives could not be downloaded in the restricted Linux workspace. No public flight-level records are included. To use public data, download consistent complete monthly exports from:
- Reporting Carrier On-Time Performance: https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=&gnoyr_VQ=FGJ
- T-100 Domestic Segment (All Carriers): https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=b0-gvzr&gnoyr_VQ=GEE

Use aligned domestic passenger-service rows, ideally 36+ contiguous complete months, for the same reporting carrier population. Preserve raw source identifiers, dates and code history. BTS export schemas and reporting carrier identifiers vary; inspect data dictionaries and adapt aliases if needed. Put CSVs under local `data/raw` (ignored by Git). Prefer stable carrier and airport identifiers if available. The supplied reference importer handles common selected export column names, rejects ambiguous duplicates and does not assert coverage for unmatched code systems. Check sample schemas first; it has fixture tests, not a full real archive integration test. Input files need:
- Flights: FlightDate, Reporting_Airline, Origin, Dest, Flight_Number_Reporting_Airline, CRSDepTime, Distance, Cancelled, Diverted, ArrDelay, DepDelay, ActualElapsedTime, optional Tail_Number, Cancellation_Code, CarrierDelay, WeatherDelay, NASDelay, SecurityDelay, LateAircraftDelay.
- Traffic: Year, Month, UniqueCarrier or Carrier, Origin, Dest, AircraftType, Class, Passengers, Seats, DepPerformed, Distance, RampTime (common uppercase aliases also supported). Filter to appropriate passenger service class and compatible reporting scope before import.

Run: `python scripts/rebuild.py --flights data/raw/ontime_2023.csv data/raw/ontime_2024.csv data/raw/ontime_2025.csv --traffic data/raw/t100_2023.csv data/raw/t100_2024.csv data/raw/t100_2025.csv`. Use actual filenames. The importer reads locally into pandas; for larger exports on 8 GB RAM, use prefiltered subsets or implement a chunked staging database rather than importing nationwide multi-year flight leg archives in one process. Public-mode feature evaluation will retrain; public datasets remain distinct from synthetic surveys and financial scenarios.

Check `source_manifest.csv` for file hashes, row counts, evidence flags, fields and limitations. The raw public statistical counts are bundled as the authoritative local input, so the default rebuild works offline.
