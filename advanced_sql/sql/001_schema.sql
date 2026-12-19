\set ON_ERROR_STOP on
BEGIN;
CREATE SCHEMA retail;
CREATE TABLE retail.customer (
    customer_id bigint PRIMARY KEY CHECK (customer_id BETWEEN 1 AND 9999999999999999)
);
CREATE TABLE retail.country (
    country_name text PRIMARY KEY CHECK (btrim(country_name) <> '')
);
CREATE TABLE retail.invoice (
    invoice_no text PRIMARY KEY CHECK (btrim(invoice_no) <> '' AND upper(invoice_no) NOT LIKE 'C%')
);
CREATE TABLE retail.sale_line (
    line_id bigint PRIMARY KEY CHECK (line_id > 0),
    invoice_no text NOT NULL REFERENCES retail.invoice(invoice_no),
    invoice_date date NOT NULL CHECK (isfinite(invoice_date)),
    customer_id bigint NOT NULL REFERENCES retail.customer(customer_id),
    country_name text NOT NULL REFERENCES retail.country(country_name),
    revenue_mills bigint NOT NULL CHECK (revenue_mills > 0)
);
COMMENT ON TABLE retail.sale_line IS 'One accepted projected source record. No deduplication at this reduced grain.';
COMMENT ON COLUMN retail.sale_line.revenue_mills IS 'Positive accepted sales value in integer thousandths of source currency, not net revenue.';
COMMIT;
