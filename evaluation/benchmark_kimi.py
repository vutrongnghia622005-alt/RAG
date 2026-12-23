"""Three-arm diagnostic. Default is offline; --live authorizes the reviewed cases only."""
import argparse
import csv
import json
import math
import os
import re
import time
from collections import Counter
from itertools import combinations
from pathlib import Path
from statistics import mean

from evaluation.benchmark_current_50 import score
from evaluation.benchmark_legal_50 import digest, load_dataset
from src.generation.kimi_client import KimiClient, configured_endpoint
from src.generation.kimi_pipeline import PRIVATE, pack, prepare
from src.generation.qwen38_client import _request, config, verify_server
from src.retrieval.kimi_retrieval import INDEX, classify
from src.retrieval.legal_filters import parse_filters
from src.services.kimi_runner import KimiRunner, metrics

DATASET = Path("evaluation/legal_benchmark_50.jsonl")
GROUPS = ("article", "clause", "semantic", "multi", "validity")
WARM = "Giải thích khoản 1 Điều 29 Luật Đất đai 2024 về lối đi qua thửa đất liền kề."
QUALITY = ("selected_gold_group_coverage", "cited_gold_source_group_coverage_proxy",
           "required_phrase_coverage_proxy", "citation_structure_pass", "expected_behavior_pass",
           "automatic_score_100")
FIELDS = ["id", "group", "round", "arm", "status", "ms", "first_ms", "error",
          *[k for k in metrics() if k != "first_ms"], "gate", "branches", "group_links", *QUALITY]


def distribution(values):
    data = sorted(v for v in values if v is not None)
    if not data:
        return {"n": 0}
    return {"n": len(data), "mean": round(mean(data), 3),
            "p50": round(data[math.ceil(.5 * len(data)) - 1], 3),
            "p95": round(data[math.ceil(.95 * len(data)) - 1], 3)}


def summary(rows):
    arms = {}
    by_id = {}
    for arm in "ABC":
        selected = [r for r in rows if r["arm"] == arm]
        if not selected:
            continue
        valid = [r for r in selected if r["status"] in ("pass", "generated") and r["llm_calls"]]
        by_id[arm] = {(r["id"], r["round"]): r for r in valid}
        status = Counter(r["status"] for r in selected)
        arms[arm] = dict(n=len(selected), statuses=status, blocked=status["blocked"],
                         errors=Counter(r["error"] for r in selected if r["error"]),
                         completed_generation_ms=distribution(r["ms"] for r in valid),
                         prepared_ms=distribution(r["ms"] for r in selected if r["status"] == "prepared"),
                         prepared_source_coverage=distribution(r.get("selected_gold_group_coverage")
                             for r in selected if r["status"] == "prepared"),
                         first_content_ms=distribution(r["first_ms"] for r in valid),
                         literal_ms=distribution(r["ms"] for r in selected if r["status"] == "literal"),
                         quality={k: distribution(r.get(k) for r in selected) for k in QUALITY})
    pairs = {}
    for a, b in combinations(arms, 2):
        common = by_id[a].keys() & by_id[b].keys()
        deltas = {metric: distribution(by_id[b][k][metric] - by_id[a][k][metric]
                    for k in common if by_id[a][k].get(metric) is not None and by_id[b][k].get(metric) is not None)
                  for metric in QUALITY}
        pairs[a + "_" + b] = dict(n=len(common), quality_change=deltas, saved_ms=distribution(
            by_id[a][k]["ms"] - by_id[b][k]["ms"] for k in common))
    return {"arms": arms, "pairs": pairs}


