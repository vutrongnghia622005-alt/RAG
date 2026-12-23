#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

action="${1:-help}"
if [[ $# -gt 0 ]]; then shift; fi
# The web UI defaults to Kimi C. Only explicit arm A needs the local model.
if [[ "$action" == web && "${DIALUAT_ARM:-C}" != A ]]; then
  exec bash scripts/kimi_rag.sh web "$@"
fi
if [[ "$action" == prepare ]]; then
  python3 -m scripts.prepare_local_qwen
  exit
fi
if [[ "$action" == help ]]; then
  echo 'Usage: bash scripts/local_rag.sh {prepare|up|web|web-stop|chat|ask QUESTION|smoke OUTPUT_DIR|status|down}'
  exit
fi
if [[ ! -f models/local_qwen35.env ]]; then
  echo 'Run bash scripts/local_rag.sh prepare first.' >&2
  exit 1
fi
compose=(docker compose --env-file models/local_qwen35.env -f compose.local-rag.yaml)
case "$action" in
  up|chat|web)
    python3 -c 'from scripts.prepare_local_qwen import MODEL,SHA256,digest; assert digest("models/"+MODEL)==SHA256, "GGUF changed"'
    "${compose[@]}" up -d qwen
    "${compose[@]}" run --rm --no-deps app -m scripts.smoke_local_qwen --health-only
    if [[ "$action" == chat ]]; then
      "${compose[@]}" run --rm --no-deps app -m scripts.chat_legal "$@"
    elif [[ "$action" == web ]]; then
      "${compose[@]}" --profile web up -d --wait --wait-timeout 60 web
      echo 'Open http://127.0.0.1:8765'
    fi
    ;;
  web-stop) "${compose[@]}" --profile web stop web ;;
  ask)
    "${compose[@]}" run --rm --no-deps app -m scripts.answer_legal_question "$@" --generate
    ;;
  smoke)
    if [[ $# -ne 1 ]]; then echo 'smoke requires a new output directory' >&2; exit 1; fi
    "${compose[@]}" run --rm --no-deps app -m evaluation.evaluate_legal_answers \
      --live --max-model-requests 3 \
      --question-ids legal_dev_001 legal_dev_013 legal_dev_012 legal_dev_037 legal_dev_057 legal_dev_052 \
      --output-dir "$1"
    ;;
  status) "${compose[@]}" ps ;;
  down) "${compose[@]}" --profile web down ;;
  *) echo "Unknown action: $action" >&2; exit 1 ;;
esac
