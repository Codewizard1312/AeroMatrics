# Data dictionary

| Table | Grain / key | Evidence / notes |
|---|---|---|
| DimDate | Date | contiguous calendar day; date key, month, year, quarter, weekday, ISO week; manually mark as date table |
| DimMonth | Month | calendar month, sortable year-month, covers public, demo, forecast ranges |
| DimAirline | Airline | fictional demo operator; in import mode source carrier code |
| DimOriginAirport / DimDestinationAirport | Origin / Destination | role-playing keys, illustrative airport codes (no verified coordinates) |
| DimRoute | Route | directed origin–destination; median segment miles |
| DimAircraftType | AircraftType | illustrative type or reported type |
| DimAircraft | Aircraft | demo pseudonymous tail or hashed source tail; Unknown allowed |
| DimDelayCause | Cause | five categories |
| DimScenario | Scenario | Baseline, Growth, Fuel stress |
| FactFlights | FlightKey | one scheduled leg, date/month, airline, route, origin/destination, illustrative aircraft/tail, local scheduled hour/HHMM, signed delays (minutes), eligibility, cancellation/diversion, elapsed minutes, evidence |
| FactDelayCause | FlightKey × Cause | reported or modeled minutes only on eligible delayed legs; no relationship to FactFlights |
| FactTraffic | TrafficKey | month × airline × directed route × type × service class; non-stop segment passengers, seats, performed departures, miles, ramp minutes, seats/dep, RPM, ASM |
| FactEconomics | EconomicsKey | one traffic-cell × scenario; prices/USD, fuel/US gallons, CO₂ kg, scenario seats/pax/RPM/ASM, fixed/variable/fuel cost, revenue, operating contribution, breakeven, assumptions; simulated |
| FactFare | FareKey | baseline synthetic route-month-type fare cell, weighted by scenario passengers; no DB1B sample or actual ticket observation |
| FactCustomer | ResponseKey | fictional anonymized survey cell, 1–5 satisfaction/service scores, 0–10 recommendation, synthetic class/complaint; demo-only |
| FactDelayRisk | FlightKey | held-out retrospective eligible flight only, score probability, selected threshold, high risk, actual label, version and cohort |
| FactNationalPassenger | Month | rounded millions on US scheduled airlines domestic + international; public; no route/carrier keys |
| FactDemandForecast | Month × Series | Actual, Backtest, Forecast; national millions; origin, method and empirical uncertainty interval. Actual values included only for Actual/Backtest; forecast unknown |
| DelayCalibration | Band | fixed held-out calibration bin, count, avg probability, observed fraction; independent static analysis |

Exact field names and inferred M/TMDL types: `powerbi/model-spec.json` and `data/source_manifest.csv`. Null delay on cancelled/diverted means unavailable, not zero. Noncancelled diversions are counted as separate operated events; arrival OTP excludes cancellations, diversions and missing arrival delay. Fleet activities are illustrative and do not infer aircraft maintenance or gate usage. Airport movement proxies are operated origin departures plus non-diverted destination arrivals; actual diverted arrival airport not inferred.

## Scenario assumptions
- Fare = 62 + 0.115 × distance (USD); change applies multiplicatively.
- Scenario seats = rounded baseline seats × (1 + capacity change); scenario passengers retain baseline load factor and do not exceed seats.
- Fuel volume = departures × distance miles × (0.84 + 0.0006 × seats per departure) × (1 + capacity change), a transparent illustrative approximation, not real burn data.
- Fuel price baseline USD 2.75/gallon; fixed USD 3,200 per departure; variable USD 28/passenger. Capacity changes hold departure count fixed, and model fuel scaling as a simplified sensitivity assumption.
- Estimate combustion CO₂ = gallons × **9.75 kg CO₂ per U.S. gallon kerosene-type jet fuel**, EPA 2025 GHG Emission Factors Hub, Table 2 (https://www.epa.gov/system/files/documents/2025-01/ghg-emission-factors-hub-2025.pdf#page=2). No lifecycle/upstream, non-CO₂, contrail or audited inventory claim.
- Breakeven load = (fixed + fuel) / sum(seats × [fare − per-passenger variable cost]); blank on non-positive denominator. Economic scenario is not causality or an airline's audited accounting.
