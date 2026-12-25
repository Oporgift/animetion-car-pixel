// Frame capture with the installed Google Chrome (no Playwright needed).
// node scripts/capture_chrome.mjs scene.html outDir [t1,t2,...]
// Whole clip when no times are given. Size/fps/duration come from window.getMeta().
// Writes frame_0001.png... ; if seekTo(t) returns an object, also states.json.
import {spawn} from 'node:child_process';import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {pathToFileURL} from 'node:url';
const [,,html,out,list]=process.argv;fs.mkdirSync(out,{recursive:true});
const prof=fs.mkdtempSync(path.join(os.tmpdir(),'cap3d-')),sl=ms=>new Promise(r=>setTimeout(r,ms));
const chromeBin = process.env.CHROME_PATH || [
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser',
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
].find(p => fs.existsSync(p));
if (!chromeBin) throw new Error('Chrome not found. Install Google Chrome or set CHROME_PATH.');
const c=spawn(chromeBin,['--headless=new','--remote-debugging-port=0','--user-data-dir='+prof,'--no-first-run','--hide-scrollbars','about:blank'],{stdio:'ignore'});
try{
  let p;for(let i=0;i<50&&!p;i++){await sl(200);try{const port=fs.readFileSync(prof+'/DevToolsActivePort','utf8').split('\n')[0];p=(await(await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type=='page')}catch{}}
  const w=new WebSocket(p.webSocketDebuggerUrl);await new Promise(r=>w.onopen=r);let n=0;const m={};
  w.onmessage=e=>{const d=JSON.parse(e.data);if(d.id){m[d.id](d);delete m[d.id]}else if(d.method=='Runtime.exceptionThrown')console.log('EXC',d.params.exceptionDetails.exception?.description);else if(d.method=='Runtime.consoleAPICalled'&&d.params.type=='error')console.log('ERR',d.params.args.map(a=>a.value).join(' ').slice(0,900))};
  const s=(method,params={})=>new Promise(r=>{const id=++n;m[id]=r;w.send(JSON.stringify({id,method,params}))});
  const ev=async x=>{const r=await s('Runtime.evaluate',{expression:x,awaitPromise:true});if(r.result.exceptionDetails)throw Error(r.result.exceptionDetails.exception.description);return r.result.result.value};
  await s('Runtime.enable');await s('Page.enable');await s('Page.navigate',{url:pathToFileURL(path.resolve(html)).href});
  let ok;for(let i=0;i<60&&!ok;i++){await sl(200);ok=await ev('typeof window.seekTo=="function"&&typeof window.getMeta=="function"')}
  if(!ok)throw Error('scene has no seekTo/getMeta');
  const M=JSON.parse(await ev('JSON.stringify(getMeta())'));
  await s('Emulation.setDeviceMetricsOverride',{width:M.width,height:M.height,deviceScaleFactor:1,mobile:false});
  await ev('document.fonts.ready.then(()=>1)');
  await ev(`(()=>{const e=document.getElementById('stage');if(e)Object.assign(e.style,{transform:'none',position:'fixed',top:0,left:0,boxShadow:'none'})})()`);
  const ts=list?list.split(',').map(Number):Array.from({length:Math.round(M.duration*M.fps)},(_,i)=>i/M.fps),st=[];
  for(let i=0;i<ts.length;i++){st.push(JSON.parse(await ev(`JSON.stringify(seekTo(${ts[i]})??null)`)));
    const r=await s('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(out,`frame_${String(i+1).padStart(4,'0')}.png`),Buffer.from(r.result.data,'base64'))}
  if(st[0])fs.writeFileSync(path.join(out,'states.json'),JSON.stringify(st));
  console.log(`${ts.length} frames ${M.width}x${M.height} -> ${out}`);
}catch(e){console.error(e);process.exitCode=1}finally{c.kill();await sl(500);fs.rmSync(prof,{recursive:true,force:true})}
