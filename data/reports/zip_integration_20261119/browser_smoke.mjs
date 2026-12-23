import { readFile, writeFile } from 'node:fs/promises';
const out = 'data/reports/zip_integration_20261119/';
const port = (await readFile('/tmp/legal-rag-web-review-20261119/DevToolsActivePort', 'utf8')).split('\n')[0];
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const socket = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl);
await new Promise((resolve, reject) => { socket.addEventListener('open', resolve, { once: true }); socket.addEventListener('error', reject, { once: true }); });
let sequence = 0;
const pending = new Map();
const exceptions = [];
socket.addEventListener('message', event => {
  const msg = JSON.parse(event.data);
  if (msg.method === 'Runtime.exceptionThrown') exceptions.push(msg.params.exceptionDetails.text);
  if (pending.has(msg.id)) { const { resolve, reject, timer } = pending.get(msg.id); clearTimeout(timer); pending.delete(msg.id); msg.error ? reject(new Error(JSON.stringify(msg.error))) : resolve(msg.result); }
});
function call(method, params = {}) { return new Promise((resolve, reject) => { const id = ++sequence; const timer = setTimeout(() => reject(new Error(`CDP timeout ${method}`)), 200000); pending.set(id, { resolve, reject, timer }); socket.send(JSON.stringify({ id, method, params })); }); }
async function evaluate(expression) { const reply = await call('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (reply.exceptionDetails) throw new Error(reply.exceptionDetails.exception?.description || reply.exceptionDetails.text); return reply.result.value; }
async function until(expression) { return evaluate(`(async () => { const start = Date.now(); while (Date.now() - start < 180000) { if (${expression}) return true; await new Promise(r => setTimeout(r, 150)); } throw new Error('DOM wait timed out'); })()`); }
function assert(condition, message) { if (!condition) throw new Error(message); }
async function screenshot(name) { const image = await call('Page.captureScreenshot', { format: 'png' }); await writeFile(out + name, Buffer.from(image.data, 'base64')); }
await call('Page.enable'); await call('Runtime.enable');
await call('Emulation.setDeviceMetricsOverride', { width: 1440, height: 1040, deviceScaleFactor: 1, mobile: false });
await call('Page.navigate', { url: 'http://127.0.0.1:8765/' });
await until(`document.getElementById('stat-chunks')?.textContent.includes('6.405')`);
assert(await evaluate(`document.getElementById('provider-mode').textContent.includes('chưa kiểm tra')`), 'Model metadata must not claim verified connection');
await until(`document.getElementById('stat-documents')?.textContent === '13'`);
await screenshot('web_desktop.png');
await evaluate(`document.getElementById('tab-corpus').click()`);
await until(`document.querySelectorAll('#chunk-list .chunk-card').length === 20`);
await evaluate(`document.getElementById('document-filter').value = 'land_law_2024'; document.getElementById('article-filter').value = '45'; document.getElementById('corpus-form').requestSubmit()`);
await until(`document.querySelectorAll('#chunk-list .chunk-card').length === 9`);
assert(await evaluate(`document.querySelector('#chunk-list .source-link').href.includes('/api/v1/sources/')`), 'PDF source link absent');
await screenshot('web_corpus.png');
await evaluate(`document.getElementById('tab-benchmark').click()`);
await until(`document.querySelectorAll('#benchmark-answers .benchmark-answer').length === 50`);
await evaluate(`document.querySelector('#benchmark-answers .benchmark-answer').open = true`);
await until(`document.querySelector('#benchmark-answers .benchmark-detail .result-block')`);
assert(await evaluate(`document.getElementById('benchmark-report-text').textContent.includes('10/11/2026')`), 'Historical report missing');
await evaluate(`document.getElementById('tab-qa').click(); document.getElementById('qa-generate').checked = false; document.getElementById('question').value = 'Giải thích toàn bộ Điều 45 Luật Đất đai 31/2024/QH15.'; document.getElementById('qa-form').requestSubmit()`);
await until(`document.querySelector('#qa-result .source-card') && !document.getElementById('qa-submit').disabled`);
assert(await evaluate(`document.querySelectorAll('#qa-result .source-card').length === 1 && document.querySelector('#qa-result .source-text').textContent.includes('8.')`), 'Whole Article not retained as one source');
await evaluate(`renderResult({status:'retrieval_only',review_draft:'UNSAFE_DRAFT_SENTINEL',evidence:[{text:'<img src=x onerror=alert(1)>',article_legal_status:'unverified'}]},document.getElementById('qa-result'))`);
assert(await evaluate(`!document.getElementById('qa-result').textContent.includes('UNSAFE_DRAFT_SENTINEL') && !document.querySelector('#qa-result img') && document.getElementById('qa-result').textContent.includes('<img')`), 'Unchecked draft or HTML was rendered');
await evaluate(`renderResult({status:'partial_review',review_parts:[{text:'CHECKED_PART_ONLY'}],review_draft:'UNSAFE_FULL_DRAFT'},document.getElementById('qa-result'))`);
assert(await evaluate(`document.getElementById('qa-result').textContent.includes('CHECKED_PART_ONLY') && !document.getElementById('qa-result').textContent.includes('UNSAFE_FULL_DRAFT')`), 'Partial answer display wrong');
await evaluate(`document.getElementById('tab-contract').click(); document.getElementById('contract-text').value = 'Điều 1. Điều kiện dự án\\nKhoản 2 Điều 45 Luật Đất đai 31/2024/QH15 quy định điều kiện chuyển nhượng đất có hạ tầng kỹ thuật trong dự án bất động sản.'.replace('\\\\n','\\n'); document.getElementById('contract-form').requestSubmit()`);
await until(`document.querySelector('#contract-result .finding-card') && !document.getElementById('contract-submit').disabled`);
assert(await evaluate(`document.querySelectorAll('#contract-result .finding-card').length === 1 && document.getElementById('contract-result').textContent.includes('Điều 45')`), 'Contract source lookup wrong');
await evaluate(`document.getElementById('tab-qa').click(); document.getElementById('qa-result').replaceChildren()`);
await call('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
await screenshot('web_mobile.png');
assert(await evaluate(`document.documentElement.scrollWidth <= 390`), 'Mobile horizontal overflow');
assert(exceptions.length === 0, `Browser JS exceptions: ${JSON.stringify(exceptions)}`);
const proof = { browser: 'Google Chrome headless via CDP', assertions: ['health6405/provider-not-checked','20paginatedchunks','9Article45children','PDFsourceURL','50historicalbenchmarkanswers','1wholeArticleQA-source','rejected-draft-hidden','source-XSS-escaped','checked-partial-only','contract-source-review','mobile-no-horizontal-overflow'], javascript_exceptions: exceptions, model_calls_from_browser: 0, screenshots: ['web_desktop.png','web_corpus.png','web_mobile.png'] };
await writeFile(out + 'browser_smoke_summary.json', JSON.stringify(proof, null, 2) + '\n');
console.log(JSON.stringify(proof)); socket.close();
