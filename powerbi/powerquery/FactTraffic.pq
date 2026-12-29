let
    Source = Csv.Document(File.Contents(RootFolder & "\FactTraffic.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Month", type date}, {"Airline", type text}, {"Route", type text}, {"Origin", type text}, {"Destination", type text}, {"AircraftType", type text}, {"DistanceMiles", Int64.Type}, {"Departures", Int64.Type}, {"BlockMinutes", type number}, {"ServiceClass", type text}, {"SeatsPerDeparture", Int64.Type}, {"Seats", Int64.Type}, {"Passengers", Int64.Type}, {"RPM", Int64.Type}, {"ASM", Int64.Type}, {"TrafficKey", type text}, {"Evidence", type text}}, "en-US")
in
    Typed
