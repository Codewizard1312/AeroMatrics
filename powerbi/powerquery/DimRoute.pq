let
    Source = Csv.Document(File.Contents(RootFolder & "\DimRoute.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Route", type text}, {"Origin", type text}, {"Destination", type text}, {"DistanceMiles", type number}}, "en-US")
in
    Typed
