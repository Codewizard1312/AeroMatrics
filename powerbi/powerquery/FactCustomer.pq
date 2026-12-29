let
    Source = Csv.Document(File.Contents(RootFolder & "\FactCustomer.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Date", type date}, {"Month", type date}, {"Airline", type text}, {"Route", type text}, {"Origin", type text}, {"Destination", type text}, {"ArrivalDelayMin", type number}, {"ResponseKey", type text}, {"Class", type text}, {"Comfort", Int64.Type}, {"Cleanliness", Int64.Type}, {"Service", Int64.Type}, {"Boarding", Int64.Type}, {"Rating", Int64.Type}, {"Satisfied", Int64.Type}, {"Recommendation", Int64.Type}, {"Complaint", Int64.Type}, {"Evidence", type text}}, "en-US")
in
    Typed
