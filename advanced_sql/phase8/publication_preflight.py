"""Read-only publication preflight. Reports counts, never matching values.
This is a bounded heuristic, not a secret scanner or visual PDF review.
"""
import json
import re
import subprocess
from collections import Counter
from pathlib import Path
import tempfile

LIMIT = 2_000_000
TEXT = {".md", ".py", ".sql", ".sh", ".mjs", ".json", ".ipynb", ".yaml", ".yml", ".txt", ".csv", ".cff", ".svg"}
PATTERNS = {
    "credential_shape": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{45,}|AKIA[A-Z0-9]{16}|sk-(?:proj-|live-)?[A-Za-z0-9_-]{32,}"),
    "email_shape": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I),
    "local_path_shape": re.compile(r"(?:[A-Za-z]:[\\/]+(?:Users|Documents|Research)[\\/]+|/(?:home|Users)/[A-Za-z0-9._-]+/)", re.I),
    "private_ip_shape": re.compile(r"\b(?:10\.(?:\d{1,3}\.){2}\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b"),
    "customer_field_label": re.compile(r"\b(?:CustomerID|customer_id|customerid)\b", re.I),
}

def command(*args):
    return subprocess.check_output(args, stderr=subprocess.PIPE)

def counts(text):
    return {k: len(v.findall(text)) for k, v in PATTERNS.items()}

def join(v):
    return "".join(v) if isinstance(v, list) else str(v or "")

def notebook_text(data):
    nb = json.loads(data)
    chunks = []
    cells = images = 0
    for c in nb["cells"]:
        chunks.append(join(c.get("source")))
        output = []
        for o in c.get("outputs", []):
            output.append(join(o.get("text")))
            for k, v in o.get("data", {}).items():
                if k.startswith("image/"):
                    images += 1
                elif k in {"text/plain", "text/html"}:
                    output.append(join(v))
        cells += bool(PATTERNS["customer_field_label"].search("\n".join(output)))
        chunks.extend(output)
    return "\n".join(chunks), cells, images

def tree(rev):
    for line in command("git", "ls-tree", "-r", "-z", rev).split(b"\0"):
        if not line:
            continue
        meta, name = line.split(b"\t", 1)
        _, typ, sha = meta.decode().split()
        if typ == "blob":
            yield sha, name.decode("utf-8", errors="replace")

def run():
    # Fixed audited revision, not the audit code itself. No ref mutations.
    rev = "a6873fb9158dcd63138dcb519d0a81dc8353f243"
    commits = command("git", "rev-list", rev).decode().splitlines()
    objects = {}
    for commit in commits:
        for sha, path in tree(commit):
            objects.setdefault((sha, Path(path).suffix.lower()), path)
    totals = Counter()
    scanned = skipped_large = excluded = notebooks = 0
    historical_shapes = Counter()
    for (sha, suffix), path in objects.items():
        if suffix not in TEXT:
            excluded += 1
            continue
        size = int(command("git", "cat-file", "-s", sha))
        if size > LIMIT:
            skipped_large += 1
            continue
        content = command("git", "cat-file", "blob", sha).decode("utf-8", errors="replace")
        if suffix == ".ipynb":
            content, _, _ = notebook_text(content)
            notebooks += 1
        found = counts(content)
        totals.update(found)
        historical_shapes.update({k: int(v > 0) for k, v in found.items()})
        scanned += 1
    current_notebooks = {}
    pdfs = {}
    by_sha = {}
    for sha, path in tree(rev):
        if path.endswith(".ipynb"):
            body, cells, images = notebook_text(command("git", "cat-file", "blob", sha))
            current_notebooks[path] = {"customer_label_output_cells": cells,
                "embedded_image_outputs_not_scanned": images, "pattern_counts": counts(body)}
        if not path.endswith(".pdf"):
            continue
        if sha not in by_sha:
            with tempfile.TemporaryDirectory() as d:
                p = Path(d) / "document.pdf"
                p.write_bytes(command("git", "cat-file", "blob", sha))
                info = command("pdfinfo", str(p)).decode(errors="replace")
                pages = int(re.search(r"^Pages:\s*(\d+)", info, re.M).group(1))
                extracted = command("pdftotext", "-layout", str(p), "-").decode(errors="replace")
                by_sha[sha] = {"pages": pages, "text_characters": len(extracted),
                    "pattern_counts": counts(extracted)}
        pdfs[path] = by_sha[sha]
    result = {"reviewed_revision": rev, "reachable_commits": len(commits),
        "distinct_blob_suffix_pairs": len(objects), "text_pairs_scanned": scanned,
        "text_pairs_over_size_limit": skipped_large, "other_pairs_excluded": excluded,
        "notebook_pairs_scanned": notebooks, "history_pattern_occurrences": dict(totals),
        "history_pairs_with_pattern": dict(historical_shapes),
        "current_notebooks": current_notebooks, "current_pdf_paths": pdfs,
        "current_unique_pdfs": len(by_sha),
        "limits": "Text patterns only; no OCR or embedded image review; excludes large text, other binary objects, unreachable history and author metadata. Matches are not proof of actual secrets or personal data."}
    print("PUBLICATION_PREFLIGHT " + json.dumps(result, sort_keys=True))
    if totals["credential_shape"] or any(v["pattern_counts"]["credential_shape"] for v in pdfs.values()):
        raise SystemExit("Credential-shaped text requires private review; no matching values logged.")

if __name__ == "__main__":
    try:
        run()
    except Exception as e:
        raise SystemExit("Preflight failed: " + type(e).__name__)
