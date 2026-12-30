"use strict";

const $ = (id) => document.getElementById(id);
const number = new Intl.NumberFormat("vi-VN");
const desktop = matchMedia("(min-width: 54rem)");
const state = { documents: [], corpusLoaded: false, benchmarkLoaded: false, chunkPage: 1,
  chunkPages: 1, chunkFilters: {}, chunkRequest: 0, benchmarkRequest: 0, benchmarkAnswers: [] };
const activeForms = new WeakSet();
const HISTORY_KEY = "dia-luat.history.v1";
const SIDEBAR_KEY = "dia-luat.sidebar-compact.v1";
const SIDEBAR_WIDTH_KEY = "dia-luat.sidebar-width.v1";

let questionHistory = [];
let toastTimer;

const statuses = {
  literal: ["Nguyên văn", "teal"],
  blocked: ["Cần xác minh", "review"],
  fallback: ["Chỉ hiển thị nguồn", "review"],
  error: ["Dịch vụ gặp lỗi", "error"],
  gemini_quota: ["Tạm hết hạn mức Gemini", "review"],
  needs_human_review: ["Đã soạn câu trả lời", "teal"],
  answerable: ["Đã tìm thấy nguồn", "teal"],
  retrieval_only: ["Kết quả tra cứu", "teal"],
  insufficient_evidence: ["Chưa đủ căn cứ", "review"],
  temporal_verification_required: ["Cần xác minh hiệu lực", "review"],
  needs_clarification: ["Cần làm rõ câu hỏi", "review"],
  partial: ["Chỉ có một phần kết quả", "review"],
  partial_review: ["Bản nháp chưa đầy đủ", "review"],
  failed: ["Chưa thực hiện được", "error"]
};
const reasons = {
  multi_article_coverage_unverified: "Chưa kiểm chứng đủ các nhóm căn cứ cho câu hỏi liên quan nhiều điều.",
  evidence_coverage_unverified: "Các đoạn tìm thấy chưa đủ để xác định một câu trả lời đầy đủ.",
  invalid_source_evidence: "Một nguồn chưa qua kiểm tra liên kết hoặc nội dung.",
  article_legal_status_unverified: "Hiệu lực của điều hoặc khoản chưa có đủ bằng chứng xác minh.",
  question_scope_ambiguous: "Cần xác định thêm văn bản, điều khoản hoặc phạm vi câu hỏi.",
  context_token_budget_exceeded: "Nội dung căn cứ vượt ngân sách. Các đoạn nguồn được giữ nguyên để bạn đọc lại.",
  citation_check_failed: "Bản nháp không đạt kiểm tra trích dẫn; dưới đây là các đoạn nguồn để đối chiếu.",
  endpoint_timeout: "Mô hình chưa trả lời trong thời gian cho phép. Bạn vẫn có thể đọc các đoạn nguồn.",
  endpoint_unavailable: "Chưa kết nối được mô hình. Bạn vẫn có thể đọc các đoạn nguồn.",
  provider_not_configured: "Chưa cấu hình mô hình sinh. Bạn có thể dùng chế độ chỉ tra cứu.",
  generation_input_error: "Chưa chuẩn bị được đầu vào để sinh bản nháp. Các đoạn nguồn vẫn được giữ lại."
};
const errors = {
  question_required: "Hãy nhập câu hỏi cần tra cứu.", empty_question: "Hãy nhập câu hỏi cần tra cứu.",
  contract_text_required: "Hãy nhập nội dung hợp đồng cần đối chiếu.", empty_contract: "Hãy nhập nội dung hợp đồng cần đối chiếu.",
  invalid_date: "Ngày áp dụng chưa hợp lệ.", invalid_request: "Dữ liệu gửi lên chưa hợp lệ. Hãy kiểm tra lại biểu mẫu.",
  request_too_large: "Nội dung quá dài. Hãy chia thành các phần nhỏ hơn.",
  job_queue_full: "Đang có nhiều tác vụ. Hãy thử lại sau khi tác vụ hiện tại hoàn tất.",
  job_not_found: "Không tìm thấy tác vụ. Hãy kiểm tra kết nối rồi thử lại.",
  source_not_found: "Chưa tìm được tệp nguồn.", benchmark_not_found: "Không tìm thấy lần chạy đã chọn.",
  internal_error: "Tác vụ gặp lỗi khi xử lý. Hãy xem lại nguồn hoặc thử lại.",
  queue_full: "Đang có nhiều tác vụ. Hãy chờ một tác vụ hoàn tất rồi thử lại.",
  not_found: "Không tìm thấy nội dung yêu cầu. Hãy tải lại danh sách và thử lại.",
  processing_failed: "Tác vụ chưa xử lý được. Hãy kiểm tra cấu hình dịch vụ hoặc thử lại với nội dung ngắn hơn.",
  workspace_unavailable: "Chưa đọc được dữ liệu dự án. Hãy kiểm tra máy chủ và thư mục dữ liệu.",
  invalid_body_size: "Nội dung gửi lên vượt giới hạn. Hãy chia thành các phần nhỏ hơn.",
  json_required: "Định dạng dữ liệu chưa hợp lệ. Hãy tải lại trang rồi thử lại.",
  local_origin_required: "Yêu cầu cần được gửi từ chính trang ứng dụng này.",
  invalid_response: "Phản hồi máy chủ chưa hợp lệ. Hãy kiểm tra kết nối và tải lại trang.",
  invalid_job_response: "Máy chủ chưa xác nhận tác vụ. Hãy kiểm tra kết nối trước khi gửi lại.",
  invalid_job_state: "Chưa đọc được trạng thái tác vụ. Hãy kiểm tra máy chủ rồi thử lại.",
  network_error: "Chưa kết nối được ứng dụng. Hãy kiểm tra máy chủ và thử lại."
};

