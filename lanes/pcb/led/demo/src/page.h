#pragma once
static const char PAGE[] = R"(<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1,user-scalable=no">
<title>LED board</title><style>
:root{color-scheme:light}*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0 auto;max-width:440px;padding:20px 16px 40px;background:#fff;color:#1a1a1a;font:17px/1.4 system-ui,sans-serif;touch-action:manipulation;user-select:none;-webkit-user-select:none}
h1{font-size:24px;margin:0 0 16px}button{font:inherit;font-weight:600;border:1.5px solid #c9ccd1;border-radius:12px;background:#f5f6f7;color:inherit;min-height:60px;width:100%}
.g{display:grid;grid-template-columns:1fr 1fr;gap:10px}.on{background:#ffd21f;border-color:#d9a900}#film{grid-column:1/3}
p{margin:8px 0 0;color:#555;font-size:15px}section{margin-top:26px}label{font-weight:600}input{width:100%;height:36px;accent-color:#d9a900}
#pad{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;max-width:300px;margin:10px auto 0;touch-action:none}#pad button{min-height:76px;font-size:26px}#pad button:active{background:#ffd21f}
#err{color:#b00020}</style>
<h1>LED board</h1>
<div class=g><button data-m=1>Fire</button><button data-m=2>Pac-Man</button><button id=film data-m=3>Bad Apple</button><button data-m=0>Play all</button><button data-m=4>Off</button></div>
<p id=msg>Loading the music&hellip;</p><p id=err></p>
<section><label for=b>Brightness</label><input id=b type=range min=20 max=300 step=10 value=100></section>
<section id=play><label>Steer Pac-Man</label><p>He plays by himself until you press an arrow, and again 10 seconds after your last one.</p>
<div id=pad><i></i><button data-d=0 aria-label=Up>&#9650;</button><i></i><button data-d=1 aria-label=Left>&#9664;</button><button data-d=2 aria-label=Down>&#9660;</button><button data-d=3 aria-label=Right>&#9654;</button></div></section>
<script>
const $=q=>document.querySelector(q),all=q=>[...document.querySelectorAll(q)],a=new Audio();let ready=0,part=-1,timer;
const get=u=>fetch(u,{cache:'no-store'}).then(r=>{if(!r.ok)throw 0;$('#err').textContent='';return r}).catch(e=>{$('#err').textContent='No answer from the board. Is the phone still on its Wi-Fi?';throw e});
const mark=m=>all('[data-m]').forEach(b=>b.classList.toggle('on',b.dataset.m==m));
const sync=()=>{if(!a.paused)get('/film?ms='+Math.round(a.currentTime*1000)).catch(()=>{})};
function stop(){a.pause();clearInterval(timer)}
async function pick(m){mark(m);stop();if(m==3&&ready){a.currentTime=0;try{await a.play();sync();timer=setInterval(sync,4000);return}catch(e){}}get('/set?m='+m).catch(()=>{})}
all('[data-m]').forEach(b=>b.onclick=()=>pick(+b.dataset.m));
a.onended=()=>{clearInterval(timer);pick(0)};
$('#b').oninput=e=>{clearTimeout(e.target.t);e.target.t=setTimeout(()=>get('/set?b='+e.target.value).catch(()=>{}),80)};
const key=d=>{if(part!=2){part=2;mark(2);stop()}get('/key?d='+d).catch(()=>{})};
all('[data-d]').forEach(b=>b.onpointerdown=e=>{e.preventDefault();key(b.dataset.d)});
onkeydown=e=>{const d={ArrowUp:0,ArrowLeft:1,ArrowDown:2,ArrowRight:3}[e.key];if(d!=null&&!e.repeat){e.preventDefault();key(d)}};
async function state(){try{const s=await(await get('/state')).json();part=s.p;if(a.paused){mark(s.m);if(document.activeElement!=$('#b'))$('#b').value=s.b}}catch(e){}}
state();setInterval(state,3000);
get('http://'+location.hostname+':81/music.mp3').then(r=>r.blob()).then(b=>{a.src=URL.createObjectURL(b);ready=1;$('#msg').textContent='Bad Apple plays its music on this phone. Hold the board on its side, wire end left.'}).catch(()=>{$('#msg').textContent='The music did not load. Reload the page to try again; the video works without it.'});
</script>)";
