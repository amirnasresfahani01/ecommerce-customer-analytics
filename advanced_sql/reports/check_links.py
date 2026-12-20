"""Check relative file links in the curated portfolio documents (not remote URLs)."""
import re
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
DOCS = ["README.md", "docs/portfolio-evidence.md", "advanced_sql/reports/README.md", "advanced_sql/phase8/RELEASE_REVIEW.md", "advanced_sql/phase8/FINAL_REPORT.md", "advanced_sql/phase8/README.md", "docs/employer-review.md", "docs/publication-review.md", "CHANGELOG.md"]
checked=0
for name in DOCS:
    p=ROOT/name
    for target in re.findall(r"\]\(([^)\s]+)\)",p.read_text(encoding="utf-8")):
        if target.startswith(("#","https://","http://","mailto:")):
            continue
        rel=unquote(target.split("#",1)[0])
        dest=(p.parent/rel).resolve()
        if not dest.is_relative_to(ROOT) or not dest.exists():
            raise SystemExit(f"Broken local link: {name} -> {target}")
        checked+=1
print(f"Verified {checked} local portfolio link targets in {len(DOCS)} documents")
