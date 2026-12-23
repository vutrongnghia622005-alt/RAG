#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
action="${1:-help}"
if [[ $# -gt 0 ]]; then shift; fi
export DIALUAT_ARM="${DIALUAT_ARM:-C}"
export KIMI_PROVIDER="${KIMI_PROVIDER:-nvidia}"
if [[ "$action" == web-free ]]; then
  export KIMI_PROVIDER=nvidia
  unset KIMI_MODEL
fi
case "$KIMI_PROVIDER" in
  nvidia) unset MOONSHOT_API_KEY; key_var=NVIDIA_API_KEY; provider="NVIDIA Build" ;;
  moonshot) unset NVIDIA_API_KEY; key_var=MOONSHOT_API_KEY; provider="Moonshot" ;;
  *) echo 'KIMI_PROVIDER phải là nvidia hoặc moonshot.' >&2; exit 2 ;;
esac
local_compose=(docker compose --env-file models/local_qwen35.env -f compose.local-rag.yaml)
compose=("${local_compose[@]}" -f compose.kimi.yaml)
case "$action" in
  web-free|web-connect)
    export DIALUAT_ARM=C
    if [[ "$KIMI_PROVIDER" == nvidia ]]; then
      echo 'Kimi K3.1 Pro qua NVIDIA Build. Bản thử nghiệm miễn phí có hạn mức. Không tự chuyển sang dịch vụ trả phí.'
      echo 'Lấy khóa NVIDIA tại https://build.nvidia.com/moonshotai/kimi-k3_1-pro/build'
    else
      echo 'API Moonshot có thể tính phí.'
    fi
    if [[ -z "${KIMI_APPROVED_SHA256:-}" ]]; then
      echo "Web gửi câu hỏi công khai và đoạn luật liên quan đến $provider khi bật soạn trả lời. Không nhập dữ liệu riêng tư."
      export KIMI_WEB_PUBLIC_QA=1
    else
      echo "Web chỉ gửi các câu hỏi trong danh sách đã duyệt đến $provider."
    fi
    if [[ -z "${!key_var:-}" ]]; then
      [[ -t 0 ]] || { echo "Hãy chạy $action trực tiếp trong Terminal để nhập $key_var." >&2; exit 1; }
      IFS= read -r -s -p "Dán khóa $provider ($key_var, nhập ẩn): " "$key_var"
      echo
    fi
    if [[ -z "${!key_var}" || "${!key_var}" == *[[:space:]]* ]]; then
      echo "Khóa $provider trống hoặc chứa khoảng trắng." >&2
      exit 1
    fi
    if [[ "$KIMI_PROVIDER" == nvidia && "${!key_var}" == sk-* ]]; then
      echo 'Cần khóa NVIDIA Build. Không dán khóa Moonshot.' >&2
      exit 1
    fi
    export "$key_var"
    action=web ;;
  deps)
    python3 -m pip install --only-binary=:all: --target .cache/kimi-deps -r requirements-kimi.txt
    exit ;;
  web-stop) "${compose[@]}" --profile web stop web; exit ;;
  benchmark)
    live=false
    for arg in "$@"; do
      if [[ "$arg" == --live ]]; then live=true; fi
    done
    if [[ "$live" == true ]]; then
      [[ -n "${!key_var:-}" ]] || { echo "Thiếu $key_var." >&2; exit 1; }
      bash scripts/local_rag.sh up
      "${compose[@]}" run --rm --no-deps app -m evaluation.benchmark_kimi "$@"
    else
      # Offline checks use the internal network without forwarding provider credentials.
      "${local_compose[@]}" run --rm --no-deps \
        -e KIMI_PROVIDER="$KIMI_PROVIDER" \
        -e KIMI_PARALLEL_GROUPS="${KIMI_PARALLEL_GROUPS:-2}" \
        -e KIMI_CONTEXT_TOKENS="${KIMI_CONTEXT_TOKENS:-1000000}" \
        -e KIMI_JINA="${KIMI_JINA:-1}" app -m evaluation.benchmark_kimi "$@"
    fi
    exit ;;
  web|ask|chat) ;;
  *) echo 'bash scripts/kimi_rag.sh {deps|benchmark [--preflight|--live]|chat|ask QUESTION|web|web-free|web-connect|web-stop}'; exit ;;
esac
case "$DIALUAT_ARM" in
  A) exec bash scripts/local_rag.sh "$action" "$@" ;;
  B) bash scripts/local_rag.sh up ;;
  C) ;;
  *) echo 'DIALUAT_ARM phải là A, B hoặc C' >&2; exit 2 ;;
esac
case "$action" in
  web) "${compose[@]}" --profile web up -d --no-deps --wait --wait-timeout 180 web
       echo 'http://127.0.0.1:8765'
       "${compose[@]}" --profile web exec -T web python -c '
import json, urllib.request
with urllib.request.urlopen("http://127.0.0.1:8765/api/v1/health", timeout=5) as response:
    provider = json.load(response)["provider"]
state = provider["connection"]
print(provider["provider"], provider["model"])
if state == "invalid_key":
    raise SystemExit("Khóa API bị từ chối (401). Hãy nhập lại khóa của nhà cung cấp đã chọn.")
print({"authenticated": "Khóa đã qua xác thực.",
       "configured": "Đã nạp khóa NVIDIA. Gửi một câu hỏi công khai trên web để kiểm tra lượt sinh đầu tiên.",
       "missing_key": "Chưa nhập khóa API. Web chỉ tra cứu nguồn."}.get(state, "Chưa xác thực được khóa API."))
' ;;
  chat) "${compose[@]}" run --rm --no-deps app -m scripts.chat_legal "$@" ;;
  ask) "${compose[@]}" run --rm --no-deps app -m scripts.answer_legal_question --generate "$@" ;;
esac
