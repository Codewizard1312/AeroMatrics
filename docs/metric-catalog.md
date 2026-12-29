# DAX metric catalog

101 authoring measures; engine evaluation pending. All reside in FactFlights. For complete formulas see powerbi/dax/measures.dax.

| Measure | Folder | Format |
|---|---|---|
| Scheduled Flights | Operations | #,##0 |
| Cancelled Flights | Operations | #,##0 |
| Operated Flights | Operations | #,##0 |
| Diverted Flights | Operations | #,##0 |
| Cancellation Rate | Operations | 0.0% |
| Arrival Eligible Flights | Operations | #,##0 |
| On-Time Arrivals | Operations | #,##0 |
| On-Time Performance % | Operations | 0.0% |
| Delayed Flights | Operations | #,##0 |
| Delay Rate | Operations | 0.0% |
| Mean Arrival Delay Min | Operations | 0.0 |
| Mean Positive Delay Min | Operations | 0.0 |
| Median Arrival Delay Min | Operations | 0.0 |
| Departure Eligible Flights | Operations | #,##0 |
| On-Time Departures | Operations | #,##0 |
| Departure OTP % | Operations | 0.0% |
| Non-Diverted Operated Flights | Operations | #,##0 |
| Delay Cause Minutes | Disruptions | #,##0 |
| Reported Cause Flights | Disruptions | #,##0 |
| Cause Coverage % | Disruptions | 0.0% |
| Passengers | Traffic | #,##0 |
| Available Seats | Traffic | #,##0 |
| Traffic Departures | Traffic | #,##0 |
| RPM | Traffic | #,##0 |
| ASM | Traffic | #,##0 |
| Seat Load Factor % | Traffic | 0.0% |
| Mileage Load Factor % | Traffic | 0.0% |
| Unused Seats | Traffic | #,##0 |
| Traffic Rows | Traffic | #,##0 |
| Block Hours | Fleet | #,##0.0 |
| Block Hours per Departure | Fleet | 0.00 |
| Observed Aircraft | Fleet | #,##0 |
| Aircraft Types | Fleet | #,##0 |
| Aircraft Days | Fleet | #,##0 |
| Flight Block Hours | Fleet | #,##0.0 |
| Hours per Observed Aircraft-Day | Fleet | 0.00 |
| Simulated Revenue | Economics (SIMULATED) | $#,##0 |
| Simulated Operating Cost | Economics (SIMULATED) | $#,##0 |
| Simulated Fuel Cost | Fuel (SIMULATED) | $#,##0 |
| Simulated Fixed Cost | Economics (SIMULATED) | $#,##0 |
| Simulated Variable Cost | Economics (SIMULATED) | $#,##0 |
| Simulated Fuel Gallons | Fuel (SIMULATED) | #,##0 |
| Simulated CO2 Kg | Fuel (SIMULATED) | #,##0 |
| Scenario Seats | Scenario | #,##0 |
| Scenario Passengers | Scenario | #,##0 |
| Scenario RPM | Scenario | #,##0 |
| Scenario ASM | Scenario | #,##0 |
| Simulated Operating Profit | Economics (SIMULATED) | $#,##0;($#,##0) |
| Simulated Operating Margin % | Economics (SIMULATED) | 0.0% |
| Scenario Load Factor % | Scenario | 0.0% |
| Simulated Weighted Fare USD | Pricing (SIMULATED) | $#,##0.00 |
| Simulated Break-even Load Factor % | Economics (SIMULATED) | 0.0% |
| Simulated Fuel Gallons per 1000 RPM | Fuel (SIMULATED) | 0.00 |
| Estimated CO2 Tonnes | Fuel (SIMULATED) | #,##0.00 |
| Simulated Fare Observations | Pricing (SIMULATED) | #,##0 |
| Baseline Weighted Fare USD | Pricing (SIMULATED) | $#,##0.00 |
| Simulated Passenger Yield USD per RPM | Pricing (SIMULATED) | $0.000 |
| Survey Responses | Customer (SIMULATED) | #,##0 |
| Satisfied Responses | Customer (SIMULATED) | #,##0 |
| Satisfaction Rate | Customer (SIMULATED) | 0.0% |
| Mean Rating | Customer (SIMULATED) | 0.00 |
| Complaints | Customer (SIMULATED) | #,##0 |
| Promoters | Customer (SIMULATED) | #,##0 |
| Detractors | Customer (SIMULATED) | #,##0 |
| Simulated NPS | Customer (SIMULATED) | 0.0 |
| Mean Comfort | Customer (SIMULATED) | 0.00 |
| Mean Cleanliness | Customer (SIMULATED) | 0.00 |
| Mean Service | Customer (SIMULATED) | 0.00 |
| Mean Boarding | Customer (SIMULATED) | 0.00 |
| Scored Test Flights | Forecast | #,##0 |
| High Risk Flights | Forecast | #,##0 |
| Mean Delay Probability | Forecast | 0.0% |
| True Positive | Forecast | #,##0 |
| False Positive | Forecast | #,##0 |
| False Negative | Forecast | #,##0 |
| True Negative | Forecast | #,##0 |
| Test Precision | Forecast | 0.0% |
| Test Recall | Forecast | 0.0% |
| Test F1 | Forecast | 0.0% |
| Public National Passengers Millions | Public National | #,##0.0 |
| National Actual Millions | Public National | #,##0.0 |
| National Forecast Millions | Public National | #,##0.0 |
| National Forecast Lower Millions | Public National | #,##0.0 |
| National Forecast Upper Millions | Public National | #,##0.0 |
| National Backtest Prediction | Public National | #,##0.0 |
| National Backtest MAE | Public National | 0.00 |
| National Backtest WAPE | Public National | 0.0% |
| National Backtest Interval Coverage | Public National | 0.0% |
| Passenger Prior Year | Time intelligence | #,##0 |
| Passenger YoY % | Time intelligence | 0.0% |
| Passenger Rolling 12M | Time intelligence | #,##0 |
| Flight Prior Year | Time intelligence | #,##0 |
| Flight YoY % | Time intelligence | 0.0% |
| Route Passenger Rank | Traffic | #,##0 |
| Route Profit Rank | Economics (SIMULATED) | #,##0 |
| Observed National Months | QA | #,##0 |
| Delay Outcome Missing | QA | #,##0 |
| Scenario Baseline Revenue | Scenario | $#,##0 |
| Scenario Revenue Delta | Scenario | $#,##0 |
| Scenario Baseline Fuel Cost | Scenario | $#,##0 |
| Scenario Fuel Cost Delta | Scenario | $#,##0 |
