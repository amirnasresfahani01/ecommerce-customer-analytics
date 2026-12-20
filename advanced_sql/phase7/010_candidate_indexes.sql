\set ON_ERROR_STOP on
BEGIN;
CREATE INDEX sale_customer_ts_inc ON bench.sale_line (customer_id, invoice_ts) INCLUDE (revenue_mills);
CREATE INDEX sale_ts_inc ON bench.sale_line (invoice_ts) INCLUDE (revenue_mills);
COMMIT;
ANALYZE bench.sale_line;
