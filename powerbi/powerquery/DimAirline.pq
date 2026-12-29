let
    Source = Csv.Document(File.Contents(RootFolder & "\DimAirline.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Airline", type text}}, "en-US")
in
    Typed
