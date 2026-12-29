let
    Source = Csv.Document(File.Contents(RootFolder & "\FactDelayCause.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"FlightKey", type text}, {"Date", type date}, {"Month", type date}, {"Airline", type text}, {"Route", type text}, {"Origin", type text}, {"Destination", type text}, {"Evidence", type text}, {"Cause", type text}, {"DelayMinutes", type number}}, "en-US")
in
    Typed
