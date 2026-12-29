CREATE VIEW quality_checks AS
SELECT 'flight_orphan_airline' check_name,COUNT(*) failures FROM FactFlights f LEFT JOIN DimAirline d ON f.Airline=d.Airline WHERE d.Airline IS NULL
UNION ALL SELECT 'traffic_orphan_route',COUNT(*) FROM FactTraffic f LEFT JOIN DimRoute d ON f.Route=d.Route WHERE d.Route IS NULL
UNION ALL SELECT 'flight_eligibility',COUNT(*) FROM FactFlights WHERE IsArrivalEligible<>(IsCancelled=0 AND IsDiverted=0 AND ArrivalDelayMin IS NOT NULL)
UNION ALL SELECT 'traffic_invalid_capacity',COUNT(*) FROM FactTraffic WHERE Passengers<0 OR Seats<0 OR Passengers>Seats
UNION ALL SELECT 'cause_orphan',COUNT(*) FROM FactDelayCause c LEFT JOIN FactFlights f ON c.FlightKey=f.FlightKey WHERE f.FlightKey IS NULL OR f.IsDelayed<>1
UNION ALL SELECT 'scenario_identity',COUNT(*) FROM FactEconomics WHERE ABS(RevenueUSD-OperatingCostUSD-ProfitUSD)>.001
UNION ALL SELECT 'public_scope',COUNT(*) FROM FactNationalPassenger WHERE Evidence<>'PUBLIC'
UNION ALL SELECT 'operational_total_mismatch',CASE WHEN (SELECT SUM(scheduled) FROM monthly_operations)=(SELECT COUNT(*) FROM FactFlights) THEN 0 ELSE 1 END
UNION ALL SELECT 'passenger_total_mismatch',CASE WHEN (SELECT SUM(passengers) FROM monthly_traffic)=(SELECT SUM(Passengers) FROM FactTraffic) THEN 0 ELSE 1 END;
