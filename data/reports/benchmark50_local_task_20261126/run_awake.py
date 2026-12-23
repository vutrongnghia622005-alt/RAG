"""Run a fresh staged benchmark under the parent's temporary caffeinate assertion."""
import datetime
import json
import shutil
import subprocess
from pathlib import Path

TASK = Path(__file__).resolve().parent
OUTPUT = Path("data/reports/legal_benchmark_50_20261126_local_v17")
COMPOSE = ["docker", "compose", "--env-file", "models/local_qwen35.env", "-f", "compose.local-rag.yaml"]
if OUTPUT.exists():
    raise SystemExit("Existing output preserved; choose a new run directory.")
assertions = subprocess.check_output(["pmset", "-g", "assertions"], text=True)
(TASK / "awake_assertions.log").write_text("\n".join(line for line in assertions.splitlines()
    if any(word in line for word in ("PreventUserIdleSystemSleep", "PreventSystemSleep", "caffeinate"))) + "\n")


def run(command, name):
    with (TASK / name).open("w") as stream:
        subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, check=True)


slots = subprocess.check_output(["docker", "exec", "legal-rag-local-web-1", "python", "-c",
    'import json,urllib.request; print(json.dumps([{"id":r["id"],"is_processing":r["is_processing"]} '
    'for r in json.load(urllib.request.urlopen("http://legal-qwen-local:8080/slots",timeout=10))]))'], text=True)
(TASK / "awake_idle_before.json").write_text(slots)
if any(slot["is_processing"] for slot in json.loads(slots)):
    raise SystemExit("Model busy; do not interrupt another request.")
run(COMPOSE + ["stop", "qwen"], "awake_model_stop.log")
try:
    run(COMPOSE + ["run", "--rm", "--no-deps", "-e", "PYTHONDONTWRITEBYTECODE=1", "app", "-B", "-m", "evaluation.benchmark_current_50",
                   "--stage", "retrieve", "--output-dir", str(OUTPUT)], "awake_retrieval_run.log")
finally:
    run(["bash", "scripts/local_rag.sh", "up"], "awake_model_restore.log")

context = {"policy": "all_selected_sources_v17_isolated_assumptions", "attempt": "20261126_local",
    "prior_attempt": "legal_benchmark_50_20261120_v17_awake_v2",
    "execution_change": "Temporary caffeinate -i -s for this process only; cannot prevent lid-close sleep",
    "core_gold_or_model_changed": False, "answer_cache": False, "query_cache": False,
    "gold_in_prompt_or_gate": False, "paid_external_calls": 0,
    "timing": "staged wall time; OS sleep events must still be checked before interpreting latency",
    "started_generation_utc": datetime.datetime.now(datetime.timezone.utc).isoformat()}
(OUTPUT / "run_context.json").write_text(json.dumps(context, ensure_ascii=False, indent=2) + "\n")
shutil.copyfile(TASK / "source_snapshot.tar.gz", OUTPUT / "source_snapshot.tar.gz")
run(COMPOSE + ["run", "--rm", "--no-deps", "-e", "PYTHONDONTWRITEBYTECODE=1", "app", "-B", "-m", "evaluation.benchmark_current_50",
               "--stage", "generate", "--output-dir", str(OUTPUT)], "awake_generation_run.log")
run(["python3", "-B", "-m", "evaluation.benchmark_current_50", "--stage", "report", "--output-dir", str(OUTPUT)],
    "awake_report_run.log")
run(["python3", "-B", str(TASK / "build_review.py"), str(OUTPUT)], "awake_review_build.log")
print(json.dumps({"status": "complete", "output": str(OUTPUT)}, ensure_ascii=False), flush=True)
