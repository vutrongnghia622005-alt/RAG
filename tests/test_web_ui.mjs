import fs from 'node:fs/promises';
import { resolve } from 'node:path';
const directory = process.env.WEB_UI_QA_OUTPUT_DIR || `data/reports/web_ui_qa_${new Date().toISOString().replace(/[:.]/g, '-')}`;
await fs.mkdir(directory, {recursive:true});
const checks = [];
let qaPosts = 0;
let actualGeneration;
function check(name, value) { if (!value) throw new Error(name); checks.push(name); console.log('PASS',name); }
const targets = await (await fetch('http://127.0.0.1:9225/json/list')).json();
const page = targets.find(row => row.type === 'page');
const socket = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((resolve, reject) => { socket.onopen = resolve; socket.onerror = reject; });
let sequence = 0;
const pending = new Map();
const events = [];
socket.onmessage = message => {
  const data = JSON.parse(message.data);
  if (data.method === 'Network.requestWillBeSent' && data.params.request.method === 'POST' && data.params.request.url.endsWith('/api/v1/qa')) qaPosts++;
  if (data.id && pending.has(data.id)) {
    const {resolve, reject, timer} = pending.get(data.id); clearTimeout(timer); pending.delete(data.id);
    data.error ? reject(new Error(JSON.stringify(data.error))) : resolve(data.result);
  } else if (data.method === 'Runtime.exceptionThrown' || (data.method === 'Log.entryAdded' && data.params.entry.level === 'error')) events.push(data);
};
async function command(method, params = {}) {
  const id = ++sequence;
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => { pending.delete(id); reject(new Error('CDP timeout: ' + method)); }, 20000);
    pending.set(id, {resolve, reject, timer}); socket.send(JSON.stringify({id, method, params}));
  });
}
async function evaluate(expression) {
  const result = await command('Runtime.evaluate', {expression, returnByValue: true, awaitPromise: true});
  if (result.exceptionDetails) throw new Error(JSON.stringify(result.exceptionDetails));
  return result.result.value;
}