function el(tag, className = "", text = null) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== null && text !== undefined) node.textContent = String(text);
  return node;
}
function icon(name) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  node.classList.add("icon"); node.setAttribute("aria-hidden", "true");
  const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
  use.setAttribute("href", `#icon-${name}`); node.append(use); return node;
}
function toast(text) {
  clearTimeout(toastTimer); $("toast").textContent = text; $("toast").hidden = false;
  toastTimer = setTimeout(() => { $("toast").hidden = true; }, 4000);
}
function badge(status) {
  const [label, tone] = statuses[status] || [status || "Chưa có trạng thái", ""];
  return el("span", `badge ${tone}`, label);
}
// The hidden field keeps the filter value in the form and existing API calls.
function createPicker(root) {
  const field = $(root.dataset.picker);
  const trigger = root.querySelector(".picker-trigger");
  const display = trigger.firstElementChild;
  const list = $(trigger.getAttribute("aria-controls"));
  const placeholder = display.textContent;
  let options = [];
  let active = -1;
  let typed = "";
  let lastKey = 0;

  function sync() {
    display.textContent = options.find((option) => option.value === field.value)?.label || placeholder;
    for (const [index, node] of [...list.children].entries()) {
      node.setAttribute("aria-selected", String(options[index].value === field.value));
    }
  }
  function focusOption(index) {
    active = (index + options.length) % options.length;
    for (const [position, node] of [...list.children].entries()) node.classList.toggle("active", position === active);
    const node = list.children[active];
    trigger.setAttribute("aria-activedescendant", node.id);
    node.scrollIntoView({ block: "nearest" });
  }
  function close() {
    trigger.setAttribute("aria-expanded", "false");
    trigger.removeAttribute("aria-activedescendant");
    list.hidden = true;
    typed = "";
  }
  function open() {
    if (!options.length) return;
    trigger.setAttribute("aria-expanded", "true");
    list.hidden = false;
    focusOption(Math.max(0, options.findIndex((option) => option.value === field.value)));
  }
  function select(index) {
    field.value = options[index].value;
    field.dispatchEvent(new Event("change", { bubbles: true }));
    close();
  }
  function setOptions(items) {
    close();
    options = items;
    list.replaceChildren(...items.map((option, index) => {
      const node = el("div", "picker-option", option.label);
      node.id = `${list.id}-${index}`;
      node.setAttribute("role", "option");
      node.addEventListener("mousedown", (event) => event.preventDefault());
      node.addEventListener("click", () => { trigger.focus({ preventScroll: true }); select(index); });
      return node;
    }));
    trigger.disabled = !items.length;
    sync();
  }

  trigger.addEventListener("click", () => list.hidden ? open() : close());
  trigger.addEventListener("blur", close);
  trigger.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !list.hidden) {
      event.preventDefault();
      event.stopPropagation();
      close();
      return;
    }
    if (["Enter", " "].includes(event.key)) {
      if (!list.hidden) {
        event.preventDefault();
        select(active);
      }
      return;
    }
    if (["ArrowDown", "ArrowUp", "Home", "End"].includes(event.key)) {
      event.preventDefault();
      if (list.hidden) {
        open();
        if (event.key === "ArrowUp" || event.key === "End") focusOption(options.length - 1);
      } else if (event.key === "Home") focusOption(0);
      else if (event.key === "End") focusOption(options.length - 1);
      else focusOption(active + (event.key === "ArrowDown" ? 1 : -1));
      return;
    }
    if (event.key.length !== 1 || event.isComposing || event.altKey || event.metaKey || event.ctrlKey) return;
    event.preventDefault();
    if (list.hidden) open();
    const now = performance.now();
    typed = (now - lastKey < 700 ? typed : "") + event.key.toLocaleLowerCase("vi");
    lastKey = now;
    const index = options.findIndex((option) => option.label.toLocaleLowerCase("vi").startsWith(typed));
    if (index >= 0) focusOption(index);
  });
  field.addEventListener("change", sync);
  return { setOptions, sync, close, set disabled(value) { trigger.disabled = value; if (value) close(); } };
}
const pickers = Object.fromEntries(Array.from(document.querySelectorAll("[data-picker]"), (root) =>
  [root.dataset.picker, createPicker(root)]));
pickers["document-filter"].setOptions([{ value: "", label: "Tất cả văn bản" }]);
pickers["benchmark-run"].disabled = true;
pickers["benchmark-status"].setOptions([{ value: "", label: "Tất cả" }]);

function message(container, text, type = "empty-state") {
  container.replaceChildren(el("div", type, text));
}
function errorText(error) {
  return errors[error.code] || `Chưa thực hiện được thao tác${error.code ? ` (${error.code})` : ""}.`;
}
function seconds(value) {
  return typeof value === "number" && Number.isFinite(value) ? `${value.toLocaleString("vi-VN", { maximumFractionDigits: 1 })} giây` : null;
}
async function api(path, options = {}) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 15000);
  try {
    const response = await fetch(path, { ...options, signal: controller.signal,
      headers: { "Content-Type": "application/json", ...options.headers } });
    let data;
    try { data = await response.json(); }
    catch (_) {
      const error = new Error("invalid_response");
      error.code = controller.signal.aborted ? "network_error" : "invalid_response";
      if (!controller.signal.aborted) error.status = response.status;
      throw error;
    }
    if (!response.ok) {
      const code = typeof data?.error === "string" ? data.error : data?.error?.code;
      const error = new Error(code || `http_${response.status}`);
      error.code = code || `http_${response.status}`; error.status = response.status; throw error;
    }
    if (!data || typeof data !== "object" || Array.isArray(data)) {
      const error = new Error("invalid_response"); error.code = "invalid_response"; throw error;
    }
    return data;
  } catch (error) {
    if (typeof error.code === "string") throw error;
    const failure = new Error("network_error"); failure.code = "network_error"; throw failure;
  } finally { clearTimeout(timeout); }
}

const pause = (milliseconds) => new Promise((resolve) => setTimeout(resolve, milliseconds));

