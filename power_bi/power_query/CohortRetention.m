let
    Source = ReadCsv("CohortRetention", {{"cohort_month", type date}, {"month_age", Int64.Type}, {"activity_month", type date}, {"cohort_customers", Int64.Type}, {"first_sale_date", type date}, {"last_sale_date", type date}, {"coverage_status", type text}, {"active_customers", Int64.Type}, {"revenue_mills", Int64.Type}, {"retention_pct", type number}})
in
    Source
