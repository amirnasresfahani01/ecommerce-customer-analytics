let
    Source = ReadCsv("DimCountry", {{"country_key", type text}, {"country_name", type text}})
in
    Source