function setSidebar(open) {
  const mobile = !desktop.matches;
  $("sidebar").classList.toggle("open", open);
  $("sidebar").inert = mobile && !open;
  $("menu-toggle").setAttribute("aria-expanded", String(open));
  if (open) {
    const firstControl = $("new-question").disabled ? $("close-menu") : $("new-question");
    firstControl.focus({ preventScroll: true });
  }
}
function setSidebarCompact(compact) {
  $("app-shell").classList.toggle("sidebar-compact", compact);
  $("sidebar-size-toggle").setAttribute("aria-expanded", String(!compact));
}
function saveSidebarMode(compact) {
  setSidebarCompact(compact);
  try { localStorage.setItem(SIDEBAR_KEY, String(compact)); }
  catch (_) { /* Keep the current layout when storage is unavailable. */ }
}
function setupSidebar() {
  const shell = $("app-shell");
  const edge = $("sidebar-edge");
  const styles = getComputedStyle(shell);
  const token = name => parseFloat(styles.getPropertyValue("--size-sidebar" + name));
  const compact = () => desktop.matches && shell.classList.contains("sidebar-compact");
  let width = token("");
  let drag;
  try {
    const saved = parseFloat(localStorage.getItem(SIDEBAR_WIDTH_KEY));
    if (Number.isFinite(saved) && saved > 0) width = saved;
  } catch (_) { /* Use the theme width. */ }

  function bounds() {
    const rem = parseFloat(getComputedStyle(document.documentElement).fontSize);
    const viewport = innerWidth / rem;
    const min = desktop.matches ? token("-min") : Math.min(token("-min"), viewport * 0.7);
    const max = desktop.matches
      ? Math.max(token("-max"), Math.min(token("-wide-max"), viewport * 0.4))
      : Math.min(token("-max"), viewport * token("-drawer-ratio"));
    return { rem, min, max };
  }
  function render({ rem, min, max } = bounds()) {
    const expanded = Math.min(max, Math.max(min, width));
    const current = compact() ? token("-compact") : expanded;
    shell.style.setProperty("--sidebar-width", expanded + "rem");
    edge.setAttribute("aria-valuemin", desktop.matches ? token("-compact") : min);
    edge.setAttribute("aria-valuemax", max);
    edge.setAttribute("aria-valuenow", current);
    edge.setAttribute("aria-valuetext", Math.round(current * rem) + " pixel");
  }
  function resize(next, limits) {
    if (compact()) saveSidebarMode(false);
    width = Math.min(limits.max, Math.max(limits.min, next));
    render(limits);
  }
  function saveWidth() {
    try { localStorage.setItem(SIDEBAR_WIDTH_KEY, String(width)); }
    catch (_) { /* The layout still works without storage. */ }
  }
  function toggle() {
    shell.classList.add("sidebar-interacted");
    saveSidebarMode(!compact());
    render();
    if (document.activeElement !== edge) {
      $(compact() ? "sidebar-brand-expand" : "sidebar-size-toggle").focus({ preventScroll: true });
    }
  }
  $("sidebar-size-toggle").addEventListener("click", toggle);
  $("sidebar-brand-expand").addEventListener("click", toggle);
  edge.addEventListener("keydown", event => {
    if (event.key === "Enter" && desktop.matches) {
      event.preventDefault();
      toggle();
      return;
    }
    const limits = bounds();
    const current = Math.min(limits.max, Math.max(limits.min, width));
    const steps = { ArrowLeft: current - 1, ArrowRight: current + 1, Home: limits.min, End: limits.max };
    if (!Object.hasOwn(steps, event.key)) return;
    event.preventDefault();
    if (compact() && event.key === "ArrowLeft") return;
    resize(steps[event.key], limits);
    saveWidth();
  });
  edge.addEventListener("pointerdown", event => {
    if (event.button !== 0 || drag) return;
    event.preventDefault();
    const start = $("sidebar").getBoundingClientRect().width;
    drag = { id: event.pointerId, x: event.clientX, start, limits: bounds(), viewport: innerWidth };
    shell.classList.add("resizing-sidebar");
    try { edge.setPointerCapture(event.pointerId); }
    catch (_) { /* Window listeners also support dragging without pointer capture. */ }
  });
  function finish(event) {
    if (!drag || (event?.pointerId !== undefined && event.pointerId !== drag.id)) return;
    const { id, moved } = drag;
    drag = null;
    shell.classList.remove("resizing-sidebar");
    if (edge.hasPointerCapture(id)) edge.releasePointerCapture(id);
    if (moved) saveWidth();
  }
  window.addEventListener("pointermove", event => {
    if (event.pointerId !== drag?.id) return;
    if (event.pointerType === "mouse" && !event.buttons) return finish(event);
    const delta = event.clientX - drag.x;
    if (compact() && delta <= drag.limits.rem / 4) return;
    drag.moved = true;
    resize((drag.start + delta) / drag.limits.rem, drag.limits);
  });
  window.addEventListener("pointerup", finish);
  window.addEventListener("pointercancel", finish);
  window.addEventListener("blur", finish);
  edge.addEventListener("lostpointercapture", finish);
  window.addEventListener("resize", () => {
    const limits = bounds();
    if (drag && (innerWidth !== drag.viewport || limits.rem !== drag.limits.rem)) finish();
    render(limits);
  });
  desktop.addEventListener("change", () => { finish(); render(); });
  render();
}
function setQAWorking(working) {
  $("new-question").disabled = working;
  $("question").disabled = working;
  $("qa-generate").disabled = working;
  $("as-of-date").disabled = working;
  for (const button of document.querySelectorAll("[data-question], .history-item")) button.disabled = working;
}
function showHistory() {
  const list = $("question-history"); list.replaceChildren();
  $("clear-history").disabled = !questionHistory.length;
  if (!questionHistory.length) { list.append(el("p", "history-empty", "Các câu hỏi của bạn sẽ xuất hiện ở đây.")); return; }
  for (const item of questionHistory) {
    const button = el("button", "history-item"); button.type = "button";
    button.classList.toggle("active", item.id === state.historyId);
    button.append(el("span", "", item.question));
    button.title = item.question; button.disabled = activeForms.has($("qa-form"));
    button.addEventListener("click", () => {
      if (activeForms.has($("qa-form"))) return;
      state.historyId = item.id; switchTab("qa");
      $("question").value = ""; $("question").setCustomValidity(""); $("as-of-date").value = item.asOfDate || "";
      $("advanced-options").hidden = !item.asOfDate;
      $("advanced-toggle").setAttribute("aria-expanded", String(Boolean(item.asOfDate)));
      $("qa-generate").checked = item.generate !== false;
      $("panel-qa").classList.add("has-answer");
      $("qa-job").replaceChildren();
      $("qa-result").replaceChildren();
      renderResult(item.result, $("qa-result"), { conversation: true, question: item.question });
      showHistory(); $("qa-result").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
    });
    list.append(button);
  }
}
function rememberQuestion(question, payload, result) {
  const item = { id: crypto.randomUUID(), question, generate: payload.generate,
    asOfDate: payload.as_of_date, result, savedAt: new Date().toISOString() };
  questionHistory.unshift(item); questionHistory = questionHistory.slice(0, 12); state.historyId = item.id;
  try {
    while (JSON.stringify(questionHistory).length > 1800000 && questionHistory.length > 1) questionHistory.pop();
    localStorage.setItem(HISTORY_KEY, JSON.stringify(questionHistory));
  } catch (_) { toast("Trình duyệt chưa lưu được lịch sử. Kết quả hiện tại vẫn có thể sao chép hoặc tải xuống."); }
  showHistory();
}
function newQuestion() {
  if (activeForms.has($("qa-form"))) return;
  switchTab("qa"); state.historyId = null;
  $("qa-form").reset();
  $("question").setCustomValidity("");
  $("advanced-options").hidden = true; $("advanced-toggle").setAttribute("aria-expanded", "false");
  $("qa-job").replaceChildren(); $("qa-result").replaceChildren();
  $("panel-qa").classList.remove("has-answer"); showHistory(); $("question").focus();
}
try {
  const saved = JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]");
  if (Array.isArray(saved)) questionHistory = saved.filter((row) => row && typeof row.id === "string" &&
    typeof row.question === "string" && row.question.length <= 12000 && row.result &&
    typeof row.result === "object" && typeof row.result.status === "string").slice(0, 12);
} catch (_) { /* History may be unavailable in a private or restricted browser. */ }
$("menu-toggle").addEventListener("click", () => setSidebar(!$("sidebar").classList.contains("open")));
try { setSidebarCompact(localStorage.getItem(SIDEBAR_KEY) === "true"); }
catch (_) { /* The sidebar works without stored preferences. */ }
setupSidebar();
for (const id of ["sidebar-backdrop", "close-menu"]) {
  $(id).addEventListener("click", () => { setSidebar(false); $("menu-toggle").focus(); });
}
$("new-question").addEventListener("click", newQuestion);
$("question").addEventListener("input", () => $("question").setCustomValidity(""));
$("advanced-toggle").addEventListener("click", () => {
  $("advanced-options").hidden = !$("advanced-options").hidden;
  $("advanced-toggle").setAttribute("aria-expanded", String(!$("advanced-options").hidden));
});
$("help-button").addEventListener("click", () => $("help-dialog").showModal());
$("close-help").addEventListener("click", () => $("help-dialog").close());
$("clear-history").addEventListener("click", () => $("clear-history-dialog").showModal());
$("cancel-clear-history").addEventListener("click", () => $("clear-history-dialog").close());
$("confirm-clear-history").addEventListener("click", () => {
  try { localStorage.removeItem(HISTORY_KEY); }
  catch (_) { toast("Chưa xóa được dữ liệu lưu trên trình duyệt. Hãy kiểm tra quyền lưu trữ."); return; }
  questionHistory = []; state.historyId = null; showHistory(); $("clear-history-dialog").close();
  toast("Đã xóa lịch sử tra cứu trên trình duyệt này.");
});
document.addEventListener("keydown", (event) => {
  if (document.querySelector("dialog[open]")) return;
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") { event.preventDefault(); newQuestion(); }
  if ((event.metaKey || event.ctrlKey) && event.key === "Enter" && document.activeElement === $("question")) {
    event.preventDefault(); if (!activeForms.has($("qa-form"))) $("qa-form").requestSubmit();
  }
  if (event.key === "Escape" && $("sidebar").classList.contains("open")) { setSidebar(false); $("menu-toggle").focus(); }
  if (event.key === "Tab" && $("sidebar").classList.contains("open") && !desktop.matches) {
    const focusable = [...$("sidebar").querySelectorAll("button:not(:disabled), a[href]"), $("sidebar-edge")]
      .filter((control) => control.tabIndex >= 0 && control.getClientRects().length);
    const first = focusable[0], last = focusable.at(-1);
    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  }
});
desktop.addEventListener("change", () => {
  const focused = document.activeElement;
  setSidebar(false);
  if (!desktop.matches && ($("sidebar").contains(focused) || focused === $("sidebar-edge"))) $("menu-toggle").focus({ preventScroll: true });
  else if (desktop.matches && [$("menu-toggle"), $("close-menu")].includes(focused)) {
    const compact = $("app-shell").classList.contains("sidebar-compact");
    $(compact ? "sidebar-brand-expand" : "sidebar-size-toggle").focus({ preventScroll: true });
  }
});
showHistory();

