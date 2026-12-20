// Create a blank query named ReadCsv; disable load.
(file as text, types as list) as table =>
let
    Ready = Text.Trim(Text.FromBinary(File.Contents(pExportFolder & "/READY"), TextEncoding.Utf8)),
    Source = if List.Contains({"synthetic","uci"},Ready)
        then Csv.Document(File.Contents(pExportFolder & "/" & file & ".csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv])
        else error "Export has not passed validation",
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, types, "en-US")
in
    Typed
