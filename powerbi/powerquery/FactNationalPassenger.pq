let
    Source = Csv.Document(File.Contents(RootFolder & "\FactNationalPassenger.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Month", type date}, {"PassengersMillions", type number}, {"Evidence", type text}}, "en-US")
in
    Typed