function unitLabel(row) {
  const article = row.article ?? row.article_number;
  return [article ? `Điều ${article}` : null, row.clause ? `khoản ${row.clause}` : null,
    row.point ? `điểm ${row.point}` : null].filter(Boolean).join(" · ");
}
function documentTitle(row) {
  const names = { land_law_2024: "Luật Đất đai 2024", housing_law_2023: "Luật Nhà ở 2023",
    real_estate_law_2023: "Luật Kinh doanh bất động sản 2023", civil_code_2015: "Bộ luật Dân sự 2015",
    amendment_law_43_2024: "Luật sửa đổi bốn luật năm 2024" };
  if (names[row?.document_id]) return names[row.document_id];
  if (row?.document_id === "decree_102_2024_appendix") return `Phụ lục Nghị định ${row.document_number || "102/2024"}`;
  if (row?.document_id?.startsWith("decree_")) return `Nghị định ${row.document_number || row.document_id}`;
  if (row?.document_id?.startsWith("resolution_")) return `Nghị quyết ${row.document_number || row.document_id}`;
  return row?.title || row?.document_number || "Văn bản nguồn";
}
function citationDocument(row) {
  const title = documentTitle(row);
  const code = row.document_number;
  if (!code) return title;
  const year = /^\d+\/(\d{4})\//.exec(code)?.[1];
  return [title, !title.includes(code) && `số ${code}`, year && !title.endsWith(` ${year}`) && `năm ${year}`]
    .filter(Boolean).join(" · ");
}
function sourceLinks(evidence) {
  const links = el("div", "source-links");
  const seen = new Set();
  for (const span of Array.isArray(evidence.source_spans) ? evidence.source_spans : []) {
    if (!span || typeof span !== "object") continue;
    const fileId = span.file_id;
    const page = Number(span.page ?? span.page_number);
    if (!fileId || !Number.isInteger(page) || page < 1) continue;
    const key = `${fileId}:${page}`;
    if (seen.has(key)) continue;
    seen.add(key);
    const link = el("a", "source-link"); link.append(icon("open"), document.createTextNode(`Mở trang ${page}`));
    link.href = `/api/v1/sources/${encodeURIComponent(String(fileId))}#page=${page}`;
    link.target = "_blank"; link.rel = "noopener noreferrer";
    const file = (Array.isArray(evidence.source_files) ? evidence.source_files : []).find((row) => row && row.file_id === fileId);
    const title = file?.original_filename || file?.raw_relative_path?.split("/").pop();
    if (title) link.title = `${title} · trang ${page}`;
    links.append(link);
  }
  return links;
}
function metadata(evidence) {
  const row = el("div", "metadata-row");
  if (evidence.quality_status === "accepted") row.append(el("span", "badge teal", "Đã duyệt chữ và ranh giới"));
  const verified = evidence.article_legal_status === "verified_in_force";
  row.append(el("span", `badge ${verified ? "teal" : "review"}`, verified ? "Hiệu lực đã xác minh trong dữ liệu" : "Hiệu lực cần xác minh"));
  return row;
}
function sourceCard(evidence) {
  const details = el("details", "source-card");
  const summary = el("summary", "source-summary");
  if (evidence.citation_id) summary.append(el("span", "source-label", `[${evidence.citation_id}]`));
  summary.append(el("span", "source-title", citationDocument(evidence)));
  const unit = unitLabel(evidence);
  if (unit) summary.append(el("span", "source-unit", unit));
  const body = el("div", "source-body");
  body.append(el("pre", "source-text", evidence.text || "Chưa có nội dung đoạn nguồn."));
  body.append(sourceLinks(evidence), metadata(evidence));
  details.append(summary, body); return details;
}
function inlineContent(parent, text, sourceCards) {
  for (const token of String(text).split(/(\*\*[^*\n]+\*\*|\[S\d+\])/g)) {
    if (/^\*\*.+\*\*$/.test(token)) { parent.append(el("strong", "", token.slice(2, -2))); continue; }
    const code = /^\[(S\d+)\]$/.exec(token)?.[1];
    const card = sourceCards.get(code);
    if (card) {
      const button = el("button", "citation-button", token); button.type = "button";
      button.setAttribute("aria-label", `Mở căn cứ ${code} · ${card.querySelector(".source-title").textContent}`);
      button.addEventListener("click", () => {
        const sourceGroup = card.closest(".source-disclosure");
        if (sourceGroup) sourceGroup.open = true;
        card.open = true;
        card.classList.add("highlighted"); card.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "center" });
        card.focus({ preventScroll: true }); setTimeout(() => card.classList.remove("highlighted"), 2500);
      }); parent.append(button);
    } else parent.append(document.createTextNode(token));
  }
}
function answerContent(text, sourceCards) {
  const content = el("div", "answer-content"); let paragraph = null, list = null;
  for (const line of String(text).split("\n")) {
    if (!line.trim()) { paragraph = null; list = null; continue; }
    const heading = /^#{1,4}\s+(.+)$/.exec(line) || /^\*\*(.+?)\*\*:?\s*$/.exec(line);
    const item = /^\s*(?:([-*•])\s+|(\d+)[.)]\s+)(.+)$/.exec(line);
    if (heading) { const node = el("h3"); inlineContent(node, heading[1], sourceCards); content.append(node); paragraph = null; list = null; }
    else if (item) {
      const kind = item[2] ? "OL" : "UL";
      if (!list || list.tagName !== kind) { list = el(kind.toLowerCase()); if (item[2]) list.start = Number(item[2]); content.append(list); }
      const node = el("li"); inlineContent(node, item[3], sourceCards); list.append(node); paragraph = null;
    } else {
      list = null;
      if (!paragraph) { paragraph = el("p"); content.append(paragraph); }
      else paragraph.append(el("br"));
      inlineContent(paragraph, line, sourceCards);
    }
  }
  return content;
}
function resultText(result) {
  if (result.status === "literal") return result.answer;
  const lines = [result.question || "Kết quả tra cứu pháp luật", ""];
  if (result.safe_reply) lines.push(result.safe_reply, "");
  if (result.scope_notice) lines.push("Phạm vi giả định: " + result.scope_notice, "");
  if (result.status === "needs_human_review") lines.push(result.review_draft || "", "");
  const followUps = result.case_analysis?.follow_up_questions;
  if (result.status === "needs_human_review" && Array.isArray(followUps) && followUps.length) {
    lines.push("Thông tin cần làm rõ", ...followUps.map((text, index) => `${index + 1}. ${text}`), "");
  }
  if (result.status === "partial_review") {
    lines.push("KẾT QUẢ CHƯA ĐẦY ĐỦ", "");
    for (const part of Array.isArray(result.review_parts) ? result.review_parts : []) if (part && typeof part.text === "string") lines.push(part.text, "");
  }
  lines.push("Nguồn tham khảo:");
  for (const source of Array.isArray(result.evidence) ? result.evidence : []) {
    if (!source) continue;
    const reference = [citationDocument(source), unitLabel(source)].filter(Boolean).join(" · ");
    lines.push(`[${source.citation_id || "Nguồn"}] ${reference}`, source.text || "");
    for (const span of Array.isArray(source.source_spans) ? source.source_spans : []) if (span) lines.push(`${span.source_file || "Tệp gốc"} · trang ${span.page}`);
    lines.push("");
  }
  return lines.join("\n").trimEnd();
}
function resultActions(result) {
  const actions = el("div", "answer-actions");
  const copy = el("button"); copy.type = "button"; copy.append(icon("copy"), document.createTextNode("Sao chép"));
  copy.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(resultText(result)); toast("Đã sao chép câu trả lời cùng nguồn tham khảo."); }
    catch (_) { toast("Chưa sao chép được. Bạn có thể chọn Tải bản lưu."); }
  });
  const download = el("button"); download.type = "button"; download.append(icon("download"), document.createTextNode("Tải bản lưu"));
  download.addEventListener("click", () => {
    const url = URL.createObjectURL(new Blob(["\uFEFF" + resultText(result)], { type: "text/plain;charset=utf-8" }));
    const link = el("a"); link.href = url; link.download = "dia-luat-tra-cuu.txt"; document.body.append(link); link.click(); link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }); actions.append(copy, download); return actions;
}
function renderSources(result, conversation, expand) {
  const evidence = (Array.isArray(result.evidence) ? result.evidence : []).filter((row) => row && typeof row === "object");
  const sourceCards = new Map();
  const sources = conversation ? el("details", "source-disclosure") : el("section", "source-section");
  const sourceTitle = el(conversation ? "summary" : "h3");
  if (!conversation) sourceTitle.append(icon("book"));
  sourceTitle.append(document.createTextNode(`Trích nguồn · ${number.format(evidence.length)} căn cứ`));
  if (conversation && evidence.length) {
    const documents = el("span", "source-documents");
    for (const name of new Set(evidence.map(citationDocument))) documents.append(el("span", "", name));
    sourceTitle.append(documents);
  }
  sources.append(sourceTitle);
  const sourceList = el("div", "source-list");
  for (const row of evidence) {
    const card = sourceCard(row); card.tabIndex = -1;
    if (typeof row.citation_id === "string") sourceCards.set(row.citation_id, card);
    sourceList.append(card);
  } sources.append(sourceList);
  if (conversation && expand && evidence.length) {
    sources.open = true;
    const groups = Object.values(result.groups || {});
    if (groups.length === 1 && groups[0].direct?.length === 1) {
      const direct = sourceCards.get(groups[0].direct[0]);
      if (direct) direct.open = true;
    }
  }
  return { evidence, sourceCards, sources };
}
function renderResult(result, container, options = {}) {
  if (!options.conversation) container.replaceChildren();
  const block = el("section", "result-block");
  const question = options.question || result.question;
  if (question && options.conversation) block.append(el("p", "result-question", question));
  if (!options.embedded) {
    const heading = el("div", "result-heading");
    heading.append(el("h2", "", options.conversation ? "Địa Luật" : "Kết quả tra cứu"));
    if (result.status !== "needs_human_review") heading.append(badge(
      result.reason === "kimi_http_429" && result.model === "gemini-helium" ? "gemini_quota" :
      ["error", "fallback", "partial"].includes(result.kimi_status) ||
      (result.status === "retrieval_only" && result.kimi_status === "blocked") ? result.kimi_status : result.status));
    block.append(heading);
  }
  if (result.scope_notice) block.append(el("p", "partial-note", `Phạm vi giả định: ${result.scope_notice}`));
  if (question && !options.conversation && !options.embedded) block.append(el("p", "result-question", question));
  const { evidence, sourceCards, sources } = renderSources(
    result, options.conversation, ["error", "cancelled"].includes(result.kimi_status));
  const layout = el("div", "answer-layout"); const main = el("div", "answer-main");
  if (!evidence.length) layout.classList.add("no-sources");
  if (result.status === "literal" && typeof result.answer === "string") {
    const answer = el("div", "answer-card");
    const clause = evidence.find((row) => result.literal_citation_id && row.citation_id === result.literal_citation_id);
    if (clause) {
      answer.append(el("div", "verbatim-source", clause.text),
        el("p", "source-unit", `${citationDocument(clause)} · ${unitLabel(clause)}`), sourceLinks(clause));
    } else {
      answer.append(el("div", "verbatim-source", result.answer));
    }
    answer.append(resultActions(result));
    main.append(answer);
  } else if (result.status === "needs_human_review" && typeof result.review_draft === "string") {
    const answer = el("div", "answer-card"); answer.append(answerContent(result.review_draft, sourceCards));
    const questions = result.case_analysis?.follow_up_questions;
    if (Array.isArray(questions) && questions.length) {
      const followUp = el("section", "case-follow-up");
      followUp.append(el("h3", "", "Thông tin cần làm rõ"));
      const list = el("ol");
      questions.forEach((text) => list.append(el("li", "", text)));
      followUp.append(list);
      if (!options.embedded) {
        const button = el("button", "text-button", "Bổ sung thông tin"); button.type = "button";
        button.addEventListener("click", () => {
          if (activeForms.has($("qa-form"))) return;
          $("question").value = `${result.question || question}\n\nThông tin bổ sung: `;
          $("question").setCustomValidity("");
          $("question").focus();
          $("question").setSelectionRange($("question").value.length, $("question").value.length);
        });
        followUp.append(button);
      }
      answer.append(followUp);
    }
    answer.append(resultActions(result)); main.append(answer);
  } else {
    const text = result.safe_reply || reasons[result.reason] || (result.status === "temporal_verification_required"
      ? "Chưa đủ bằng chứng về hiệu lực tại thời điểm được hỏi. Hãy đối chiếu thêm văn bản sửa đổi, thay thế."
      : result.status === "needs_clarification" ? "Hãy bổ sung tên hoặc số văn bản và phạm vi điều khoản cần hỏi."
        : result.status === "insufficient_evidence" ? "Các đoạn tìm thấy chưa đủ để đưa ra câu trả lời có căn cứ."
          : evidence.length ? "Mở căn cứ để đối chiếu nội dung." : "Chưa có căn cứ để hiển thị.");
    main.append(el("p", "result-message", text));
    if (result.reason === "kimi_http_429" && result.model === "gemini-helium") {
      const quotaLink = el("a", "text-button", "Kiểm tra hạn mức Gemini trong AI Studio");
      quotaLink.href = "https://aistudio.google.com/rate-limit";
      quotaLink.target = "_blank"; quotaLink.rel = "noopener noreferrer";
      main.append(quotaLink);
      const quota = result.rate_limit;
      if (quota?.provider_retry_after_seconds && Number.isFinite(quota.retry_at)) {
        const suggested = new Date(quota.retry_at * 1000);
        if (Number.isFinite(suggested.getTime())) {
          const when = new Intl.DateTimeFormat("vi-VN", {dateStyle: "short", timeStyle: "medium"}).format(suggested);
          main.append(el("p", "partial-note", `Thời điểm Google đề nghị thử lại: ${when} (giờ trên thiết bị).`));
        }
      }
    }
  }
  if (["partial_review", "partial"].includes(result.status)) main.append(el("p", "partial-note", "Kết quả chưa đầy đủ. Các phần dưới đây chỉ phản ánh căn cứ đã tìm được; chưa kết luận cho toàn bộ câu hỏi."));
  for (const [index, part] of (result.status === "partial_review" && Array.isArray(result.review_parts) ? result.review_parts : []).entries()) {
    if (!part || typeof part.text !== "string") continue;
    const section = el("div", "answer-card partial-answer");
    section.append(el("h3", "", `Phần ${index + 1} · chưa đầy đủ`), answerContent(part.text, sourceCards)); main.append(section);
  }
  if (result.coverage_warning) main.append(el("p", "partial-note", result.coverage_warning === "article_intro_only"
    ? "Nguồn mới phản ánh tiêu đề điều. Cần đọc các khoản trước khi kết luận nội dung."
    : "Chưa xác nhận câu trả lời bao quát đầy đủ mọi phần được yêu cầu."));
  const timings = el("div", "timings"); const elapsed = result.elapsed_seconds || {};
  for (const [key, label] of [["total", "Tổng thời gian"], [typeof elapsed.generation_request_total === "number" ? "generation_request_total" : "generation", "Soạn trả lời"], ["retrieval", "Tìm nguồn"]]) {
    const text = seconds(elapsed[key]); if (text) timings.append(el("span", "", `${label}: ${text}`));
  }
  if (options.conversation && evidence.length) main.append(sources);
  if (timings.childElementCount) main.append(timings);
  layout.append(main);
  if (!options.conversation && evidence.length) layout.append(sources);
  block.append(layout);
  container.append(block);
}

