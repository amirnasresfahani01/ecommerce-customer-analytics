\set ON_ERROR_STOP on
BEGIN;
LOCK TABLE retail.sale_line, retail.customer, retail.country, retail.invoice IN ACCESS EXCLUSIVE MODE;
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM retail.sale_line)
       OR EXISTS (SELECT 1 FROM retail.customer)
       OR EXISTS (SELECT 1 FROM retail.country)
       OR EXISTS (SELECT 1 FROM retail.invoice) THEN
        RAISE EXCEPTION 'Phase 1 requires an empty retail schema; no overwrite';
    END IF;
END $$;
CREATE TEMP TABLE incoming (
    line_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    invoice text NOT NULL,
    invoice_date date NOT NULL,
    customer_id bigint NOT NULL,
    country text NOT NULL,
    revenue_mills bigint NOT NULL
) ON COMMIT DROP;
\copy incoming(invoice, invoice_date, customer_id, country, revenue_mills) FROM '/input/accepted_facts.csv' WITH (FORMAT csv, HEADER MATCH)
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM incoming) THEN
        RAISE EXCEPTION 'Empty input';
    END IF;
    IF (SELECT sum(revenue_mills) FROM incoming) > 9223372036854775807 THEN
        RAISE EXCEPTION 'Aggregate exceeds Python pipeline signed 64-bit limit';
    END IF;
END $$;
INSERT INTO retail.customer SELECT DISTINCT customer_id FROM incoming;
INSERT INTO retail.country SELECT DISTINCT country FROM incoming;
INSERT INTO retail.invoice SELECT DISTINCT invoice FROM incoming;
INSERT INTO retail.sale_line(line_id, invoice_no, invoice_date, customer_id, country_name, revenue_mills)
SELECT line_id, invoice, invoice_date, customer_id, country, revenue_mills FROM incoming;
COMMIT;
