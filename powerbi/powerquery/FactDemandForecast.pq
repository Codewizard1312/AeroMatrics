let
    Source = Csv.Document(File.Contents(RootFolder & "\FactDemandForecast.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Month", type date}, {"Series", type text}, {"ActualMillions", type number}, {"PredictedMillions", type number}, {"LowerMillions", type number}, {"UpperMillions", type number}, {"Evidence", type text}, {"Method", type text}, {"ForecastOrigin", type date}}, "en-US")
in
    Typed