function jobView(container, jobPath, canStop) {
  const card = el("div", "job-card");
  const title = el("div", "job-title");
  const label = el("span", "", "Đang chờ xử lý");
  const stop = el("button", "button secondary job-stop", "Dừng soạn");
  stop.type = "button";
  stop.hidden = true;
  stop.addEventListener("click", async () => {
    stop.disabled = true;
    stop.textContent = "Đang dừng…";
    try {
      await api(jobPath + "/cancel", { method: "POST", body: "{}" });
    } catch (_) {
      stop.disabled = false;
      stop.textContent = "Thử dừng lại";
      toast("Chưa gửi được yêu cầu dừng. Hãy thử lại.");
    }
  });
  title.append(el("span", "spinner"), label, stop);
  const meta = el("p", "job-meta", "Đang chờ xử lý"); meta.setAttribute("aria-hidden", "true");
  const progress = el("ul", "job-progress");
  const network = el("p", "job-network"); network.hidden = true;
  card.append(title, meta, progress, network); container.replaceChildren(card);
  const started = performance.now();
  let hasPreview = false;
  return { get hasPreview() { return hasPreview; }, update(job) {
    const queued = job.state === "queued";
    const waiting = queued && performance.now() - started >= 1000;
    stop.hidden = !canStop || !(job.cancellable || waiting);
    if (!stop.disabled) stop.textContent = queued ? "Dừng chờ" : "Dừng soạn";
    if (!hasPreview && job.preview?.evidence?.length) {
      container.append(renderSources(job.preview, true, true).sources);
      hasPreview = true;
    }
    const lines = Array.isArray(job.progress) ? job.progress : [];
    const status = queued ? "Đang chờ đến lượt xử lý"
      : hasPreview ? lines.at(-1) || "Đã tìm thấy căn cứ" : "Đang xử lý";
    if (label.textContent !== status) label.textContent = status;
    meta.textContent = `Đã chờ ${Math.floor((performance.now() - started) / 1000)} giây`;
    const recent = hasPreview ? [] : lines.slice(-3).map((line) => typeof line === "string" ? line : line?.message || "Đang xử lý");
    progress.hidden = !recent.length;
    if (progress.textContent !== recent.join("")) progress.replaceChildren(...recent.map((line) => el("li", "", line)));
    network.hidden = true;
  }, reconnect() {
    network.textContent = "Tạm mất kết nối. Vẫn giữ tác vụ và đang thử kết nối lại…"; network.hidden = false;
  } };
}
async function submitJob(form, path, payload, jobContainer, resultContainer, renderer) {
  if (activeForms.has(form)) return;
  const started = performance.now();
  activeForms.add(form);
  const submit = form.querySelector('button[type="submit"]');
  const initialChildren = [...submit.childNodes];
  submit.disabled = true;
  const waitLabel = form.id === "qa-form" ? el("span", "sr-only", "Đang xử lý…") : document.createTextNode("Đang xử lý…");
  submit.replaceChildren(el("span", "spinner"), waitLabel);
  form.setAttribute("aria-busy", "true");
  jobContainer.replaceChildren();
  let jobPath;
  const stopOnLeave = () => {
    fetch(jobPath + "/cancel", { method: "POST", body: "{}", keepalive: true,
      headers: { "Content-Type": "application/json" } }).catch(() => {});
  };
  try {
    const submitted = await api(path, { method: "POST", body: JSON.stringify(payload) });
    if (typeof submitted.job_id !== "string") { const error = new Error(); error.code = "invalid_job_response"; throw error; }
    jobPath = `/api/v1/jobs/${encodeURIComponent(submitted.job_id)}`;
    const canStop = form.id === "qa-form" && payload.generate;
    if (canStop) window.addEventListener("pagehide", stopOnLeave);
    const view = jobView(jobContainer, jobPath, canStop);
    view.update(submitted);
    let delay = 60;
    while (true) {
      await pause(delay);
      delay = Math.min(1000, delay * 2);
      let job;
      try { job = await api(jobPath + (view.hasPreview ? "?preview=0" : "")); }
      catch (error) {
        if (!error.status || error.status >= 500) { view.reconnect(); continue; }
        throw error;
      }
      if (job.state === "cancelled") {
        jobContainer.replaceChildren();
        toast("Đã dừng chờ.");
        return null;
      }
      if (job.state === "done") {
        const result = job.result || {};
        if (["kimi_http_401", "kimi_http_429"].includes(result.reason)
            || ["pass", "partial"].includes(result.kimi_status)) loadHealth();
        renderer(result, resultContainer);
        jobContainer.replaceChildren();
        if (result.timing && ["pass", "partial", "literal"].includes(result.kimi_status)) {
          result.timing.display_ms = Math.round(performance.now() - started);
        }
        return result;
      }
      if (job.state === "failed") {
        const error = new Error(); error.code = typeof job.error === "string" ? job.error : job.error?.code || "internal_error"; throw error;
      }
      if (!["queued", "running"].includes(job.state)) { const error = new Error(); error.code = "invalid_job_state"; throw error; }
      view.update(job);
    }
  } catch (error) { message(jobContainer, errorText(error), "error-message"); }
  finally {
    window.removeEventListener("pagehide", stopOnLeave);
    activeForms.delete(form); submit.disabled = false; submit.replaceChildren(...initialChildren); form.setAttribute("aria-busy", "false");
  }
}

