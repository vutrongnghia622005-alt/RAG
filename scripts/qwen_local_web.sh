#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
action="${1:-start}"
compose=(docker compose --env-file models/local_qwen35.env -f compose.qwen-local-web.yaml)

case "$action" in
  start)
    # Keep the cloud container intact so switching back never needs credential extraction.
    if [[ -n "$(docker ps --filter 'name=^/legal-rag-local-web-1$' --format '{{.Names}}')" ]]; then
      docker stop legal-rag-local-web-1
    fi
    bash scripts/local_rag.sh up
    "${compose[@]}" up -d --wait --wait-timeout 120 web
    echo 'http://127.0.0.1:8765 · Qwen3.5-4B local'
    ;;
  stop) "${compose[@]}" stop web ;;
  gemini)
    "${compose[@]}" stop web
    if [[ -n "$(docker ps --filter 'name=^/legal-qwen-local$' --format '{{.Names}}')" ]]; then
      docker stop legal-qwen-local
    fi
    docker start legal-rag-local-web-1
    echo 'http://127.0.0.1:8765 · Gemini Helium Agent'
    ;;
  status)
    docker ps -a --filter name=legal-rag --filter name=legal-qwen --format '{{.Names}} {{.Status}} {{.Ports}}'
    ;;
  *) echo 'bash scripts/qwen_local_web.sh {start|stop|gemini|status}' >&2; exit 1 ;;
esac
