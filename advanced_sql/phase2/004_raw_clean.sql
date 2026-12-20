\set ON_ERROR_STOP on
BEGIN;
CREATE SCHEMA retail_v2;
CREATE TABLE retail_v2.raw_line (
    source_row bigint PRIMARY KEY CHECK (source_row > 0),
    source_sha256 text NOT NULL CHECK (source_sha256 ~ '^[0-9a-f]{64}$'),
    shape_valid boolean NOT NULL,
    raw_record jsonb NOT NULL CHECK (jsonb_typeof(raw_record) = 'array'),
    invoice text NOT NULL, stock text NOT NULL, description text NOT NULL,
    quantity text NOT NULL, stamp text NOT NULL, price text NOT NULL,
    customer text NOT NULL, country text NOT NULL
);
\copy retail_v2.raw_line FROM '/input/staged.csv' WITH (FORMAT csv, HEADER MATCH)
DO $$
BEGIN
    IF (SELECT count(DISTINCT source_sha256) FROM retail_v2.raw_line) <> 1
       OR (SELECT max(source_row) FROM retail_v2.raw_line) <> (SELECT count(*) FROM retail_v2.raw_line)
       THEN RAISE EXCEPTION 'Missing or inconsistent source lineage';
    END IF;
END $$;

-- Bounded canonical lexical contract; no implicit lossy casts.
CREATE FUNCTION retail_v2.classify(r retail_v2.raw_line)
RETURNS TABLE(reason text, invoice_no text, stock_code text, product_description text,
              quantity_units numeric, invoice_ts timestamp, unit_price numeric,
              customer_id bigint, country_name text, revenue_mills bigint)
LANGUAGE plpgsql IMMUTABLE AS $$
DECLARE
    ws constant text := ' ' || chr(9) || chr(10) || chr(11) || chr(12) || chr(13);
    q text := btrim(r.quantity, ws);
    p text := btrim(r.price, ws);
    c text := btrim(r.customer, ws);
    t text := btrim(r.stamp, ws);
    cn numeric;
    amount numeric;
    decimal_pattern constant text := '^[+-]?([0-9]+(\.[0-9]*)?|\.[0-9]+)([eE][+-]?[0-9]+)?$';
BEGIN
    reason := 'invalid';
    IF NOT r.shape_valid THEN RETURN NEXT; RETURN; END IF;
    IF c = '' THEN reason := 'missing_customer'; RETURN NEXT; RETURN; END IF;
    invoice_no := btrim(r.invoice, ws);
    stock_code := btrim(r.stock, ws);
    country_name := btrim(r.country, ws);
    product_description := r.description;
    IF invoice_no = '' OR stock_code = '' OR country_name = '' THEN RETURN NEXT; RETURN; END IF;
    IF length(q) > 100 OR length(p) > 100 OR length(c) > 100
       OR q !~ '^[+-]?[0-9]+$' OR p !~ decimal_pattern OR c !~ decimal_pattern
       OR NOT pg_input_is_valid(q, 'numeric') OR NOT pg_input_is_valid(p, 'numeric')
       OR NOT pg_input_is_valid(c, 'numeric')
       OR t !~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}([T ]([01][0-9]|2[0-3]):[0-5][0-9](:[0-5][0-9](\.[0-9]{1,6})?)?)?$'
       OR NOT pg_input_is_valid(t, 'timestamp without time zone')
       THEN RETURN NEXT; RETURN; END IF;
    quantity_units := q::numeric;
    unit_price := p::numeric;
    cn := c::numeric;
    invoice_ts := t::timestamp;
    IF cn <= 0 OR cn > 9999999999999999 OR cn <> trunc(cn) THEN RETURN NEXT; RETURN; END IF;
    customer_id := cn::bigint;
    IF upper(invoice_no) LIKE 'C%' OR quantity_units <= 0 OR unit_price <= 0
       THEN reason := 'non_sale'; RETURN NEXT; RETURN; END IF;
    IF scale(unit_price) > 3 OR unit_price > 9223372036854775807 THEN RETURN NEXT; RETURN; END IF;
    amount := quantity_units * unit_price * 1000;
    IF amount > 9223372036854775807 THEN RETURN NEXT; RETURN; END IF;
    revenue_mills := amount::bigint;
    reason := 'accepted';
    RETURN NEXT;
END $$;

