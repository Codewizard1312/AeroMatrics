let
    Source = Csv.Document(File.Contents(RootFolder & "\DimDestinationAirport.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Destination", type text}}, "en-US")
in
    Typed
