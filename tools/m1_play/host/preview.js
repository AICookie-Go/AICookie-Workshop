const screen = document.querySelector('#screen');
const display = screen.getContext('2d');
const back = document.createElement('canvas');
back.width = 320;
back.height = 240;
const ctx = back.getContext('2d');
ctx.font = '16px monospace';
ctx.textBaseline = 'top';
const bits = {F1:1,F2:2,UP:4,DOWN:8,LEFT:16,RIGHT:32,F3:64,F4:128};
const keys = {ArrowUp:'UP',ArrowDown:'DOWN',ArrowLeft:'LEFT',ArrowRight:'RIGHT',
  KeyA:'F1',KeyB:'F2',KeyX:'F3',KeyY:'F4',F1:'F1',F2:'F2',F3:'F3',F4:'F4'};
const active = new Map();
const dialog = document.querySelector('dialog');
const mainEl = document.querySelector('main');
const workName = mainEl?.dataset.work || '';
const workSha = mainEl?.dataset.sha || '';
const workRel = mainEl?.dataset.rel || workName;
const workLabel = workName && workSha ? `${workName} · ${workSha}` : (workName || workSha);
if (workLabel) {
  document.title = `${workLabel} · AI Cookie 模拟器`;
}
let held = 0, pressed = 0, start = performance.now(), reset = true, audio;

function edge(id,key,down) {
  if (down && dialog.open) return;
  if (down) {
    if (window.AudioContext) {
      audio ??= new AudioContext();
      if (audio.state === 'suspended') audio.resume();
    }
    active.set(id,bits[key]);
    pressed |= bits[key] & ~held;
  } else active.delete(id);
  held = 0;
  for (const bit of active.values()) held |= bit;
  for (const b of document.querySelectorAll('[data-key]'))
    b.classList.toggle('held',Boolean(held & bits[b.dataset.key]));
}
for (const b of document.querySelectorAll('[data-key]')) {
  b.onpointerdown = e => {
    if (e.button !== 0) return;
    e.preventDefault();
    b.setPointerCapture(e.pointerId);
    edge(e.pointerId,b.dataset.key,true);
  };
  b.onpointerup = b.onpointercancel = b.onlostpointercapture = e => edge(e.pointerId,null,false);
  b.onclick = e => {
    if (!e.detail) { edge('click',b.dataset.key,true); edge('click',null,false); }
  };
}
window.onkeydown = window.onkeyup = e => {
  if (!keys[e.code] || e.ctrlKey || e.altKey || e.metaKey) return;
  e.preventDefault();
  if (!e.repeat) edge(e.code,keys[e.code],e.type === 'keydown');
};
window.onblur = () => { active.clear(); pressed = 0; edge(null,null,false); };
document.querySelector('#reset').onclick = () => location.reload();
if (document.querySelector('main[data-services]')) {
  document.querySelector('#device-push').textContent = '仅电脑试玩';
  dialog.querySelector('h2').textContent = '仅电脑试玩';
  const body = dialog.querySelector('#device-dialog-body');
  const p = document.createElement('p');
  p.textContent = '作品使用了联网或存档接口。当前 M1 构建包尚未接入这些接口，无法为此作品生成掌机应用。';
  body.replaceChildren(p);
} else {
  const body = dialog.querySelector('#device-dialog-body');
  const safeRel = /^(ideas|examples\/original)\/[A-Za-z0-9_-][A-Za-z0-9_.-]*\.c$/.test(workRel);
  const target = safeRel ? workRel : `ideas/${workName || 'my-game.c'}`;
  const intro = document.createElement('p');
  intro.textContent = safeRel
    ? `当前作品：${workRel}${workSha ? `（${workSha}）` : ''}。在活动根目录运行以下命令生成 M1 V1.1 应用候选（仅出包，不刷机）：`
    : `当前作品：${workName || 'my-game.c'}${workSha ? `（${workSha}）` : ''}。请先保存到 ideas/ 目录，再在活动根目录运行：`;
  const macLabel = document.createElement('p');
  macLabel.textContent = 'Mac（Apple 芯片）';
  const macCmd = document.createElement('code');
  macCmd.textContent = `bash start.sh bin ${target}`;
  const winLabel = document.createElement('p');
  winLabel.textContent = 'Windows（PowerShell）';
  const winCmd = document.createElement('code');
  winCmd.textContent = `& .\\start.ps1 bin ${target}`;
  const note = document.createElement('p');
  note.textContent = '产物与报告写入 builds/<本次目录>/，核对后再单独确认真机安装。';
  body.replaceChildren(intro, macLabel, macCmd, winLabel, winCmd, note);
}
document.querySelector('#device-push').onclick = () => dialog.showModal();
document.querySelector('#download').onclick = e => { e.currentTarget.href = screen.toDataURL(); };

function color(c) {
  return 'rgb('+[(c>>11)*255/31,((c>>5)&63)*255/63,(c&31)*255/31].join(',')+')';
}
function draw(line) {
  const [op,x,y,w,h,...rest] = line.split(' ');
  if (op === 'r') {
    ctx.fillStyle = color(rest[0]);
    ctx.fillRect(+x,+y,+w,+h);
  } else if (op === 't') {
    ctx.fillStyle = color(h);
    ctx.fillRect(+x,+y,rest.join(' ').length*12,16);
    ctx.fillStyle = color(w);
    [...rest.join(' ')].forEach((c,i)=>ctx.fillText(c,+x+i*12,+y));
  } else if (op === 'p') {
    display.drawImage(back,+x,+y,+w,+h,+x,+y,+w,+h);
  } else if (op === 'a' && audio) {
    const osc = audio.createOscillator(), gain = audio.createGain();
    osc.frequency.value = +x;
    gain.gain.value = 0.08;
    gain.gain.exponentialRampToValueAtTime(0.001,audio.currentTime+0.09);
    osc.connect(gain).connect(audio.destination);
    osc.start();
    osc.stop(audio.currentTime+0.1);
  }
}
const page = crypto.randomUUID();
let instance;
async function reconnect() {
  try {
    const r = await fetch('/instance',{cache:'no-store',signal:AbortSignal.timeout(2000)});
    if (r.ok && (await r.text()) !== instance) {
      location.reload();
      return;
    }
  } catch { /* The previous process has stopped. Wait for the next preview. */ }
  setTimeout(reconnect,1500);
}
async function tick() {
  const status = document.querySelector('#status');
  const body = [Math.floor(performance.now()-start)>>>0,held,pressed,+reset].join(' ');
  pressed = 0;
  try {
    if (!instance) instance = await (await fetch('/instance')).text();
    const r = await fetch('/tick',{method:'POST',headers:{'X-Preview':'1','X-Page':page,'X-Instance':instance},body,
      signal:AbortSignal.timeout(5000)});
    if (r.status === 409) { location.reload(); return; }
    if (r.status === 504) throw Object.assign(new Error('frame timeout'), {status: 504});
    if (!r.ok) throw Error();
    for (const line of (await r.text()).split('\n')) draw(line);
    if (reset) {
      document.querySelector('#waiting').hidden = true;
      status.textContent = workLabel ? `${workLabel} · 本地源码试玩` : '本地源码试玩';
      status.classList.remove('error');
      reset = false;
    }
    requestAnimationFrame(tick);
  } catch (err) {
    document.querySelector('#waiting').hidden = true;
    const msg = err && err.status === 504
      ? '本作品单帧超时（3s），请检查是否死循环'
      : '试玩中断，请检查终端后重启预览';
    status.textContent = workLabel ? `${workLabel} · ${msg}` : msg;
    status.classList.add('error');
    reconnect();
  }
}
tick();
