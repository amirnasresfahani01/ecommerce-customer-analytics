# Release candidate review — RC1

**State: draft for owner review; not merged.**

## Review record
- Eight original technical gates passed, including independent full-source integration.
- All nine workflows on phase-8 documentation revision 248ad8b3dbfd0a9216a74671e490ebf259be6770 passed.
- Release hardening on c94ae9337332caeca77e56daac6dca2edc17a8d3: UUID-isolated Compose, private output permissions, validation of scope and input, independent full-source dimension verification. Synthetic and UCI jobs passed; all seven other workflow regressions passed on that implementation revision.
- Full-source results unchanged: 541,909 source rows, 392,692 accepted lines, 4,338 customers, 37 countries, GBP 8,887,208.894 accepted sales.
- 45,104 additional full-source view rows matched Python, including product, invoice and customer summary outputs.
- No new source or customer-level records published.
- The previous main branch remains untouched; [draft PR #12](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/pull/12) is the owner review surface.

## Owner review checklist
- [ ] Inspect the landing page and evidence gallery.
- [ ] Review historic screenshots and customer-level files before wider redistribution; existing content is not newly published by this extension.
- [ ] Review CI on the final branch and any required branch-protection checks.
- [ ] Explicitly approve merge of the reviewed head; do not merge unrelated Dependabot PRs.
- [ ] Independently demonstrate skills before claiming them on the CV.

## Reproduction and limits
[Full-source integration](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50562206854) · [Final report](FINAL_REPORT.md) · [Data provenance](../../docs/data-provenance.md) · [Visual report](../reports/README.md). No deployed Power BI, validated predictive CLV, production load benchmark, formal privacy certification or individual skill assessment. Dataset coverage and order semantics remain observational. Docker image tag is not immutable; current CI uses an isolated disposable database. Dependency-upgrade PRs are outside the SQL release scope.

## RC2 — release-readiness changes
RC1 passed all 19 observed push/PR workflow runs on head 512814be72157ad23d00092d2b7d14e507c9d01a. Main subsequently advanced independently to e84abb83e9a4f6f89fde582d9dc5d690ca6f0173 (documentation only); the development branch incorporates that commit without altering main. RC2 adds pinned evidence comparison, negative tests, main-branch CI triggers, concise employer guide and documented publication-risk review. See [changelog](../../CHANGELOG.md), [employer guide](../../docs/employer-review.md), [publication review](../../docs/publication-review.md). RC2 runtime evidence is tracked in PR #12; owner approval and legacy privacy review remain outstanding.
