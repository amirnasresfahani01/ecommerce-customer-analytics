-- Country totals and distinct customers. A JOIN is one-to-many from country.
SELECT c.country_name, count(s.line_id) AS sale_lines,
       count(DISTINCT s.customer_id) AS customers,
       sum(s.revenue_mills) / 1000.000 AS accepted_sales
FROM retail.country AS c
JOIN retail.sale_line AS s USING (country_name)
GROUP BY c.country_name
ORDER BY accepted_sales DESC, c.country_name;

-- Customer purchase frequency: count distinct invoice IDs, not lines.
SELECT customer_id, count(DISTINCT invoice_no) AS frequency,
       sum(revenue_mills) AS monetary_mills
FROM retail.sale_line
GROUP BY customer_id ORDER BY customer_id;