async function waitFor(expression, timeout=15000) {
  const until = Date.now()+timeout;
  while (Date.now()<until) { if (await evaluate(expression)) return true; await new Promise(resolve=>setTimeout(resolve,120)); }
  throw new Error('Wait timed out: '+expression);
}
async function shot(name) {
  await new Promise(resolve=>setTimeout(resolve,400));
  const data=await command('Page.captureScreenshot',{format:'png'});
  await fs.writeFile(`${directory}/${name}.png`,Buffer.from(data.data,'base64'));
}
async function click(selector) { await evaluate(`document.querySelector(${JSON.stringify(selector)}).click()`); }
async function value(id,text) { await evaluate(`document.getElementById(${JSON.stringify(id)}).value=${JSON.stringify(text)};document.getElementById(${JSON.stringify(id)}).dispatchEvent(new Event('input',{bubbles:true}))`); }
async function submit() { await evaluate('document.getElementById("qa-form").requestSubmit()'); }
await command('Page.enable'); await command('Runtime.enable'); await command('Log.enable'); await command('Network.enable');
await command('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
await command('Page.navigate',{url:'http://127.0.0.1:8765/'});
try {
  await waitFor('document.getElementById("nav-documents")?.textContent === "13"');
  await evaluate('localStorage.removeItem("dia-luat.history.v1"); localStorage.removeItem("dia-luat.sidebar-compact.v1")');
  await command('Page.reload'); await waitFor('document.getElementById("nav-documents")?.textContent === "13"');
  check('Live corpus health and no horizontal overflow on desktop',await evaluate('document.getElementById("connection-label").textContent==="Đã kết nối dữ liệu" && document.documentElement.scrollWidth===innerWidth'));
  check('Unique accessible element IDs',await evaluate('new Set([...document.querySelectorAll("[id]")].map(x=>x.id)).size===document.querySelectorAll("[id]").length'));
  check('Expanded sidebar shows the brand title and the send button has a name',await evaluate('document.querySelector(".brand-title").textContent==="Địa Luật" && getComputedStyle(document.getElementById("sidebar-brand-expand")).display==="none" && document.getElementById("qa-submit").getAttribute("aria-label")==="Gửi câu hỏi"'));
  await shot('desktop-home');
  await click('[data-question]');
  check('Suggestion fills editable question',await evaluate('document.getElementById("question").value.length>20'));
  await click('#advanced-toggle'); check('Date option opens',await evaluate('!document.getElementById("advanced-options").hidden'));
  await click('#help-button'); check('Help dialog opens',await evaluate('document.getElementById("help-dialog").open')); await click('#close-help');
  async function dragSidebar(target) {
    const x = await evaluate('document.getElementById("sidebar").getBoundingClientRect().right');
    await command('Input.dispatchMouseEvent',{type:'mouseMoved',x,y:86});
    check('Sidebar edge stays invisible on hover', await evaluate(`(() => {
      const edge = document.getElementById("sidebar-edge");
      const style = getComputedStyle(edge);
      return edge.matches(":hover") && style.backgroundColor === "rgba(0, 0, 0, 0)" &&
        style.borderWidth === "0px" && getComputedStyle(edge, "::before").content === "none";
    })()`));
    await command('Input.dispatchMouseEvent',{type:'mousePressed',button:'left',buttons:1,clickCount:1,x,y:86});
    await command('Input.dispatchMouseEvent',{type:'mouseMoved',button:'left',buttons:1,x:target,y:86});
    await command('Input.dispatchMouseEvent',{type:'mouseReleased',button:'left',buttons:0,clickCount:1,x:target,y:86});
    await waitFor(`document.getElementById("sidebar").offsetWidth === ${target}`);
  }
  const expandedSidebarWidth = 320;
  await dragSidebar(expandedSidebarWidth);
  await click('#sidebar-size-toggle');
  await waitFor(`document.getElementById("sidebar").offsetWidth < ${expandedSidebarWidth / 2}`);
  await waitFor('document.querySelector(".brand-mark").naturalWidth > 0');
  check('Compact sidebar shows the logo and hides the title and collapse button',await evaluate('document.querySelector(".brand-mark").offsetWidth>0 && document.querySelector(".brand-title").offsetWidth===0 && getComputedStyle(document.getElementById("sidebar-size-toggle")).display==="none"'));
  check('Desktop sidebar collapses while keeping the draft and navigation',await evaluate('document.getElementById("sidebar-size-toggle").getAttribute("aria-expanded")==="false" && document.getElementById("question").value.length>20 && document.getElementById("tab-corpus").getBoundingClientRect().width>0 && getComputedStyle(document.getElementById("question-history")).display==="none"'));
  check('Collapsing moves keyboard focus to the logo',await evaluate('document.activeElement.id==="sidebar-brand-expand"'));
  await shot('desktop-compact');
  await command('Input.dispatchKeyEvent',{type:'keyDown',key:'Enter',code:'Enter',windowsVirtualKeyCode:13,text:'\r'});
  await command('Input.dispatchKeyEvent',{type:'keyUp',key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
  await waitFor(`document.getElementById("sidebar").offsetWidth === ${expandedSidebarWidth}`);
  check('Pressing Enter on the logo restores focus to the collapse button',await evaluate('document.activeElement.id==="sidebar-size-toggle"'));
  await click('#sidebar-size-toggle');
  check('Compact selection is circular', await evaluate(`(() => {
    const tab = document.querySelector(".nav-tab.active");
    return tab.offsetWidth === tab.offsetHeight && getComputedStyle(tab).borderRadius === "50%";
  })()`));
  await click('#tab-corpus');
  await command('Page.reload');
  await waitFor('document.getElementById("sidebar-size-toggle")?.getAttribute("aria-expanded")==="false" && document.querySelectorAll(".chunk-card").length===20');
  check('Compact navigation works and the preference survives reload',await evaluate('!document.getElementById("panel-corpus").hidden && document.getElementById("app-shell").classList.contains("sidebar-compact")'));
  const logoCenter = await evaluate('(() => { const box = document.querySelector(".brand-mark").getBoundingClientRect(); return {x: box.x + box.width / 2, y: box.y + box.height / 2}; })()');
  await command('Input.dispatchMouseEvent',{type:'mousePressed',button:'left',buttons:1,clickCount:1,...logoCenter});
  await command('Input.dispatchMouseEvent',{type:'mouseReleased',button:'left',buttons:0,clickCount:1,...logoCenter});
  await waitFor(`document.getElementById("sidebar").offsetWidth === ${expandedSidebarWidth}`);
  check('Clicking the logo restores the expanded width and keeps the current panel open',await evaluate('document.getElementById("sidebar-size-toggle").getAttribute("aria-expanded")==="true" && getComputedStyle(document.getElementById("question-history")).display!=="none" && !document.getElementById("panel-corpus").hidden'));
  await click('#tab-corpus'); await waitFor('document.querySelectorAll(".chunk-card").length===20');
  check('Library uses live corpus and readable law titles',await evaluate('document.querySelectorAll(".document-tile").length===3 && [...document.querySelectorAll(".document-tile strong")].every(x=>x.textContent.length>5)'));
  check('Library lists compact results with document references before opening',await evaluate('!document.querySelector(".chunk-card[open]") && document.querySelector(".chunk-document").textContent.includes("43/2024/QH15")'));
  await click('.chunk-card > summary');
  check('Library results can expand to the full passage and PDF link',await evaluate('document.querySelector(".chunk-card[open] .source-text")?.textContent.length > 0 && document.querySelector(".chunk-card[open] .source-link") !== null'));
  const key = (key) => command('Input.dispatchKeyEvent',{type:'keyDown',key,code:key});
  await evaluate('document.querySelector("[data-picker=document-filter] .picker-trigger").focus()');
  await key('ArrowDown'); await key('End');
  check('Document picker supports End and an active option',await evaluate('document.querySelector("#document-filter-options .active")===document.querySelector("#document-filter-options :last-child")'));
  await key('Home'); await key('b'); await key('Enter');
  check('Document picker supports typeahead and commits keyboard selection',await evaluate('document.getElementById("document-filter").value==="civil_code_2015" && document.getElementById("document-filter-options").hidden'));
  await key('ArrowDown'); await key('Escape');
  check('Escape closes picker without changing selection',await evaluate('document.getElementById("document-filter-options").hidden && document.getElementById("document-filter").value==="civil_code_2015"'));
  await click('[data-document="land_law_2024"]'); await value('article-filter','45'); await value('clause-filter','2');
  await evaluate('document.getElementById("corpus-form").requestSubmit()');
  await waitFor('!document.getElementById("corpus-submit").disabled && document.getElementById("chunk-count").textContent.includes("1 đoạn")');
  check('Exact Article/Clause filtering returns the source clause',await evaluate('document.querySelector(".chunk-card .source-text").textContent.includes("2.") && document.querySelectorAll(".chunk-card").length===1'));
  check('A single match opens automatically and displays applied filters',await evaluate('document.querySelector(".chunk-card").open && document.getElementById("corpus-scope").textContent.includes("Điều 45 · khoản 2") && document.querySelector("[data-document=land_law_2024]").getAttribute("aria-pressed")==="true"'));
  check('Source PDF links return actual PDF bytes',await evaluate('(async()=>{const a=document.querySelector(".chunk-card .source-link");const r=await fetch(a.href);const b=new Uint8Array(await r.arrayBuffer());return r.ok && new TextDecoder().decode(b.slice(0,5))==="%PDF-" && a.target==="_blank" && a.rel.includes("noopener")})()'));
  await shot('desktop-library');
  await click('#clear-filters'); await waitFor('!document.getElementById("corpus-submit").disabled && document.querySelectorAll(".chunk-card").length===20');
  await click('#page-next'); await waitFor('document.getElementById("page-label").textContent.includes("Trang 2 / ")');
  check('Library pagination returns focus to results',await evaluate('!document.getElementById("page-previous").disabled && document.activeElement.id==="corpus-results-title"'));
  await value('chunk-query','zzzz_no_matching_legal_text_zzzz'); await evaluate('document.getElementById("corpus-form").requestSubmit()');
  await waitFor('document.getElementById("chunk-list").textContent.includes("Chưa có đoạn luật")'); check('Empty library search has useful feedback',true);
  await click('#tab-benchmark'); await waitFor('document.querySelectorAll(".benchmark-answer").length===50');
  check('Latest saved benchmark loads 50 actual results',await evaluate('document.getElementById("benchmark-run").value.includes("20261213")'));
  await click('#benchmark-report > summary');
  check('The full benchmark report is available in the simplified layout',await evaluate('document.getElementById("benchmark-report").open && document.getElementById("benchmark-report-text").textContent.trim().length>0'));
  await click('#benchmark-report > summary');
  await click('.benchmark-answer > summary');
  await waitFor('document.querySelector(".benchmark-answer[open] .result-block")');
  check('Expanded results show the answer and record ID without repeating the question',await evaluate('document.querySelector(".benchmark-answer[open] .answer-content") && document.querySelector(".benchmark-answer[open] .question-number") && !document.querySelector(".benchmark-answer[open] .result-question")'));
  await click('[data-picker="benchmark-status"] .picker-trigger');
  await evaluate('[...document.getElementById("benchmark-status-options").children].find(node=>node.textContent==="Bản nháp chưa đầy đủ").click()');
  check('Benchmark partial-result filter works',await evaluate('document.querySelectorAll(".benchmark-answer").length===2'));
  await click('#new-question');
  const question='Khoản 1 Điều 5 Luật Đất đai 31/2024/QH15 quy định gì? Cho tôi một câu giải thích ngắn gọn và trích dẫn nguồn cho khoản này.';
  await value('question',question); await submit(); await waitFor('document.getElementById("qa-form").getAttribute("aria-busy")==="true"');
  check('Real question queues and prevents duplicate submission',await evaluate('document.getElementById("qa-submit").disabled && document.getElementById("new-question").disabled'));
  await shot('desktop-working');
  await waitFor('document.querySelector("#qa-result .answer-content") && document.getElementById("qa-form").getAttribute("aria-busy")==="false"',240000);
  actualGeneration=await evaluate('JSON.parse(localStorage.getItem("dia-luat.history.v1"))[0].result');
  check('Real local model returns a cited draft',actualGeneration.status==='needs_human_review' && actualGeneration.evidence.length>0 && actualGeneration.generation_requests>=0);
  check('The completed answer omits generic review labels and footer',await evaluate('!document.querySelector("#qa-result .result-heading .badge, .workspace-footer, #qa-result .answer-notice")'));
  check('Sources start collapsed in the conversation',await evaluate('!document.querySelector("#qa-result .source-disclosure").open'));
  check('Collapsed source summary shows the law name, year and number',await evaluate('document.querySelector("#qa-result .source-documents").textContent.includes("Luật Đất đai 2024 · số 31/2024/QH15")'));
  await click('#qa-result .citation-button');
  check('Inline citation opens the matching source',await evaluate('document.querySelector("#qa-result .source-disclosure").open && document.querySelector("#qa-result .source-card").open'));
  await shot('desktop-answer');
  await evaluate('Object.defineProperty(navigator,"clipboard",{configurable:true,value:{writeText:async(text)=>{window.__copied=text;}}})');
  await click('#qa-result .answer-actions button');
  await waitFor('window.__copied?.includes("Nguồn tham khảo:")');
  check('Copy includes the law name, year, number and clause (clipboard spy)',await evaluate('window.__copied.includes("Luật Đất đai 2024 · số 31/2024/QH15 · Điều 5 · khoản 1")'));
  await fs.mkdir(`${directory}/downloads`,{recursive:true});
  await command('Browser.setDownloadBehavior',{behavior:'allow',downloadPath:resolve(directory, 'downloads')});
  await click('#qa-result .answer-actions button:nth-child(2)');
  for(let i=0;i<50;i++){try{await fs.access(`${directory}/downloads/dia-luat-tra-cuu.txt`);break}catch{} await new Promise(r=>setTimeout(r,100))}
  const saved=await fs.readFile(`${directory}/downloads/dia-luat-tra-cuu.txt`,'utf8');
  check('Download preserves answer and source references',saved.includes(question)&&saved.includes('[S1] Luật Đất đai 2024 · số 31/2024/QH15'));
  await value('question','Khoản 1 Điều 29 Luật Đất đai 31/2024/QH15 quy định gì?');
  await evaluate('document.getElementById("qa-generate").checked=false');
  await submit();
  await waitFor('document.querySelectorAll("#qa-result .result-block").length===2 && document.getElementById("qa-form").getAttribute("aria-busy")==="false"');
  check('A follow-up keeps the first answer and clears the sticky composer',await evaluate('document.querySelectorAll("#qa-result .answer-content").length===1 && document.getElementById("question").value==="" && getComputedStyle(document.getElementById("qa-form")).position==="sticky"'));
  await command('Emulation.setDeviceMetricsOverride',{width:320,height:740,deviceScaleFactor:1,mobile:true});
  check('The active conversation fits a 320px viewport',await evaluate('document.documentElement.scrollWidth===innerWidth'));
  await command('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
  await command('Page.reload'); await waitFor('document.querySelector(".history-item")'); const before=qaPosts;
  await click('.history-item:nth-child(2)'); check('History restores after refresh without another model request',await evaluate('document.querySelector("#qa-result .answer-content")!==null')&&qaPosts===before);
  await click('#clear-history'); await click('#cancel-clear-history'); check('Cancel history deletion keeps saved questions',await evaluate('document.querySelectorAll(".history-item").length===2'));
  await click('#clear-history'); await click('#confirm-clear-history'); check('Confirm history deletion removes only app history',await evaluate('localStorage.getItem("dia-luat.history.v1")===null && document.querySelectorAll(".history-item").length===0'));
  await click('#new-question'); await value('question','Khoản 1 Điều 5 Luật Đất đai 31/2024/QH15 quy định gì?');
  await evaluate('document.getElementById("qa-generate").checked=false'); await submit();
  await waitFor('document.querySelector("#qa-result .source-card") && document.getElementById("qa-form").getAttribute("aria-busy")==="false"',60000);
  check('Retrieval-only mode works without generation',await evaluate('JSON.parse(localStorage.getItem("dia-luat.history.v1"))[0].result.generation_requests===0 && !document.querySelector("#qa-result .answer-content")'));
  await fs.writeFile(`${directory}/actual-generation.json`,JSON.stringify({scope:'One real UI request; no mock answer',question,status:actualGeneration.status,requests:actualGeneration.generation_requests,model:actualGeneration.model,usage:actualGeneration.usage,elapsed_seconds:actualGeneration.elapsed_seconds,citation_check:actualGeneration.citation_check},null,2));
  // Browser-only fixtures exercise presentation failures; they never enter the real service.
  const fixture={status:'partial_review',question:'Kiểm thử giao diện <img src=x onerror="window.__xss=true">',review_parts:[{text:'**Phần tham khảo**\nNội dung mẫu kiểm thử giao diện, chưa phải kết luận. [S1]'}],evidence:[{citation_id:'S1',document_id:'land_law_2024',document_number:'31/2024/QH15',article:'5',clause:'1',text:'<script>window.__xss=true</script>',source_spans:actualGeneration.evidence[0].source_spans}]};
  await evaluate(`window.__originalFetch=window.fetch;window.fetch=async(input,options={})=>{if(input==='/api/v1/qa'&&options.method==='POST')return new Response(JSON.stringify({job_id:'ui_fixture'}),{status:202});if(String(input).includes('/api/v1/jobs/ui_fixture'))return new Response(JSON.stringify({state:'done',result:${JSON.stringify(fixture)}}),{status:200});return window.__originalFetch(input,options)}`);
  await click('#new-question'); await value('question',fixture.question); await submit();
  await waitFor('document.querySelector("#qa-result .partial-answer") && document.getElementById("qa-form").getAttribute("aria-busy")==="false"');
  check('Partial answer remains visibly incomplete (browser fixture)',await evaluate('document.getElementById("qa-result").textContent.includes("chưa đầy đủ") && !document.getElementById("qa-result").textContent.includes("Bản nháp cần đối chiếu")'));
  check('Untrusted question, answer and source render as text, never executable HTML',await evaluate('!window.__xss && document.querySelectorAll("#qa-result img,#qa-result script").length===0 && document.getElementById("qa-result").textContent.includes("<img")'));
  await evaluate('window.fetch=async(input,options={})=>input==="/api/v1/qa"?new Response(JSON.stringify({error:"queue_full"}),{status:429}):window.__originalFetch(input,options)');
  await value('question','Kiểm thử thông báo hàng đợi'); await submit();
  await waitFor('document.querySelector("#qa-job .error-message")');
  check('Queue error restores form and submit icon (browser fixture)',await evaluate('!document.getElementById("qa-submit").disabled && document.querySelector("#qa-submit svg")!==null && !document.getElementById("question").disabled && document.getElementById("qa-job").textContent.includes("nhiều tác vụ")'));
  check('A submission error keeps previous results and the unsent draft',await evaluate('document.querySelector("#qa-result .partial-answer")!==null && document.getElementById("question").value.includes("hàng đợi")'));
  await evaluate('window.fetch=async(input,options={})=>input==="/api/v1/health"?new Response("not-json",{status:200}):window.__originalFetch(input,options);loadHealth()');
  await waitFor('document.getElementById("connection-state").classList.contains("offline")');
  check('Malformed successful response never shows connected state (browser fixture)',true);
  check('Aborted request maps to a readable connection error (browser fixture)',await evaluate(`(async()=>{const originalTimeout=window.setTimeout;window.setTimeout=(fn,ms,...rest)=>originalTimeout(fn,ms===15000?5:ms,...rest);window.fetch=(input,options)=>new Promise((resolve,reject)=>options.signal.addEventListener('abort',()=>reject(new DOMException('aborted','AbortError'))));try{await api('/ui-abort-fixture');return false}catch(error){return error.code==='network_error'}finally{window.setTimeout=originalTimeout;window.fetch=window.__originalFetch}})()`));
  check('Response-body timeout remains retryable (browser fixture)',await evaluate(`(async()=>{const originalTimeout=window.setTimeout;window.setTimeout=(fn,ms,...rest)=>originalTimeout(fn,ms===15000?5:ms,...rest);window.fetch=async(input,options)=>({status:200,ok:true,json:()=>new Promise((resolve,reject)=>options.signal.addEventListener('abort',()=>reject(new DOMException('aborted','AbortError'))))});try{await api('/ui-body-timeout-fixture');return false}catch(error){return error.code==='network_error' && error.status===undefined}finally{window.setTimeout=originalTimeout;window.fetch=window.__originalFetch}})()`));
  await evaluate('window.fetch=window.__originalFetch;localStorage.removeItem("dia-luat.history.v1")');
  await command('Page.reload'); await waitFor('document.getElementById("nav-documents")?.textContent==="13"');
  await command('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  await new Promise(r=>setTimeout(r,400));
  check('Mobile home fits viewport and hidden menu cannot receive focus',await evaluate('document.documentElement.scrollWidth===innerWidth && document.getElementById("sidebar").inert'));
  await shot('mobile-home'); await click('#menu-toggle');
  check('Mobile navigation opens and receives keyboard focus',await evaluate('document.getElementById("sidebar").classList.contains("open") && !document.getElementById("sidebar").inert && document.activeElement.id==="new-question"'));
  await shot('mobile-menu');
  await evaluate('document.getElementById("tab-qa").focus()');
  await command('Input.dispatchKeyEvent',{type:'keyDown',key:'ArrowDown',code:'ArrowDown'});
  check('Mobile keyboard navigation moves focus out of the inert sidebar',await evaluate('document.getElementById("sidebar").inert && document.activeElement.id==="main-content" && !document.getElementById("panel-corpus").hidden'));
  await click('#menu-toggle');
  await click('#tab-corpus'); await waitFor('document.querySelectorAll(".chunk-card").length>0');
  check('Mobile tab selection closes menu and updates content',await evaluate('!document.getElementById("sidebar").classList.contains("open") && document.getElementById("tab-corpus").getAttribute("aria-selected")==="true" && !document.getElementById("panel-corpus").hidden'));
  check('Mobile library has no horizontal overflow',await evaluate('document.documentElement.scrollWidth===innerWidth'));
  await shot('mobile-library');
  await command('Emulation.setDeviceMetricsOverride',{width:320,height:740,deviceScaleFactor:1,mobile:true});
  await new Promise(r=>setTimeout(r,300)); check('Narrow 320px viewport remains usable',await evaluate('document.documentElement.scrollWidth===innerWidth'));
  await command('Emulation.setDeviceMetricsOverride',{width:240,height:740,deviceScaleFactor:1,mobile:true});
  await click('#menu-toggle');
  check('Zoomed drawer fits the screen', await evaluate('document.getElementById("sidebar").offsetWidth < innerWidth'));
  await click('#close-menu');
  await command('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
  await click('#tab-contract'); await shot('desktop-contract');
  check('Contract form is accessible and connected to existing endpoint',await evaluate('document.getElementById("contract-text").labels.length===1 && !document.getElementById("panel-contract").hidden && document.getElementById("contract-submit").type==="submit"'));
  await click('#tab-qa'); await evaluate('document.getElementById("tab-qa").focus()');
  await command('Input.dispatchKeyEvent',{type:'keyDown',key:'ArrowDown',code:'ArrowDown'});
  check('Keyboard navigation switches accessible tabs',await evaluate('document.activeElement.id==="tab-corpus" && document.getElementById("tab-corpus").getAttribute("aria-selected")==="true"'));
  await command('Emulation.setDeviceMetricsOverride',{width:1680,height:900,deviceScaleFactor:2,mobile:false});
  check('Expanded selection spans the menu row on wide displays', await evaluate('document.querySelector(".nav-tab.active").offsetWidth === document.querySelector(".nav-tabs").offsetWidth'));
  await dragSidebar(520);
  await dragSidebar(256);
  check('No browser runtime or CSP errors',events.length===0);
  await fs.writeFile(`${directory}/browser_qa.json`,JSON.stringify({status:'PASS',checks,qaPosts,actualModelRequests:actualGeneration.generation_requests,model:actualGeneration.model,fixtureScope:'Partial/queue/XSS cases use browser-only fetch fixtures; no fake output is served by the application.',events},null,2));
  console.log(JSON.stringify({status:'PASS',checks:checks.length,actualModelRequests:actualGeneration.generation_requests,directory}));
} catch(error) {
  await shot('browser-failure');
  await fs.writeFile(`${directory}/browser_qa.json`,JSON.stringify({status:'FAIL',checks,error:error.stack,events},null,2));
  throw error;
} finally {socket.close();}
