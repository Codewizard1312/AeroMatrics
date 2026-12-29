# Dashboard walkthrough (12 visible pages)

The native canvas blueprint is 1600 × 900 and provides the exact field/measure bindings, visual titles, types and positions. Every page has six KPI cards and six analytical panels. The separate HTML preview implements the same business questions with locally computed charts and tables, navigation, filters, reset and scenario/threshold changes. It is not a native Power BI rendered dashboard.

| Page | Purpose | Default evidence |
|---|---|---|
| Executive & Airline Performance | Operational scorecard, volume, OTP and cancellations | SIMULATED operations and traffic |
| Passenger Traffic Intelligence | Demand, capacity, weighted load factor | SIMULATED route traffic |
| Airport Operations | Origin departures, non-diverted destination arrivals and local scheduling | SIMULATED; no observed runway/gate data |
| Flight Delay Intelligence | Delay causes, eligible denominators and retrospective risk | SIMULATED, held-out classifier |
| Cancellation & Disruption | Scheduled denominator, causes, operator/route comparisons | SIMULATED |
| Route Profitability | Illustrative USD revenue, contribution, cost and break-even | SIMULATED |
| Fleet Utilization | Aircraft types, block hours, observed/demo aircraft-days | SIMULATED; not maintenance/health |
| Fuel & Sustainability | Illustrative fuel spending, intensity and combustion CO₂ | SIMULATED, EPA conversion factor |
| Ticket Pricing & Revenue | Weighted scenario fare, yield and variance | SIMULATED; no actual tickets |
| Customer Experience | Synthetic 1–5 ratings and 0–10 recommendation | SIMULATED |
| Seasonal Demand | Separate public national month series and simulated capacity | PUBLIC aggregate + SIMULATED route |
| Predictive Intelligence & Strategy | Public national backtest/forecast and simulated held-out delay risk | PUBLIC + DERIVED and SIMULATED |

Filter notes: selecting an operator or route does not imply a filter on the real national US series. Select 2022 to see public national history without demo operations; 2026 shows the older forecast vintage only. Do not claim that route metrics reconcile to national data. Preset scenario calculations affect economics only; use Custom in the HTML preview for fare/fuel/capacity controls. The default model threshold was chosen on validation, and the preview permits retrospective threshold sensitivity analysis. No real-time operational or safety claims.

Maps, route lines, real weather, DB1B sampled ticket data, real financial accounting, actual aircraft turnaround, verified geographic coordinates, live routing, paid visuals, Power BI service publication and native drill-through/tooltip execution are not bundled as verified completions.
