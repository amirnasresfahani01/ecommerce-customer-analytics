# Learning and assessment: phase 1
Estimated independent practice: 35–45 minutes. Code: sql/001_schema.sql, 002_load.sql and 003_examples.sql.
Why relational: primary keys enforce entity identity; foreign keys prevent orphans. Grain is an accepted line; one invoice can have multiple lines. A reduced projection may contain identical legitimate records. Exact mills avoid float rounding; aggregate conversion occurs after summing. The loader uses one transaction with an exclusive lock and a fresh-schema requirement to prevent partial/repeated imports.

## Independent exercise (do not copy the example)
1. Explain why invoice_no alone cannot be a primary key of sale_line.
2. Write a query per invoice_no that returns line_count and total revenue in currency units, ordered by total descending. Expected fixture: B1 1 / 1.000, A1 2 / 0.402, A2 2 / 0.200.
3. Write a query per country with sales and distinct invoices. Explain why COUNT(*) cannot replace COUNT(DISTINCT invoice_no). Run on fixture and submit SQL and actual output.
4. Predict what happens if a sale references an unknown customer. Verify in a transaction and roll back.

## Interview (English)
Q: How do you prevent inflated revenue when joining tables?
A: Define the fact grain, validate join-key cardinality, join many-to-one dimensions using unique keys, and reconcile row counts and sums before and after the join. Aggregate one-to-many tables before joining when necessary.
Q: Why use integer mills instead of FLOAT?
A: Integer mills preserve exact values at the agreed precision. PostgreSQL SUM(bigint) yields numeric, so conversion to currency can occur after aggregation without floating-point drift.
Q: Why not deduplicate the accepted fact projection?
A: The raw pipeline deduplicates all original columns. Distinct original records can project to identical reduced values, so another DISTINCT would incorrectly remove legitimate sales.
Q: What does a foreign key guarantee?
A: A non-null referenced value exists in the referenced unique key; it does not guarantee that all business relationships are correct.
Assessment status: not yet attempted by learner; no verified skill claim.
