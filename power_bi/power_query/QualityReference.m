let
    Source = ReadCsv("QualityReference", {{"input_rows", Int64.Type}, {"accepted", Int64.Type}, {"duplicate", Int64.Type}, {"missing_customer", Int64.Type}, {"non_sale", Int64.Type}, {"invalid", Int64.Type}})
in
    Source