function switchTab(name, updateHash = true) {
  for (const picker of Object.values(pickers)) picker.close();
  const closeMobileMenu = !desktop.matches && $("sidebar").classList.contains("open");
  const names = ["qa", "corpus", "contract", "benchmark"];
  if (!names.includes(name)) name = "qa";
  for (const tab of document.querySelectorAll("[data-tab]")) {
    const selected = tab.dataset.tab === name;
    tab.classList.toggle("active", selected); tab.setAttribute("aria-selected", String(selected)); tab.tabIndex = selected ? 0 : -1;
    $(`panel-${tab.dataset.tab}`).hidden = !selected;
  }
  if (updateHash) history.replaceState(null, "", `#${name === "qa" ? "hoi-dap" : name}`);
  $("section-title").textContent = { qa: "Hỏi đáp pháp luật", corpus: "Kho văn bản", contract: "Đối chiếu hợp đồng", benchmark: "Kết quả đánh giá" }[name];
  setSidebar(false);
  if (closeMobileMenu) $("main-content").focus({ preventScroll: true });
  if (name === "corpus" && !state.corpusLoaded) { state.corpusLoaded = true; loadChunks(1); }
  if (name === "benchmark" && !state.benchmarkLoaded) { state.benchmarkLoaded = true; loadBenchmarkRuns(); }
}
for (const tab of document.querySelectorAll("[data-tab]")) {
  tab.addEventListener("click", () => switchTab(tab.dataset.tab));
  tab.addEventListener("keydown", (event) => {
    const tabs = [...document.querySelectorAll("[data-tab]")]; let next = tabs.indexOf(tab);
    if (["ArrowRight", "ArrowDown"].includes(event.key)) next = (next + 1) % tabs.length;
    else if (["ArrowLeft", "ArrowUp"].includes(event.key)) next = (next - 1 + tabs.length) % tabs.length;
    else if (event.key === "Home") next = 0;
    else if (event.key === "End") next = tabs.length - 1;
    else return;
    event.preventDefault(); switchTab(tabs[next].dataset.tab);
    if (!$("sidebar").inert) tabs[next].focus();
  });
}
window.addEventListener("hashchange", () => {
  if (location.hash !== "#main-content") switchTab(location.hash.slice(1), false);
});
for (const button of document.querySelectorAll("[data-question]")) {
  button.addEventListener("click", () => {
    $("question").value = button.dataset.question;
    $("question").setCustomValidity("");
    $("question").focus({ preventScroll: true });
    const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
    $("qa-form").scrollIntoView({ behavior: reduceMotion ? "instant" : "smooth", block: "nearest" });
  });
}
$("qa-form").addEventListener("submit", async (event) => {
  event.preventDefault(); const question = $("question").value.trim();
  if (question.length < 5) { $("question").setCustomValidity("Hãy nhập câu hỏi có ít nhất 5 ký tự."); $("question").reportValidity(); return; }
  if (activeForms.has($("qa-form"))) return;
  const payload = { question, generate: $("qa-generate").checked, as_of_date: $("as-of-date").value || null };
  setQAWorking(true); $("panel-qa").classList.add("has-answer");
  const pendingQuestion = $("qa-pending-question");
  pendingQuestion.textContent = question;
  pendingQuestion.hidden = false;
  pendingQuestion.scrollIntoView({ block: "nearest" });
  try {
    const result = await submitJob($("qa-form"), "/api/v1/qa", payload, $("qa-job"), $("qa-result"),
      (response, container) => renderResult(response, container, { conversation: true, question }));
    if (result) {
      $("question").value = "";
      rememberQuestion(question, payload, result);
    }
  } finally {
    pendingQuestion.hidden = true;
    pendingQuestion.textContent = "";
    setQAWorking(false);
  }
});
$("contract-form").addEventListener("submit", (event) => {
  event.preventDefault(); const text = $("contract-text").value.trim(); if (!text) return;
  if (activeForms.has($("contract-form"))) return;
  $("contract-result").replaceChildren();
  submitJob(event.currentTarget, "/api/v1/audit-contract", { contract_text: text, title: $("contract-title").value.trim(), generate: $("contract-generate").checked },
    $("contract-job"), $("contract-result"), renderContract);
});
function renderContract(result, container) {
  container.replaceChildren();
  const findings = Array.isArray(result.findings) ? result.findings : [];
  const header = el("div", "result-heading");
  header.append(el("h2", "", `${number.format(findings.length)} điều khoản cần đọc lại`), el("span", "badge review", "Chờ duyệt nội dung"));
  container.append(header);
  container.append(el("p", "result-message", "Các nguồn dưới đây hỗ trợ việc đối chiếu. Chưa có kết luận hợp đồng hợp pháp, an toàn hoặc đầy đủ."));
  if (!findings.length) { container.append(el("p", "empty-state", "Chưa có điều khoản được tách để đối chiếu.")); return; }
  findings.forEach((finding, index) => {
    const card = el("section", "finding-card");
    card.append(el("h3", "", finding.clause_id ? `Điều khoản ${finding.clause_id}` : `Điều khoản ${index + 1}`));
    card.append(el("pre", "original-clause", finding.original_text || ""));
    const answer = el("div"); renderResult(finding.result || {}, answer); card.append(answer); container.append(card);
  });
}

