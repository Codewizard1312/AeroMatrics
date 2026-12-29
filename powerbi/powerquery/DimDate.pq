let
    Source = Csv.Document(File.Contents(RootFolder & "\DimDate.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Date", type date}, {"Month", type date}, {"Year", Int64.Type}, {"MonthNumber", Int64.Type}, {"MonthLabel", type text}, {"Quarter", Int64.Type}, {"Weekday", type text}, {"DayOfWeek", Int64.Type}, {"ISOWeek", Int64.Type}, {"DateKey", Int64.Type}}, "en-US")
in
    Typed
