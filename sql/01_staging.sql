-- Curated CSVs imported by the Python orchestrator with explicit type normalization.
CREATE VIEW stg_flights AS SELECT *, CASE WHEN IsArrivalEligible=1 AND ArrivalDelayMin>=15 THEN 1 WHEN IsArrivalEligible=1 THEN 0 END AS delay_flag FROM FactFlights;
CREATE VIEW stg_traffic AS SELECT *, CASE WHEN Seats>0 THEN CAST(Passengers AS REAL)/Seats END AS load_factor FROM FactTraffic;
CREATE INDEX ix_flights_date_carrier ON FactFlights(Date,Airline);
CREATE INDEX ix_traffic_month_route ON FactTraffic(Month,Route);