async function loadHealth() {
  try {
    const health = await api("/api/v1/health");
    $("connection-state").classList.remove("offline"); $("connection-label").textContent = "Đã kết nối dữ liệu";
    if (["kimi", "gemini"].includes(health.generation_provider)) {
      const gemini = health.generation_provider === "gemini";
      const provider = gemini ? "Google" : health.provider.provider === "nvidia" ? "NVIDIA" : "Moonshot";
      const status = health.rate_limit?.cooldown_active
        ? health.rate_limit.scope === "day" ? "Hết hạn mức ngày" : "API đang giới hạn hạn mức"
        : health.provider.connection === "missing_key" ? "Chưa có khóa API"
        : health.provider.connection === "invalid_key" ? "Khóa API bị từ chối (401)"
        : health.provider.connection === "not_checked" ? "Chưa xác thực khóa API"
        : !health.dense_ready ? "Tìm kiếm ngữ nghĩa chưa sẵn sàng"
        : health.public_qa ? "Chỉ hỏi thông tin công khai" : "Chỉ gửi câu đã duyệt";
      const name = gemini ? "Gemini Helium" : "Kimi";
      const mode = health.agentic ? `${name} Agent` : name;
      $("connection-label").textContent = `${mode} · ${provider} · ${status}`;
      $("kimi-provider").textContent = provider;
    } else if (health.generation_provider === "local") {
      $("connection-label").textContent = "Qwen3.5-4B · Chạy trên máy";
      $("kimi-provider").textContent = "máy hiện tại";
    }
  } catch (_) {
    $("connection-state").classList.add("offline"); $("connection-label").textContent = "Chưa kết nối máy chủ";
  }
}
async function loadDocuments() {
  try {
    const payload = await api("/api/v1/documents");
    state.documents = Array.isArray(payload.documents) ? payload.documents : [];
    $("nav-documents").textContent = number.format(state.documents.length);
    pickers["document-filter"].setOptions([
      { value: "", label: "Tất cả văn bản" },
      ...state.documents.map((row) => ({ value: row.document_id, label: documentTitle(row) }))
    ]);
    const featured = ["land_law_2024", "housing_law_2023", "real_estate_law_2023"];
    for (const id of featured) {
      const row = state.documents.find((item) => item.document_id === id); if (!row) continue;
      const button = el("button", "document-tile"); button.type = "button"; button.dataset.document = id;
      button.setAttribute("aria-pressed", String(state.chunkFilters.document_id === id));
      button.append(el("strong", "", documentTitle(row)));
      button.addEventListener("click", () => {
        $("corpus-form").reset();
        $("document-filter").value = id;
        pickers["document-filter"].sync();
        loadChunks(1, getChunkFilters());
      });
      $("document-shelf").append(button);
    }
    $("corpus-shortcuts").hidden = !$("document-shelf").childElementCount;
  } catch (error) { message($("corpus-message"), errorText(error), "error-message"); }
}
function getChunkFilters() {
  return { document_id: $("document-filter").value, article: $("article-filter").value.trim(),
    clause: $("clause-filter").value.trim(), q: $("chunk-query").value.trim() };
}
function chunkResult(chunk, open) {
  const result = el("details", "chunk-card");
  result.open = open;
  const summary = el("summary");
  const title = el("span", "chunk-heading");
  const reference = unitLabel(chunk) || "Đoạn văn bản";
  title.append(el("span", "chunk-reference", chunk.chunk_type === "article_intro" ? `${reference} · Tiêu đề điều` : reference));
  if (chunk.article_title) title.append(el("span", "chunk-subject", chunk.article_title));
  title.append(el("span", "chunk-document", citationDocument(chunk)));
  summary.append(title);
  const body = el("div", "chunk-body");
  body.append(el("pre", "source-text", chunk.text || ""), sourceLinks(chunk), metadata(chunk));
  result.append(summary, body);
  return result;
}
async function loadChunks(page = 1, filters = state.chunkFilters) {
  const requestId = ++state.chunkRequest;
  $("corpus-submit").disabled = true; $("page-previous").disabled = true; $("page-next").disabled = true;
  $("chunk-count").textContent = "Đang đọc các đoạn luật…"; $("corpus-message").replaceChildren();
  $("chunk-list").replaceChildren(); $("chunk-list").setAttribute("aria-busy", "true"); $("pagination").hidden = true;
  $("corpus-scope").hidden = true;
  const params = new URLSearchParams({ page: String(page), page_size: "20" });
  for (const [key, value] of Object.entries(filters)) if (value) params.set(key, value);
  try {
    const data = await api(`/api/v1/chunks?${params}`); if (requestId !== state.chunkRequest) return;
    const chunks = Array.isArray(data.chunks) ? data.chunks : [];
    const total = typeof data.total === "number" ? data.total : chunks.length;
    state.chunkFilters = filters; state.chunkPage = data.page || page; state.chunkPages = Math.max(1, Math.ceil(total / (data.page_size || 20)));
    $("chunk-count").textContent = `${number.format(total)} đoạn phù hợp`;
    const selectedDocument = state.documents.find((row) => row.document_id === filters.document_id);
    const scope = [selectedDocument && documentTitle(selectedDocument), unitLabel(filters), filters.q && `“${filters.q}”`].filter(Boolean);
    $("corpus-scope").textContent = scope.join(" · ");
    $("corpus-scope").hidden = !scope.length;
    $("chunk-list").replaceChildren(...chunks.map((chunk) => chunkResult(chunk, total === 1)));
    if (!chunks.length) message($("chunk-list"), "Chưa có đoạn luật khớp bộ lọc. Hãy thử bỏ bớt Điều/Khoản hoặc dùng cụm từ ngắn hơn.");
    $("pagination").hidden = total === 0;
    $("page-label").textContent = `Trang ${state.chunkPage} / ${state.chunkPages}`;
    for (const button of $("document-shelf").querySelectorAll("[data-document]")) {
      button.setAttribute("aria-pressed", String(button.dataset.document === filters.document_id));
    }
    return true;
  } catch (error) { if (requestId === state.chunkRequest) { $("chunk-count").textContent = "Chưa đọc được kết quả."; message($("corpus-message"), errorText(error), "error-message"); } }
  finally {
    if (requestId === state.chunkRequest) {
      $("chunk-list").setAttribute("aria-busy", "false");
      $("corpus-submit").disabled = false; $("page-previous").disabled = state.chunkPage <= 1; $("page-next").disabled = state.chunkPage >= state.chunkPages;
    }
  }
}
$("corpus-form").addEventListener("submit", (event) => { event.preventDefault(); loadChunks(1, getChunkFilters()); });
$("clear-filters").addEventListener("click", () => { $("corpus-form").reset(); $("document-filter").value = ""; pickers["document-filter"].sync(); loadChunks(1, getChunkFilters()); });
async function changeChunkPage(page) {
  if (await loadChunks(page) && !$("panel-corpus").hidden) $("corpus-results-title").focus();
}
$("page-previous").addEventListener("click", () => changeChunkPage(state.chunkPage - 1));
$("page-next").addEventListener("click", () => changeChunkPage(state.chunkPage + 1));

