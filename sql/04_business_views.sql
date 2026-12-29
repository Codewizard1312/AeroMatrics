CREATE VIEW monthly_operations AS
SELECT Month,Airline,Route,COUNT(*) scheduled,SUM(IsCancelled) cancelled,
       SUM(IsDiverted) diverted,SUM(IsArrivalEligible) eligible,SUM(CASE WHEN IsArrivalEligible=1 AND ArrivalDelayMin<15 THEN 1 ELSE 0 END) on_time,
       SUM(CASE WHEN IsArrivalEligible=1 AND ArrivalDelayMin>=15 THEN 1 ELSE 0 END) delayed,
       AVG(CASE WHEN IsArrivalEligible=1 THEN ArrivalDelayMin END) mean_arr_delay,
       AVG(CASE WHEN IsArrivalEligible=1 AND ArrivalDelayMin>=15 THEN ArrivalDelayMin END) mean_positive_delay
FROM FactFlights GROUP BY Month,Airline,Route;
CREATE VIEW monthly_traffic AS
WITH a AS (SELECT Month,Airline,Route,SUM(Passengers) passengers,SUM(Seats) seats,SUM(RPM) rpm,SUM(ASM) asm,SUM(Departures) departures,SUM(BlockMinutes)/60.0 block_hours FROM FactTraffic GROUP BY Month,Airline,Route)
SELECT *, passengers*1.0/NULLIF(seats,0) seat_load_factor,rpm*1.0/NULLIF(asm,0) mileage_load_factor,
LAG(passengers,12) OVER(PARTITION BY Airline,Route ORDER BY Month) prior_12_observations,
(SELECT a2.passengers FROM a a2 WHERE a2.Airline=a.Airline AND a2.Route=a.Route AND a2.Month=date(a.Month,'-1 year')) AS prior_year_same_month_passengers
FROM a;
CREATE VIEW monthly_airport AS SELECT Month,Airline,airport,SUM(departures) departures,SUM(arrivals) arrivals,SUM(departures+arrivals) movements FROM (
SELECT Month,Airline,Origin airport,COUNT(*) departures,0 arrivals FROM FactFlights WHERE IsCancelled=0 GROUP BY Month,Airline,Origin
UNION ALL SELECT Month,Airline,Destination airport,0 departures,COUNT(*) arrivals FROM FactFlights WHERE IsCancelled=0 AND IsDiverted=0 GROUP BY Month,Airline,Destination
) GROUP BY Month,Airline,airport;
CREATE VIEW monthly_cause AS SELECT Month,Airline,Route,Cause,SUM(DelayMinutes) delay_minutes FROM FactDelayCause GROUP BY Month,Airline,Route,Cause;
CREATE VIEW monthly_profitability AS
SELECT Month,Airline,Route,Scenario,SUM(RevenueUSD) revenue,SUM(OperatingCostUSD) cost,SUM(ProfitUSD) profit,SUM(ProfitUSD)/NULLIF(SUM(RevenueUSD),0) margin,
DENSE_RANK() OVER(PARTITION BY Month,Scenario ORDER BY SUM(ProfitUSD) DESC) route_rank
FROM FactEconomics GROUP BY Month,Airline,Route,Scenario;
CREATE VIEW monthly_fleet AS SELECT Month,Airline,AircraftType,SUM(Departures) departures,SUM(BlockMinutes)/60.0 block_hours,SUM(BlockMinutes)/60.0/NULLIF(SUM(Departures),0) hours_per_departure FROM FactTraffic GROUP BY Month,Airline,AircraftType;
CREATE VIEW monthly_fares AS SELECT Month,Airline,Route,SUM(FareUSD*ScenarioPassengers)/NULLIF(SUM(ScenarioPassengers),0) simulated_weighted_fare,SUM(ScenarioPassengers) simulated_passengers FROM FactFare GROUP BY Month,Airline,Route;
