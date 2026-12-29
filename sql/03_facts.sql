CREATE UNIQUE INDEX ix_flightkey ON FactFlights(FlightKey);
CREATE UNIQUE INDEX ix_traffickey ON FactTraffic(TrafficKey);
CREATE UNIQUE INDEX ix_economicskey ON FactEconomics(EconomicsKey);
CREATE UNIQUE INDEX ix_causes ON FactDelayCause(FlightKey,Cause);
CREATE VIEW eligible_flights AS SELECT * FROM FactFlights WHERE IsArrivalEligible=1;
CREATE VIEW economics_baseline AS SELECT * FROM FactEconomics WHERE Scenario='Baseline';
