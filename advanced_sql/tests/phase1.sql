\set ON_ERROR_STOP on
BEGIN;
DO $$
BEGIN
    IF (SELECT count(*) FROM retail.sale_line) <> 5
       OR (SELECT count(*) FROM retail.customer) <> 2
       OR (SELECT count(*) FROM retail.invoice) <> 3
       OR (SELECT count(*) FROM retail.country) <> 2
       OR (SELECT sum(revenue_mills) FROM retail.sale_line) IS DISTINCT FROM 1602::numeric
       OR (SELECT sum(revenue_mills) FROM retail.sale_line WHERE customer_id = 10) IS DISTINCT FROM 602::numeric
       OR (SELECT count(DISTINCT invoice_no) FROM retail.sale_line WHERE customer_id = 10) <> 2
       OR (SELECT count(*) FROM retail.sale_line WHERE invoice_no = 'A2' AND revenue_mills = 100) <> 2 THEN
        RAISE EXCEPTION 'Fixture reconciliation failed';
    END IF;
    BEGIN
        INSERT INTO retail.sale_line VALUES (99,'A1','2024-01-01',999,'France',10);
        RAISE EXCEPTION 'Expected foreign-key violation';
    EXCEPTION WHEN foreign_key_violation THEN NULL;
    END;
    BEGIN
        INSERT INTO retail.sale_line VALUES (99,'A1','2024-01-01',10,'France',0);
        RAISE EXCEPTION 'Expected positive-revenue check violation';
    EXCEPTION WHEN check_violation THEN NULL;
    END;
    BEGIN
        INSERT INTO retail.sale_line VALUES (1,'A1','2024-01-01',10,'France',10);
        RAISE EXCEPTION 'Expected primary-key violation';
    EXCEPTION WHEN unique_violation THEN NULL;
    END;
END $$;
ROLLBACK;
SELECT 'Phase 1 synthetic fixture assertions passed' AS result;
