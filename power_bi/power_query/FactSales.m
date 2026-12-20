let
    Source = ReadCsv("FactSales", {{"source_row", Int64.Type}, {"customer_key", type text}, {"product_key", type text}, {"country_key", type text}, {"purchase_key", type text}, {"sale_date", type date}, {"quantity_units", Int64.Type}, {"revenue_mills", Int64.Type}})
in
    Source
