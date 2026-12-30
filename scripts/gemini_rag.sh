#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
action="${1:-help}"
if [[ $# -gt 0 ]]; then shift; fi
export DIALUAT_GENERATION_PROVIDER=gemini
export GEMINI_MODEL=gemini-helium
export DIALUAT_ARM=C
unset NVIDIA_API_KEY MOONSHOT_API_KEY
compose=(docker compose --env-file models/local_qwen35.env -f compose.local-rag.yaml -f compose.gemini.yaml)
case "$action" in
  deps)
    python3 -m pip install --only-binary=:all: --target .cache/kimi-deps -r requirements-kimi.txt
    exit ;;
  stop) "${compose[@]}" --profile web stop web; exit ;;
  web|ask|chat) ;;
  *) echo 'bash scripts/gemini_rag.sh {web|ask QUESTION|chat|deps|stop}'; exit ;;
esac
if [[ -z "${GEMINI_API_KEY:-}" && -t 0 ]]; then
  echo 'Tạo khóa tại https://aistudio.google.com/apikey. Gemini API dùng hạn mức của tài khoản Google.'
  IFS= read -r -s -p 'Dán GEMINI_API_KEY (nhập ẩn): ' GEMINI_API_KEY
  echo
fi
if [[ -n "${GEMINI_API_KEY:-}" && "$GEMINI_API_KEY" == *[[:space:]]* ]]; then
  echo 'GEMINI_API_KEY chứa khoảng trắng.' >&2
  exit 1
fi
export GEMINI_API_KEY="${GEMINI_API_KEY:-}"
case "$action" in
  web)
    if [[ -z "${KIMI_APPROVED_SHA256:-}" ]]; then
      export KIMI_WEB_PUBLIC_QA=1
    fi
    echo 'Câu hỏi công khai và đoạn luật liên quan được gửi tới Google khi bật soạn trả lời.'
    "${compose[@]}" --profile web up -d --no-deps --wait --wait-timeout 180 web
    echo 'http://127.0.0.1:8765 · Gemini Helium Agent'
    if [[ -z "$GEMINI_API_KEY" ]]; then
      echo 'Chưa có GEMINI_API_KEY. Chạy lại lệnh này trong Terminal để nhập khóa.'
    fi ;;
  ask) "${compose[@]}" run --rm --no-deps app -m scripts.answer_legal_question --generate "$@" ;;
  chat) "${compose[@]}" run --rm --no-deps app -m scripts.chat_legal "$@" ;;
esac