def read_cases(path, replay):
    if not path:
        return [dict(id=q["question_id"], group=classify(q["question"], parse_filters(
            q["question"], as_of_date=q.get("as_of_date"))), question=q["question"],
                     as_of_date=q.get("as_of_date"), reference=q) for q in load_dataset(DATASET)]
    cases, seen = [], set()
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        fields = {"id", "group", "messages" if replay else "question"}
        if set(row) != fields or row["group"] not in GROUPS or row["id"] in seen or not re.fullmatch(
                r"[A-Za-z][A-Za-z0-9_-]{0,49}", row["id"]):
            raise ValueError("ID, nhóm hoặc trường đầu vào không hợp lệ")
        if replay:
            if not row["messages"] or any(set(m) != {"role", "content"} or m["role"] not in ("system", "user")
                    or not isinstance(m["content"], str) or not m["content"].strip() for m in row["messages"]):
                raise ValueError("Chỉ phát lại system và user đã duyệt")
        elif not isinstance(row["question"], str) or not row["question"].strip():
            raise ValueError("Thiếu câu hỏi")
        seen.add(row["id"])
        cases.append(row)
    if not cases:
        raise ValueError("Tập câu hỏi rỗng")
    return cases


def public_prompts(cases):
    """Reconstruct the exact public inputs. Gazette dates may resemble phone numbers."""
    runner = KimiRunner(warm=False)
    try:
        for case in cases:
            q = case["question"]
            found = runner.retriever.search(q, case.get("as_of_date"))
            prepared = prepare(q, found, runner.pages, runner.retriever.h.metadata, approved=True)
            if prepared["gate"] != "ok" or prepared["literal_only"] or not prepared["cloud_safe"]:
                continue
            batches = pack(prepared)
            if len(batches) == 1:
                yield dict(id=case["id"], group=case["group"], messages=batches[0][1])
    finally:
        runner.close()


def replay_case(case, client, arm, timing):
    messages = case["messages"]
    if arm == "A":
        timing["llm_calls"] = 1
        start = time.monotonic()
        payload = _request("/chat/completions", timeout=600, body={
            "model": config()["model"], "messages": messages, "stream": False,
            "temperature": 0, "max_tokens": 2048})
        timing["llm_ms"] = (time.monotonic() - start) * 1000
        choice = payload["choices"][0]
        if choice["finish_reason"] != "stop" or not choice["message"]["content"].strip():
            raise ValueError("qwen_incomplete")
        timing.update(input_tokens=payload.get("usage", {}).get("prompt_tokens"),
                      output_tokens=payload.get("usage", {}).get("completion_tokens"))
    else:
        client.generate(messages, timing=timing, complex_query=case["group"] in ("multi", "article"),
                        json_mode=False, output_tokens=2048)
    return {"status": "generated"}


