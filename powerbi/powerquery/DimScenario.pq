let
    Source = Csv.Document(File.Contents(RootFolder & "\DimScenario.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Scenario", type text}}, "en-US")
in
    Typed
