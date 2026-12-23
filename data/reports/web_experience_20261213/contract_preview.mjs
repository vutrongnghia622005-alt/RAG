import fs from 'node:fs/promises';
const directory = 'data/reports/web_experience_20261213';
const targets = await (await fetch('http://127.0.0.1:9225/json/list')).json();
const page = targets.find(row => row.type === 'page');
const socket = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((resolve, reject) => { socket.onopen = resolve; socket.onerror = reject; });
let sequence = 0;
const pending = new Map();
const events = [];
socket.onmessage = message => {
  const data = JSON.parse(message.data);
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
await command('Page.enable');await command('Runtime.enable');await command('Log.enable');
await command('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
await command('Page.navigate',{url:'http://127.0.0.1:8765/#contract'});
for(let i=0;i<80;i++){await new Promise(r=>setTimeout(r,100));if(await evaluate('document.getElementById("stat-documents")?.textContent==="13"'))break;}
const contractText="Điều 1. Sử dụng đất\nBên sử dụng đất cam kết sử dụng đúng mục đích, theo khoản 1 Điều 5 Luật Đất đai 31/2024/QH15.";
await evaluate(`document.getElementById('contract-text').value=${JSON.stringify(contractText)};document.getElementById('contract-title').value='Nội dung mẫu kiểm thử giao diện';document.getElementById('contract-generate').checked=false;document.getElementById('contract-form').requestSubmit()`);
let complete=false;
for(let i=0;i<200;i++){await new Promise(r=>setTimeout(r,150));if(await evaluate('document.querySelector("#contract-result .finding-card .source-card")!==null && document.getElementById("contract-form").getAttribute("aria-busy")==="false"')){complete=true;break;}}
const result=await evaluate('({findings:document.querySelectorAll("#contract-result .finding-card").length,sources:document.querySelectorAll("#contract-result .source-card").length,busy:document.getElementById("contract-form").getAttribute("aria-busy"),error:document.getElementById("contract-job").textContent,historyCount:document.querySelectorAll(".history-item").length})');
if(!complete||result.findings!==1||events.length)throw new Error(JSON.stringify({complete,result,events}));
const screenshot=await command('Page.captureScreenshot',{format:'png'});await fs.writeFile(`${directory}/desktop-contract-result.png`,Buffer.from(screenshot.data,'base64'));
await fs.writeFile(`${directory}/contract_browser_qa.json`,JSON.stringify({status:'PASS',scope:'Actual contract form POST/job/render with generate=false and one explicit source reference; no model generation; no contract added to browser history.',result,events},null,2));
console.log(JSON.stringify({status:'PASS',result}));socket.close();
