"""Repeatable warm-cache PostgreSQL query benchmark using disposable Compose."""
import csv
import hashlib
import io
import json
import os
import platform
import statistics
import subprocess
import sys
import time
from pathlib import Path

PROJECT = "retail-sql-p7"
COMPOSE = ["docker","compose","-p",PROJECT,"-f","advanced_sql/compose.yml"]
QUERIES = {
    "customer_lookup": """SELECT count(*) AS lines, sum(revenue_mills) AS mills
FROM bench.sale_line WHERE customer_id=1234
AND invoice_ts >= timestamp '2024-01-01' AND invoice_ts < timestamp '2025-01-01'""",
    "seven_day_range": """SELECT count(*) AS lines, sum(revenue_mills) AS mills
FROM bench.sale_line WHERE invoice_ts >= timestamp '2024-06-01'
AND invoice_ts < timestamp '2024-06-08'""",
    "country_aggregate": """SELECT country_name, count(*) AS lines, sum(revenue_mills) AS mills
FROM bench.sale_line GROUP BY country_name ORDER BY country_name""",
}

def command(args):
    return subprocess.check_output(args, text=True).strip()

def psql(*args):
    return command(COMPOSE+["exec","-T","db","psql","-X","-qAt","-v","ON_ERROR_STOP=1","-U","retail","-d","retail",*args])

def query(sql):
    return psql("-c",sql)

def explain(sql):
    return json.loads(query("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING OFF) "+sql))[0]

def nodes(plan):
    return [plan["Node Type"]]+[n for p in plan.get("Plans",[]) for n in nodes(p)]

def result(sql):
    return query("COPY ("+sql+") TO STDOUT WITH (FORMAT CSV, HEADER TRUE)")

def expected_results():
    # Independent reference, same deterministic input generator contract.
    from datetime import date, timedelta
    start=date(2023,1,1)
    first=date(2024,1,1); end=date(2025,1,1)
    range_first=date(2024,6,1); range_end=date(2024,6,8)
    countries=["DE","FR","GB","ES","NL","IT","BE","SE"]
    a=[0,0]; b=[0,0]; c={k:[0,0] for k in countries}
    for i in range(1,240001):
        day=start+timedelta(days=(i*37+i//4000)%730)
        mills=100+i*7919%100000
        for acc in ([a] if 1+i%4000==1234 and first<=day<end else [])+([b] if range_first<=day<range_end else [])+[c[countries[i%8]]]:
            acc[0]+=1;acc[1]+=mills
    return {"customer_lookup":[a],"seven_day_range":[b],
            "country_aggregate":[[k,*c[k]] for k in sorted(c)]}

def normalize_result(text):
    return [[int(v) if v.isdigit() else v for v in row] for row in list(csv.reader(io.StringIO(text)))[1:]]

def measure(out, phase, expected):
    results={}
    for name,sql in QUERIES.items():
        raw=result(sql)
        assert normalize_result(raw)==expected[name], f"Independent result mismatch: {phase}/{name}"
        for _ in range(2):
            explain(sql)
        plans=[explain(sql) for _ in range(7)]
        timings=[p["Execution Time"] for p in plans]
        planning=[p["Planning Time"] for p in plans]
        roots=[p["Plan"] for p in plans]
        sizes=[p.get("Shared Hit Blocks",0)+p.get("Shared Read Blocks",0) for p in roots]
        result_hash=hashlib.sha256(raw.encode()).hexdigest()
        results[name]={"execution_ms":timings,"median_ms":statistics.median(timings),
            "planning_ms":planning,"median_shared_accesses":statistics.median(sizes),
            "median_shared_reads":statistics.median(p.get("Shared Read Blocks",0) for p in roots),
            "median_shared_hits":statistics.median(p.get("Shared Hit Blocks",0) for p in roots),
            "node_types":sorted(set(n for p in roots for n in nodes(p))),
            "result_sha256":result_hash,"result_rows":len(expected[name])}
        (out/f"{phase}-{name}-plans.json").write_text(json.dumps(plans,indent=2)+"\n")
    return results

def main(out):
    out.mkdir(parents=True,exist_ok=False)
    expected=expected_results()
    cid=command(COMPOSE+["ps","-q","db"])
    image_id=command(["docker","inspect","--format","{{.Image}}",cid])
    cpu=next((l.split(":",1)[1].strip() for l in Path("/proc/cpuinfo").read_text().splitlines() if l.startswith("model name")),"unknown")
    settings=dict(line.split("|",1) for line in query("SELECT name,setting FROM pg_settings WHERE name IN ('shared_buffers','work_mem','effective_cache_size','random_page_cost','max_parallel_workers_per_gather','jit','block_size') ORDER BY name").splitlines())
    meta={"postgres":query("SELECT version()"),"image_id":image_id,
          "image_repo_digests":json.loads(command(["docker","image","inspect","--format","{{json .RepoDigests}}",image_id])),
          "cpu_model":cpu,"logical_cpus":os.cpu_count(),"memory_kib":int(Path("/proc/meminfo").read_text().splitlines()[0].split()[1]),
          "kernel":platform.release(),"settings":settings,"warmups":2,"repetitions":7,
          "runner_os":os.environ.get("RUNNER_OS","local"),"runner_arch":os.environ.get("RUNNER_ARCH","unknown")}
    assert query("SELECT count(*) FROM bench.sale_line")=="240000"
    before_size=int(query("SELECT pg_indexes_size('bench.sale_line')"))
    baseline=measure(out,"baseline",expected)
    started=time.perf_counter()
    psql("-f","/project/phase7/010_candidate_indexes.sql")
    index_ms=(time.perf_counter()-started)*1000
    after_size=int(query("SELECT pg_indexes_size('bench.sale_line')"))
    indexed=measure(out,"indexed",expected)
    for k in QUERIES:
        assert baseline[k]["result_sha256"]==indexed[k]["result_sha256"]
    report={"scope":"synthetic benchmark projection only","rows":240000,
            "metadata":meta,"index_bytes_before":before_size,"index_bytes_after":after_size,
            "index_setup_wall_ms_including_analyze_and_client":round(index_ms,3),
            "baseline":baseline,"indexed":indexed,"independent_result_parity":True}
    (out/"benchmark.json").write_text(json.dumps(report,indent=2)+"\n")
    print("BENCHMARK_RESULT "+json.dumps(report,sort_keys=True))
    # Preserve complete plans in CI logs as well as local output.
    for p in sorted(out.glob("*-plans.json")):
        plans=json.loads(p.read_text())
        print("REPRESENTATIVE_PLAN "+p.name+" "+json.dumps(plans[0],sort_keys=True))

if __name__=="__main__":
    main(Path(sys.argv[1]))
