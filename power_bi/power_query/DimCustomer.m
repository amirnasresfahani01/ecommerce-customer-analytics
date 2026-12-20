let
    Source = ReadCsv("DimCustomer", {{"customer_key", type text}, {"snapshot_date", type date}, {"recency_days", Int64.Type}, {"frequency", Int64.Type}, {"monetary_mills", Int64.Type}, {"r_score", Int64.Type}, {"f_score", Int64.Type}, {"m_score", Int64.Type}, {"segment", type text}})
in
    Source
