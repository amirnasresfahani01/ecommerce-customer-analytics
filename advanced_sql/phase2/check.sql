\set ON_ERROR_STOP on
DO $$
DECLARE q retail_v2.quality_report%ROWTYPE;
BEGIN
    SELECT * INTO q FROM retail_v2.quality_report;
    IF q.input_rows <> (SELECT count(*) FROM retail_v2.raw_line)
       OR q.input_rows <> q.accepted + q.duplicate + q.missing_customer + q.non_sale + q.invalid
       OR q.accepted <> (SELECT count(*) FROM retail_v2.sale_line)
       OR q.input_rows - q.accepted <> (SELECT count(*) FROM retail_v2.rejected)
       OR EXISTS (SELECT 1 FROM retail_v2.sale_line s JOIN retail_v2.decision d USING(source_row) WHERE d.reason <> 'accepted')
       THEN RAISE EXCEPTION 'Lineage reconciliation failed';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM retail_v2.sale_line WHERE product_description LIKE '%newline%' AND stock_code = 'Y')
       OR (SELECT count(*) FROM retail_v2.sale_line WHERE invoice_no = 'A2') <> 2
       THEN RAISE EXCEPTION 'Product detail or distinct raw records lost';
    END IF;
END $$;
SELECT * FROM retail_v2.quality_report;
