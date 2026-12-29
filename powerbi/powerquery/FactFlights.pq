let
    Source = Csv.Document(File.Contents(RootFolder & "\FactFlights.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Date", type date}, {"Airline", type text}, {"Origin", type text}, {"Destination", type text}, {"DistanceMiles", Int64.Type}, {"AircraftType", type text}, {"Route", type text}, {"Month", type date}, {"MonthOfYear", Int64.Type}, {"DayOfWeek", Int64.Type}, {"ScheduledHour", Int64.Type}, {"ScheduledDepartureHHMM", Int64.Type}, {"FlightNumber", Int64.Type}, {"FlightKey", type text}, {"Aircraft", type text}, {"IsCancelled", Int64.Type}, {"IsDiverted", Int64.Type}, {"IsArrivalEligible", Int64.Type}, {"ArrivalDelayMin", type number}, {"IsDelayed", type number}, {"DepartureDelayMin", type number}, {"BlockMinutes", type number}, {"CancellationReason", type text}, {"Evidence", type text}}, "en-US")
in
    Typed
