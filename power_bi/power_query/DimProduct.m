let
    Source = ReadCsv("DimProduct", {{"product_key", type text}, {"stock_code", type text}, {"description", type text}})
in
    Source