def measure(case, arm, round_no, runner, client, replay, preflight):
    start = time.monotonic()
    timing = metrics()
    row = dict(id=case["id"], group=case["group"], round=round_no, arm=arm, error="")
    try:
        if replay:
            row.update(replay_case(case, client, arm, timing))
        else:
            answer, found = runner.run(case["question"], arm, generate=not preflight, approved=True,
                                       as_of_date=case.get("as_of_date"), preflight=preflight)
            timing = answer["timing"]
            row.update(status=answer["kimi_status"], gate=answer["gate_status"])
            if row["status"] in ("error", "fallback"):
                reason = answer.get("reason") or ""
                row["error"] = reason if re.fullmatch(r"[a-z_0-9]{1,64}", reason) else "generation_failed"
            groups = answer.get("groups", {})
            row["branches"] = "|".join(",".join(g["branches"]) for g in groups.values())
            row["group_links"] = json.dumps({k: [next(s["chunk_id"] for s in answer["evidence"]
                    if s["citation_id"] == code) for code in g["direct"]] for k, g in groups.items()})
            timing["ms"] = (time.monotonic() - start) * 1000
            # Score after stopping the clock. Never log answers, messages, references or provider payloads.
            if case.get("reference"):
                graded = score(case["reference"], {"retrieval": found, "retrieval_wall_seconds":
                               timing["retrieve_ms"]/1000}, {**answer, "staged_total_seconds": timing["ms"]/1000})
                if preflight:
                    row.update(selected_gold_group_coverage=graded["selected_gold_group_coverage"],
                               expected_behavior_pass=int(case["reference"]["expected_status"] == row["gate"]))
                else:
                    row.update({k: graded[k] for k in QUALITY})
    except Exception as error:
        row.update(status="error", error=type(error).__name__)
    timing.setdefault("ms", (time.monotonic() - start) * 1000)
    row.update({k: round(v, 3) if isinstance(v, float) else v for k, v in timing.items()})
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, help="Approved raw JSONL. Defaults to the frozen 50.")
    parser.add_argument("--replay", type=Path, help="Approved messages JSONL, generation only")
    parser.add_argument("--id", help="Only measure this ID")
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--out", type=Path)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--preflight", action="store_true", help="C gate, sources and packing only")
    actions.add_argument("--export-replay", type=Path, help="Export single prompts from the frozen benchmark for review")
    actions.add_argument("--live", action="store_true", help="Send reviewed input to Kimi. Paid calls.")
    args = parser.parse_args()
    if args.export_replay and (args.cases or args.replay):
        parser.error("Chỉ xuất prompt từ bộ câu hỏi công khai của dự án")
    if args.rounds < 1 or (args.replay and (args.cases or args.preflight)):
        parser.error("Invalid mode or round count")
    cases = read_cases(args.cases or args.replay, bool(args.replay))
    if args.id:
        cases = [q for q in cases if q["id"] == args.id]
        if not cases:
            parser.error("Unknown ID")
    rounds, arms = (1, "C") if args.preflight else (args.rounds, "ABC")
    endpoint = configured_endpoint()
    manifest = {"mode": "preflight" if args.preflight else "replay" if args.replay else "full",
                "cases": len(cases), "rounds": rounds, "arms": arms, "runs": len(cases)*len(arms)*rounds,
                "index": INDEX, "provider": endpoint.provider, "model": endpoint.model,
                "answer_cache": False, "semantic_support": "not_verified",
                "dataset_sha256": digest(args.cases or args.replay or DATASET),
                "parallel_groups": int(os.getenv("KIMI_PARALLEL_GROUPS", "2"))}
    print(json.dumps(manifest), flush=True)
    if args.export_replay:
        with args.export_replay.open("x", encoding="utf-8") as stream:
            for record in public_prompts(cases):
                stream.write(json.dumps(record, ensure_ascii=False) + "\n")
        return
    if not args.live and not args.preflight:
        return
    if args.live:
        if not os.getenv(endpoint.key_env, "").strip():
            parser.error("Thiếu " + endpoint.key_env)
        public = {c["id"]: c for c in public_prompts(read_cases(None, False))} if args.replay else {}
        for case in cases:
            if case == public.get(case["id"]):
                continue
            contents = [m["content"] for m in case["messages"]] if args.replay else [case["question"]]
            if any(PRIVATE.search(s) or re.search(r"gold_answer|gold_chunk_ids|đáp án chuẩn", s, re.I)
                   for s in contents):
                parser.error("Phát hiện dữ liệu riêng hoặc nhãn tham chiếu trong đầu vào")
        verify_server()
    if not args.out:
        parser.error("Cần --out trỏ đến thư mục mới")
    args.out.mkdir(parents=True, exist_ok=False)
    client = KimiClient()
    rows = []
    try:
        runner = None if args.replay else KimiRunner(client=client)
        if runner and not runner.retriever.dense_ready:
            raise RuntimeError("Dense startup verification failed")
        if args.live:
            warm = dict(id="warmup", group="clause", question=WARM, messages=[dict(role="user", content=WARM)])
            for arm in arms:
                probe = measure(warm, arm, 0, runner, client, args.replay, False)
                if probe["status"] == "error" or not probe["llm_calls"]:
                    raise RuntimeError("Warmup failed: " + arm + " " + probe["error"])
        with (args.out/"timing.csv").open("x", newline="", encoding="utf-8") as output:
            writer = csv.DictWriter(output, fieldnames=FIELDS)
            writer.writeheader()
            for n in range(rounds):
                for index, case in enumerate(cases):
                    offset = (n + index) % len(arms)
                    for arm in arms[offset:] + arms[:offset]:
                        row = measure(case, arm, n + 1, runner, client, args.replay, args.preflight)
                        rows.append(row)
                        writer.writerow(row)
                        output.flush()
                        print(row["id"], n + 1, arm, row["status"], row["ms"], flush=True)
    finally:
        client.close()
        report = dict(manifest, measured=len(rows), **summary(rows),
                      groups={g: summary([row for row in rows if row["group"] == g]) for g in GROUPS})
        (args.out/"summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n")


if __name__ == "__main__":
    main()
