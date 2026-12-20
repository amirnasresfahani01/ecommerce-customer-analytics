# Publication and privacy review

**Scope:** existing public repository and proposed SQL extension, not a formal privacy or legal audit. The original source, processed files, screenshots, notebooks and PDFs predate this extension and remain unchanged. The new SQL evidence is aggregate-only.

| Material | Status | Recommended handling |
| --- | --- | --- |
| New SQL aggregate reports and graphics | Verified figures; no customer IDs in the committed aggregate schemas | Preferred employer-facing material |
| Official source / derived CSVs in legacy project | Source-content equivalence and licence attribution documented; contains pseudonymous customer IDs | No new copies or direct inclusion in applications; review retention and data rights separately |
| Legacy terminal screenshots | Earlier visual review found local paths, network details, source identifiers and a historical MongoDB example without authentication | Do not embed on employer-facing landing page; review or redact before reuse |
| Legacy notebook outputs | Code and saved outputs inventoried, not a comprehensive identifier or secret scan | Treat as historical; review output cells before new distribution |
| Historical PDF reports | File inventory only; not page-by-page privacy review | Review before forwarding externally |
| Local generated exports | Customer- and line-grain records | Keep in private temporary directories; never commit |

CC BY 4.0 permits use under its conditions but is not a blanket privacy clearance. The top-stock-code report uses a minimum ten-buyer threshold; this is not formal anonymization. No historical content was deleted, rewritten or made private in this review. A full history/secret scan, PDF page review and privacy/legal clearance remain outside the verified scope. If removal of existing material is desired, decide separately with the owner; a normal commit does not erase Git history.

[Data attribution](data-provenance.md) · [Aggregate SQL evidence](../advanced_sql/reports/README.md) · [RC review](../advanced_sql/phase8/RELEASE_REVIEW.md)
