\set ON_ERROR_STOP on
BEGIN;
CREATE SCHEMA bench;
-- Isolated benchmark projection matching fact access types; no raw staging,
-- dimension FKs or existing production tables are modified.
CREATE TABLE bench.sale_line (
    source_row bigint PRIMARY KEY,
    customer_id bigint NOT NULL,
    invoice_ts timestamp NOT NULL,
    country_name text NOT NULL,
    revenue_mills bigint NOT NULL CHECK (revenue_mills > 0)
);
INSERT INTO bench.sale_line
SELECT i, 1 + (i % 4000),
       timestamp '2023-01-01' + ((i*37 + i/4000) % 730) * interval '1 day'
         + (i % 86400) * interval '1 second',
       (ARRAY['DE','FR','GB','ES','NL','IT','BE','SE'])[1+(i%8)::integer],
       100 + (i*7919 % 100000)
FROM generate_series(1::bigint,240000::bigint) AS g(i);
COMMIT;
VACUUM (ANALYZE) bench.sale_line;
