let
    Source = Csv.Document(File.Contents(RootFolder & "\FactEconomics.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"EconomicsKey", type text}, {"Month", type date}, {"Airline", type text}, {"Route", type text}, {"Origin", type text}, {"Destination", type text}, {"AircraftType", type text}, {"Scenario", type text}, {"ScenarioSeats", Int64.Type}, {"ScenarioPassengers", Int64.Type}, {"ScenarioRPM", Int64.Type}, {"ScenarioASM", Int64.Type}, {"FareUSD", type number}, {"FuelGallons", type number}, {"FuelUSD", type number}, {"FixedUSD", Int64.Type}, {"VariableUSD", Int64.Type}, {"RevenueUSD", type number}, {"OperatingCostUSD", type number}, {"ProfitUSD", type number}, {"CO2Kg", type number}, {"BreakEvenLF", type number}, {"CapacityChange", type number}, {"FareChange", type number}, {"FuelPriceChange", type number}, {"Evidence", type text}}, "en-US")
in
    Typed