CREATE TABLE retail_v2.decision AS
WITH validated AS MATERIALIZED (
    SELECT r.source_row, r.invoice, r.stock, r.description, r.quantity, r.stamp,
           r.price, r.customer, r.country, v.*
    FROM retail_v2.raw_line r CROSS JOIN LATERAL retail_v2.classify(r) v
), ranked AS (
    SELECT *, row_number() OVER (
      PARTITION BY reason, invoice, stock, description, quantity, stamp, price, customer, country
      ORDER BY source_row
    ) AS occurrence
    FROM validated
)
SELECT source_row, CASE WHEN reason = 'accepted' AND occurrence > 1 THEN 'duplicate' ELSE reason END AS reason,
       invoice_no, stock_code, product_description, quantity_units, invoice_ts, unit_price,
       customer_id, country_name, revenue_mills
FROM ranked;
ALTER TABLE retail_v2.decision ADD PRIMARY KEY(source_row),
    ADD FOREIGN KEY(source_row) REFERENCES retail_v2.raw_line(source_row),
    ALTER COLUMN reason SET NOT NULL,
    ADD CHECK (reason IN ('accepted','duplicate','missing_customer','non_sale','invalid'));

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM retail_v2.decision WHERE reason = 'accepted') THEN
        RAISE EXCEPTION 'No valid sales were accepted';
    END IF;
    IF (SELECT sum(revenue_mills) FROM retail_v2.decision WHERE reason = 'accepted') > 9223372036854775807 THEN
        RAISE EXCEPTION 'Aggregate revenue exceeds signed 64-bit limit';
    END IF;
END $$;
CREATE TABLE retail_v2.product (stock_code text PRIMARY KEY);
INSERT INTO retail_v2.product SELECT DISTINCT stock_code FROM retail_v2.decision WHERE reason = 'accepted';
CREATE TABLE retail_v2.customer (customer_id bigint PRIMARY KEY CHECK (customer_id > 0));
INSERT INTO retail_v2.customer SELECT DISTINCT customer_id FROM retail_v2.decision WHERE reason = 'accepted';
CREATE TABLE retail_v2.country (country_name text PRIMARY KEY);
INSERT INTO retail_v2.country SELECT DISTINCT country_name FROM retail_v2.decision WHERE reason = 'accepted';
CREATE TABLE retail_v2.invoice (invoice_no text PRIMARY KEY CHECK (upper(invoice_no) NOT LIKE 'C%'));
INSERT INTO retail_v2.invoice SELECT DISTINCT invoice_no FROM retail_v2.decision WHERE reason = 'accepted';
CREATE TABLE retail_v2.sale_line (
    source_row bigint PRIMARY KEY REFERENCES retail_v2.decision(source_row),
    invoice_no text NOT NULL REFERENCES retail_v2.invoice(invoice_no),
    stock_code text NOT NULL REFERENCES retail_v2.product(stock_code),
    product_description text NOT NULL,
    quantity_units numeric NOT NULL CHECK (quantity_units > 0 AND quantity_units = trunc(quantity_units)),
    invoice_ts timestamp NOT NULL CHECK (isfinite(invoice_ts)),
    unit_price numeric NOT NULL CHECK (unit_price > 0 AND scale(unit_price) <= 3),
    customer_id bigint NOT NULL REFERENCES retail_v2.customer(customer_id),
    country_name text NOT NULL REFERENCES retail_v2.country(country_name),
    revenue_mills bigint NOT NULL CHECK (revenue_mills > 0),
    CHECK (revenue_mills = quantity_units * unit_price * 1000)
);
INSERT INTO retail_v2.sale_line
SELECT source_row, invoice_no, stock_code, product_description, quantity_units,
       invoice_ts, unit_price, customer_id, country_name, revenue_mills
FROM retail_v2.decision WHERE reason = 'accepted';

CREATE VIEW retail_v2.rejected AS
SELECT r.source_row, r.source_sha256, r.raw_record, d.reason
FROM retail_v2.raw_line r JOIN retail_v2.decision d USING (source_row)
WHERE d.reason <> 'accepted';
CREATE VIEW retail_v2.quality_report AS
SELECT count(*) AS input_rows,
       count(*) FILTER (WHERE reason = 'accepted') AS accepted,
       count(*) FILTER (WHERE reason = 'duplicate') AS duplicate,
       count(*) FILTER (WHERE reason = 'missing_customer') AS missing_customer,
       count(*) FILTER (WHERE reason = 'non_sale') AS non_sale,
       count(*) FILTER (WHERE reason = 'invalid') AS invalid
FROM retail_v2.decision;
COMMIT;
