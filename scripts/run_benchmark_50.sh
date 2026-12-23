#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -lt 1 ]]; then
  echo 'Usage: bash scripts/run_benchmark_50.sh OUTPUT_DIR [--resume]' >&2
  exit 1
fi
benchmark_output="$1"
shift
compose=(docker compose --env-file models/local_qwen35.env -f compose.local-rag.yaml)
"${compose[@]}" run --rm --no-deps app -m evaluation.benchmark_legal_50 \
  --stage retrieve --output-dir "$benchmark_output" "$@"
trap 'docker compose --env-file models/local_qwen35.env -f compose.local-rag.yaml stop qwen >/dev/null' EXIT
bash scripts/local_rag.sh up
"${compose[@]}" run --rm --no-deps app -m evaluation.benchmark_legal_50 \
  --stage generate --output-dir "$benchmark_output" "$@"
"${compose[@]}" run --rm --no-deps app -m evaluation.benchmark_legal_50 \
  --stage report --output-dir "$benchmark_output"