async function loadBenchmarkRuns() {
  try {
    const payload = await api("/api/v1/benchmarks"); const runs = Array.isArray(payload.runs) ? payload.runs : [];
    if (!runs.length) {
      $("benchmark-run-display").textContent = "Chưa có lần chạy đã lưu";
      message($("benchmark-message"), "Chưa có kết quả benchmark được công bố trong ứng dụng."); return;
    }
    runs.sort((a, b) => b.run_id.localeCompare(a.run_id));
    $("benchmark-run").value = runs[0].run_id;
    pickers["benchmark-run"].setOptions(runs.map((run) => {
      const match = /_(\d{4})(\d{2})(\d{2})(?:_(.*))?$/.exec(run.run_id);
      const label = match ? `${match[3]}/${match[2]}/${match[1]} · ${match[4]?.replaceAll("_", " ") || "Kết quả đã lưu"}` : run.title || run.run_id;
      return { value: run.run_id, label };
    }));
    await loadBenchmark(runs[0].run_id);
  } catch (error) { message($("benchmark-message"), errorText(error), "error-message"); }
}
async function loadBenchmark(runId) {
  if (!runId) return;
  const requestId = ++state.benchmarkRequest;
  message($("benchmark-message"), "Đang đọc lần chạy đã lưu…");
  state.benchmarkAnswers = []; pickers["benchmark-status"].disabled = true;
  $("benchmark-summary").replaceChildren(); $("benchmark-answers").replaceChildren(); $("benchmark-report").hidden = true;
  try {
    const data = await api(`/api/v1/benchmarks/${encodeURIComponent(runId)}`); if (requestId !== state.benchmarkRequest) return;
    const answers = Array.isArray(data.answers) ? data.answers : [];
    state.benchmarkAnswers = answers;
    $("benchmark-message").replaceChildren();
    $("benchmark-report-text").textContent = typeof data.report === "string" ? data.report : "Chưa có báo cáo văn bản.";
    $("benchmark-report").hidden = false;
    const counts = [
      [answers.length, "Tổng số câu"],
      [answers.filter((row) => row.status === "needs_human_review").length, "Đã soạn câu trả lời"],
      [answers.filter((row) => ["retrieval_only", "partial", "partial_review"].includes(row.status)).length, "Chỉ tra cứu hoặc trả lời một phần"],
      [answers.filter((row) => ["insufficient_evidence", "needs_clarification", "temporal_verification_required"].includes(row.status)).length, "Cần thêm căn cứ hoặc xác minh"]
    ];
    for (const [count, label] of counts) {
      const metric = el("li", "summary-metric");
      metric.append(el("strong", "", number.format(count)), el("span", "", label));
      $("benchmark-summary").append(metric);
    }
    $("benchmark-status").value = "";
    pickers["benchmark-status"].setOptions([
      { value: "", label: "Tất cả" },
      ...[...new Set(answers.map((row) => row.status))].filter(Boolean).map((status) =>
        ({ value: status, label: statuses[status]?.[0] || status }))
    ]);
    renderBenchmarkAnswers();
  } catch (error) { if (requestId === state.benchmarkRequest) message($("benchmark-message"), errorText(error), "error-message"); }
  finally { if (requestId === state.benchmarkRequest) pickers["benchmark-status"].disabled = false; }
}
function renderBenchmarkAnswers() {
  const selected = $("benchmark-status").value;
  const answers = state.benchmarkAnswers.filter((row) => !selected || row.status === selected);
  $("benchmark-list-title").textContent = `${number.format(answers.length)} kết quả từng câu`;
  const cards = answers.map((row) => {
    const details = el("details", "benchmark-answer"); const summary = el("summary");
    summary.append(el("span", "question-text", row.question || "Câu hỏi"), badge(row.status));
    const body = el("div", "benchmark-detail");
    const result = el("div");
    if (row.question_id) body.append(el("p", "question-number", row.question_id));
    body.append(result);
    details.append(summary, body);
    details.addEventListener("toggle", () => { if (details.open && !result.childElementCount) renderResult(row, result, { embedded: true }); });
    return details;
  });
  $("benchmark-answers").replaceChildren(...cards);
  if (!cards.length) message($("benchmark-answers"), "Chưa có câu hỏi khớp trạng thái đã chọn.");
}
$("benchmark-run").addEventListener("change", (event) => loadBenchmark(event.target.value));
$("benchmark-status").addEventListener("change", renderBenchmarkAnswers);

switchTab(location.hash.slice(1) === "hoi-dap" ? "qa" : location.hash.slice(1), false);
loadHealth();
loadDocuments();
