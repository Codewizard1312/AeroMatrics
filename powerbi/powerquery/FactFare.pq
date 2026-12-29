let
    Source = Csv.Document(File.Contents(RootFolder & "\FactFare.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"FareKey", type text}, {"Month", type date}, {"Airline", type text}, {"Route", type text}, {"Origin", type text}, {"Destination", type text}, {"AircraftType", type text}, {"FareUSD", type number}, {"ScenarioPassengers", Int64.Type}, {"Evidence", type text}}, "en-US")
in
    Typed
