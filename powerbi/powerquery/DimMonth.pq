let
    Source = Csv.Document(File.Contents(RootFolder & "\DimMonth.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Month", type date}, {"Year", Int64.Type}, {"MonthNumber", Int64.Type}, {"MonthLabel", type text}, {"YearMonthSort", Int64.Type}}, "en-US")
in
    Typed
