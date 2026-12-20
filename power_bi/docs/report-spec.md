# Report specification (wireframe, not an executed report)
Use 16:9 canvas, navy headings, teal accents, whitespace and consistent number formats. Display dataset scope and accepted-sales definition on every page.

| Page | Visuals | Interaction |
|---|---|---|
| Executive | cards: Accepted Sales, Purchase Keys, AOV Proxy, Active Customers; monthly line; country bar | date/country/segment slicers |
| Sales | monthly trend, MoM, product ranking, units | date, country and product slicers; stock code tooltip |
| Geography | sorted country bar and table | country drill-through to aggregate sales details; no map required |
| Customers | segment bar by active customers and sales; repeat rate | fixed snapshot label; filters act on sales, not scores |
| Retention | matrix rows cohort_month, columns month_age, value Cohort Retention | standalone; no global slicers; disable totals; show coverage status in tooltip and distinguish boundary months |
| Quality | input/accepted/exclusion cards and bar | standalone, label full export scope |

Drill-through page: country or product key only, with aggregate cards and trend. Do not expose customer identifiers publicly. Tooltips show metric definition and scope. On product/country slices AOV Proxy refers to selected-line sales per active purchase key, not entire basket value. Month boundary comparisons are incomplete. Capture actual Desktop screenshots only after verifying visuals, relationships, and filters. No synthetic fixtures in real-data report screenshots.
