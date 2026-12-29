let
    Source = Csv.Document(File.Contents(RootFolder & "\DelayCalibration.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Count", Int64.Type}, {"MeanPrediction", type number}, {"ObservedRate", type number}, {"Band", type text}}, "en-US")
in
    Typed
