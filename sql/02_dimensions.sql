CREATE UNIQUE INDEX ix_date ON DimDate(Date);
CREATE UNIQUE INDEX ix_month ON DimMonth(Month);
CREATE UNIQUE INDEX ix_airline ON DimAirline(Airline);
CREATE UNIQUE INDEX ix_route ON DimRoute(Route);
CREATE UNIQUE INDEX ix_origin ON DimOriginAirport(Origin);
CREATE UNIQUE INDEX ix_destination ON DimDestinationAirport(Destination);
CREATE UNIQUE INDEX ix_type ON DimAircraftType(AircraftType);
