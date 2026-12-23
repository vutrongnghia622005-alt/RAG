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
await command('Page.enable'); await command('Runtime.enable'); await command('Log.enable');
await command('Emulation.setDeviceMetricsOverride', {width:1440,height:1000,deviceScaleFactor:1,mobile:false});
await command('Page.navigate', {url:'http://127.0.0.1:8765/'});
for (let i=0; i<80; i++) {
  await new Promise(resolve => setTimeout(resolve,150));
  if (await evaluate('document.getElementById("stat-documents")?.textContent === "13"')) break;
}
await new Promise(resolve => setTimeout(resolve, 600));
const details = await evaluate(`({title:document.title, heading:document.querySelector('h1').innerText, documents:document.getElementById('stat-documents').textContent, width:innerWidth, scrollWidth:document.documentElement.scrollWidth, text:document.body.innerText.slice(0,600)})`);
const shot = await command('Page.captureScreenshot',{format:'png'});
await fs.writeFile(`${directory}/desktop-initial.png`,Buffer.from(shot.data,'base64'));
await fs.writeFile(`${directory}/browser-initial.json`,JSON.stringify({details,events},null,2));
console.log(JSON.stringify({details,errors:events.length}));
socket.close();
