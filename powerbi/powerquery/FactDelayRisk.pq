let
    Source = Csv.Document(File.Contents(RootFolder & "\FactDelayRisk.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"FlightKey", type text}, {"Date", type date}, {"Month", type date}, {"Airline", type text}, {"Route", type text}, {"Origin", type text}, {"Destination", type text}, {"IsDelayed", Int64.Type}, {"Evidence", type text}, {"Probability", type number}, {"HighRisk", Int64.Type}, {"Threshold", type number}, {"ModelVersion", type text}, {"Cohort", type text}}, "en-US")
in
    Typed
