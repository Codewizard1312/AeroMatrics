let
    Source = Csv.Document(File.Contents(RootFolder & "\DimAircraft.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Aircraft", type text}}, "en-US")
in
    Typed
