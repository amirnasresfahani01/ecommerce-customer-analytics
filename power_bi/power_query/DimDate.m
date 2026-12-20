let
    First = Date.StartOfYear(List.Min(FactSales[sale_date])),
    Last = Date.EndOfYear(List.Max(FactSales[sale_date])),
    Dates = Table.FromList(List.Dates(First, Duration.Days(Last-First)+1, #duration(1,0,0,0)), Splitter.SplitByNothing(), {"Date"}),
    Typed = Table.TransformColumnTypes(Dates, {{"Date", type date}}),
    Year = Table.AddColumn(Typed,"Year", each Date.Year([Date]), Int64.Type),
    Month = Table.AddColumn(Year,"MonthStart", each Date.StartOfMonth([Date]), type date),
    Label = Table.AddColumn(Month,"YearMonth", each Date.ToText([Date],"yyyy-MM","en-US"),type text)
in
    Label
