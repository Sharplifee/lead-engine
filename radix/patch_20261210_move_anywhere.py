"""Radix page patch, Dec 10: every lead and deal can be moved anywhere, from anywhere.
- one mover (placeDeal) behind buttons, a Move menu and drag and drop
- quick Queue / Start build / Move buttons on lead cards, pipeline cards and the lead profile
- drag and drop that works with a mouse and with a finger (press and hold), onto pipeline columns, queue days and a drop bar
Usage: patch2.py in.html out.html   (refuses to run twice)"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
assert 'function placeDeal' not in s, 'already patched'
n = [0]
def rep(a, b, count=1):
    global s
    assert s.count(a) == count, 'expected %d, found %d: %s' % (count, s.count(a), a[:80])
    s = s.replace(a, b); n[0] += 1

# ---- lead cards: a real row with its own buttons, draggable
rep('return`<button class="row ${sel?\'sel\':\'\'}" data-act="openLead" data-id="${l.id}"><div class="t">',
    'return`<div class="row lrow ${sel?\'sel\':\'\'}" role="button" tabindex="0" data-dragl="${l.id}" data-act="openLead" data-id="${l.id}"><div class="t">')
rep('<span class="muted">${o?esc(o):\'Owner not found yet\'}</span></div></button>`}',
    '<span class="muted">${o?esc(o):\'Owner not found yet\'}</span></div>${leadActs(l.id)}</div>`}')

# ---- pipeline cards
rep('return`<button class="bc ${aging?\'aging\':\'\'}" draggable="true" data-drag="${id}" data-act="openDeal" data-id="${id}">',
    'return`<div class="bc ${aging?\'aging\':\'\'}" role="button" tabindex="0" draggable="false" data-drag="${id}" data-act="openDeal" data-id="${id}">')
rep('<em class="num">${om.note||om.pct+\'%\'}</em></div></div></button>`}',
    '<em class="num">${om.note||om.pct+\'%\'}</em><button class="bmv" data-movem="${id}" aria-label="Move ${esc(l.name)}">Move</button></div></div></div>`}')

# ---- pipeline columns and queue days become drop targets with their own keys
rep('return`<div class="col" data-drop="${drop}"><h4>', 'return`<div class="col" data-dropk="${k}"><h4>')
rep("...days.map(iso=>[dLabel(iso).replace(/^t/,'T'),ids.filter(id=>S.q[id]===iso)",
    "...days.map(iso=>[dLabel(iso).replace(/^t/,'T'),ids.filter(id=>S.q[id]===iso)")
rep('return`<div class="col" data-drop="build"><h4><span class="cd"></span><span>Queued</span>',
    'return`<div class="col" data-dropk="queued"><h4><span class="cd"></span><span>Queued</span>')
rep("${groups.map(([t,g])=>`<div class=\"qg\"><span>${t}</span><span class=\"num\">${g.length}/${S.std.sites}</span></div>${g.slice(0,6).map(bcard).join('')}${g.length>6?`<button class=\"more\" data-act=\"pipeOpenList\" data-s=\"build\">+${g.length-6} more</button>`:''}`).join('')}",
    "${groups.map(([t,g])=>{const iso=g.length&&S.q[g[0]]&&days.includes(S.q[g[0]])?S.q[g[0]]:'';return`<div class=\"qday\"${iso?` data-dropday=\"${iso}\"`:''}><div class=\"qg\"><span>${t}</span><span class=\"num\">${g.length}/${S.std.sites}</span></div>${g.slice(0,6).map(bcard).join('')}${g.length>6?`<button class=\"more\" data-act=\"pipeOpenList\" data-s=\"build\">+${g.length-6} more</button>`:''}</div>`}).join('')}")

# ---- lead profile: build now + move anywhere
rep("<div class=\"sec\"><h3>Reach them</h3>${doorsBlock(l)}</div>\n <div class=\"sec\"><h3>Why they are a target</h3>",
    "<div class=\"pmv\">${curPlace(l.id)==='lead'||curPlace(l.id)==='queued'?`<button class=\"pmb\" data-place=\"inbuild\" data-id=\"${l.id}\">Start building now</button>`:''}<button class=\"pmb\" data-movem=\"${l.id}\">Move to…</button><span class=\"muted\">Now in: ${PLACE_NAME[curPlace(l.id)]}</span></div>\n <div class=\"sec\"><h3>Reach them</h3>${doorsBlock(l)}</div>\n <div class=\"sec\"><h3>Why they are a target</h3>")

# ---- the mover, the Move menu, the card buttons
rep("function moveMenu(id){const d=D(id);modal(head(id,'Move this deal')+`<div class=\"list\">${[...STAGES.map(s=>s[0]),'lost'].map(s=>`<button class=\"row ${d.stage===s?'sel':''}\" data-act=\"moveTo\" data-id=\"${id}\" data-s=\"${s}\"><div class=\"t\">${STAGE_NAME[s]}</div></button>`).join('')}</div>`)}",
    r"""const PLACES=[['lead','Leads'],['queued','Queued'],['inbuild','In build'],['ready','Ready to send'],['sent','Sent'],['followup','Follow-up'],['offer','Offer out'],['closed','Customer'],['lost','Lost']],PLACE_NAME=Object.fromEntries(PLACES);
function curPlace(id){const d=S.deals[id];if(!d)return'lead';if(d.stage==='build')return d.step==='building'||d.step==='review'?'inbuild':d.step==='ready'?'ready':d.step==='queued'?'queued':'lead';return d.stage==='live'?'closed':d.stage}
function placeDeal(id,key,day){const l=LMAP[id];if(!l)return;qState();const cur=curPlace(id);closeModal();
 if(key===cur&&!(key==='queued'&&day&&S.q[id]!==day))return;
 if(key==='lead'){if(S.deals[id]){unqueueLead(id);const d=D(id);d.stage='build';d.step='lead';addEv(id,'stage','Moved back to Leads')}}
 else if(key==='queued'){const iso=day||S.q[id]||qNextOpen();if(S.deals[id]){const d=D(id);d.stage='build';d.step='lead'}queueLead(id,iso)}
 else{if(!S.deals[id]){queueLead(id,qNextOpen());delete S.q[id]}const d=D(id);
  if(key==='inbuild'){d.stage='build';d.step=d.vA?'review':'building';addEv(id,'stage','Build started')}
  else if((key==='ready'||key==='sent')&&!d.vA){d.stage='build';if(d.step!=='building'){d.step='building';addEv(id,'stage','Build started')}save();render();toast('Add the two versions first',l.name);return builtModal(id)}
  else if(key==='ready'){d.stage='build';d.step='ready';addEv(id,'stage','Marked ready to send')}
  else if(key==='sent'){if(d.stage==='build'){d.step='ready';save();render()}return sendModal(id)}
  else if(key==='followup'){d.stage='followup';if(!d.next)d.next=new Date(Date.now()+2*DAY).toISOString().slice(0,10);addEv(id,'stage','Moved to Follow-up')}
  else if(key==='offer'){save();return offerModal(id)}
  else if(key==='closed'){save();return closeModal2(id)}
  else if(key==='lost'){save();return lostModal(id)}}
 save();toast('Moved to '+PLACE_NAME[key]+(key==='queued'?' · '+dLabel(S.q[id]):''),l.name);const sc0=document.getElementById('sc'),y=sc0?sc0.scrollTop:0;render();const sc1=document.getElementById('sc');if(sc1)sc1.scrollTop=y}
function moveMenu(id){const cur=curPlace(id),l=LMAP[id];
 modal(`<h2>Move this business</h2><p class="sub">${esc(l.name)} · now in ${PLACE_NAME[cur]}</p><div class="mvl">${PLACES.map(([k,t])=>k==='queued'?`<div class="mvq"><div class="mvh"><span>Queued for a day</span>${cur==='queued'&&S.q[id]?`<em>${dLabel(S.q[id])}</em>`:''}</div><div class="mvd">${qDays().map(iso=>{const d=new Date(iso+'T12:00:00');return`<button class="qd${S.q&&S.q[id]===iso&&cur==='queued'?' on':''}" data-place="queued" data-day="${iso}" data-id="${id}"><span>${d.toLocaleDateString('en-US',{weekday:'short'})}</span><b class="num">${d.getDate()}</b><small class="num">${qCount(iso)}/${S.std.sites}</small></button>`}).join('')}</div></div>`:`<button class="mvr${cur===k?' on':''}" data-place="${k}" data-id="${id}"><span>${t}</span>${cur===k?'<em>Here now</em>':''}</button>`).join('')}</div>`)}
function leadActs(id){const p=curPlace(id);return`<div class="la">${p==='lead'?`<button class="lqb" data-place="queued" data-id="${id}">+ Queue</button>`:p==='queued'?`<button class="lqb" data-place="inbuild" data-id="${id}">Start build</button>`:`<span class="lst">${PLACE_NAME[p]}</span>`}<button class="lmv" data-movem="${id}">Move</button></div>`}
/* buttons that move things: handled before anything else sees the click */
document.addEventListener('click',e=>{const m=e.target.closest('[data-movem]');if(m){e.preventDefault();e.stopPropagation();moveMenu(m.dataset.movem);return}
 const p=e.target.closest('[data-place]');if(p){e.preventDefault();e.stopPropagation();placeDeal(p.dataset.id,p.dataset.place,p.dataset.day)}},true);
document.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.matches&&e.target.matches('[role=button][data-act]')){e.preventDefault();e.target.click()}});
/* drag and drop with a mouse or a finger (press and hold) */
(function(){let st=null,ghost=null,sup=false,timer=null,hov=null;const SEL='[data-drag],[data-dragl]';
 const under=(x,y)=>{const el=document.elementFromPoint(x,y);return el&&el.closest('[data-dropday],[data-dropk]')};
 function dock(lead){const el=document.createElement('div');el.id='ddock';el.innerHTML=`<span>Drop on a day to queue it</span>${qDays().map(iso=>`<div class="dd" data-dropday="${iso}"><b>${dLabel(iso,true)}</b><small class="num">${qCount(iso)}/${S.std.sites}</small></div>`).join('')}<div class="dd db" data-dropk="inbuild"><b>Start build</b><small>now</small></div>${lead?'':'<div class="dd" data-dropk="lead"><b>Back to Leads</b><small>unqueue</small></div>'}`;document.body.appendChild(el)}
 function begin(x,y){st.on=true;const r=st.el.getBoundingClientRect(),w=Math.min(r.width,300);ghost=st.el.cloneNode(true);ghost.removeAttribute('data-drag');ghost.removeAttribute('data-dragl');ghost.classList.add('dghost');ghost.style.width=w+'px';st.ox=Math.min(st.ox,w-20);document.body.appendChild(ghost);move(x,y);document.body.classList.add('dragging');st.el.classList.add('dsrc');dock(st.lead)}
 function move(x,y){st.lx=x;st.ly=y;ghost.style.transform=`translate(${x-st.ox}px,${y-st.oy}px) rotate(1.5deg)`;const t=under(x,y);if(t!==hov){if(hov)hov.classList.remove('dhov');hov=t;if(hov)hov.classList.add('dhov')}if(!st.raf)st.raf=requestAnimationFrame(edge)}
 function edge(){if(!st||!st.on)return;st.raf=0;const x=st.lx,y=st.ly;let moved=false;const b=document.querySelector('.board');
  if(b&&!st.lead){const r=b.getBoundingClientRect();if(x>Math.min(innerWidth,r.right)-80&&b.scrollLeft<b.scrollWidth-b.clientWidth-1){b.scrollLeft+=16;moved=true}else if(x<r.left+70&&b.scrollLeft>0){b.scrollLeft-=16;moved=true}}
  const sc=document.getElementById('sc');if(sc){if(y>innerHeight-140&&sc.scrollTop<sc.scrollHeight-sc.clientHeight-1){sc.scrollTop+=10;moved=true}else if(y<96&&sc.scrollTop>0){sc.scrollTop-=10;moved=true}}
  if(moved){const t=under(x,y);if(t!==hov){if(hov)hov.classList.remove('dhov');hov=t;if(hov)hov.classList.add('dhov')}st.raf=requestAnimationFrame(edge)}}
 function end(x,y,cancel){clearTimeout(timer);if(!st)return;const s=st;st=null;if(!s.on)return;const t=cancel?null:under(x,y);if(hov)hov.classList.remove('dhov');hov=null;if(ghost)ghost.remove();ghost=null;const dk=document.getElementById('ddock');if(dk)dk.remove();document.body.classList.remove('dragging');s.el.classList.remove('dsrc');sup=true;setTimeout(()=>sup=false,400);
  if(t)placeDeal(s.id,t.dataset.dropk||'queued',t.dataset.dropday)}
 document.addEventListener('pointerdown',e=>{if(e.button||st)return;const el=e.target.closest(SEL);if(!el||e.target.closest('[data-place],[data-movem],input,textarea,select'))return;const r=el.getBoundingClientRect();
  st={el,id:el.dataset.drag||el.dataset.dragl,lead:!!el.dataset.dragl,x:e.clientX,y:e.clientY,ox:e.clientX-r.left,oy:Math.min(e.clientY-r.top,60),pid:e.pointerId,touch:e.pointerType!=='mouse',on:false};
  if(st.touch){const x=e.clientX,y=e.clientY;timer=setTimeout(()=>{if(st&&!st.on){begin(x,y);try{navigator.vibrate&&navigator.vibrate(8)}catch(_){}}},380)}});
 document.addEventListener('pointermove',e=>{if(!st||e.pointerId!==st.pid)return;const far=Math.hypot(e.clientX-st.x,e.clientY-st.y);
  if(!st.on){if(st.touch){if(far>10){clearTimeout(timer);st=null}return}if(far<7)return;begin(e.clientX,e.clientY)}move(e.clientX,e.clientY)});
 document.addEventListener('pointerup',e=>{if(st&&e.pointerId===st.pid)end(e.clientX,e.clientY)});
 document.addEventListener('pointercancel',e=>{if(st&&e.pointerId===st.pid)end(0,0,true)});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&st)end(0,0,true)});
 document.addEventListener('touchmove',e=>{if(st&&st.on)e.preventDefault()},{passive:false});
 document.addEventListener('contextmenu',e=>{if(st&&st.touch)e.preventDefault()});
 document.addEventListener('dragstart',e=>{if(e.target.closest&&e.target.closest(SEL))e.preventDefault()},true);
 document.addEventListener('click',e=>{if(sup){sup=false;e.preventDefault();e.stopPropagation()}},true);
})();""")

rep("</style>",
    "\n/* Dec 10: move anything anywhere */\n"
    ".lrow,.bc{cursor:grab}[data-drag],[data-dragl]{-webkit-touch-callout:none;-webkit-user-select:none;user-select:none}\n"
    ".la{display:flex;align-items:center;gap:6px;margin-top:10px}\n"
    ".lqb,.lmv,.bmv{display:inline-flex;align-items:center;height:30px;padding:0 12px;border-radius:9px;font:inherit;font-size:12px;border:1px solid var(--line2);background:transparent;color:var(--text);cursor:pointer;white-space:nowrap}\n"
    ".lqb{background:var(--acc-t);border-color:rgba(61,123,255,.45);color:#AFC6FF;font-weight:600}.lqb:hover{background:#3D7BFF;color:#fff;border-color:transparent}\n"
    ".lmv,.bmv{color:var(--muted)}.lmv:hover,.bmv:hover{color:var(--text);border-color:var(--muted)}\n"
    ".bmv{height:24px;padding:0 9px;font-size:11px;margin-left:8px}.lst{font-size:12px;color:var(--muted);padding:0 4px}\n"
    ".pmv{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-top:12px}.pmb{display:inline-flex;align-items:center;height:38px;padding:0 15px;border-radius:10px;border:1px solid var(--line2);background:transparent;color:var(--text);font:inherit;font-size:13px;cursor:pointer}.pmb:hover{border-color:var(--muted)}.pmv .muted{font-size:12px}\n"
    ".mvl{display:grid;gap:8px;margin-top:14px}.mvr{display:flex;justify-content:space-between;align-items:center;width:100%;height:46px;padding:0 14px;border-radius:11px;border:1px solid var(--line);background:var(--s1);color:var(--text);font:inherit;font-size:14px;cursor:pointer}.mvr:hover{border-color:var(--line2)}.mvr.on{border-color:rgba(61,123,255,.6);background:var(--acc-t)}.mvr em,.mvh em{font-style:normal;font-size:12px;color:var(--muted)}\n"
    ".mvq{padding:10px 12px 12px;border-radius:11px;border:1px solid var(--line);background:var(--s1)}.mvh{display:flex;justify-content:space-between;font-size:14px;color:var(--text);margin-bottom:8px}.mvd{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:5px}.mvd .qd.on{border-color:rgba(61,123,255,.7);background:var(--acc-t)}\n"
    ".qday{display:grid;gap:8px;border-radius:12px}\n"
    ".dghost{position:fixed!important;left:0;top:0;z-index:9999;pointer-events:none;opacity:.96;max-height:170px;overflow:hidden;box-shadow:0 26px 60px -12px rgba(0,0,0,.95);border-color:rgba(61,123,255,.7)!important;transition:none!important;margin:0!important}\n"
    ".dsrc{opacity:.3}body.dragging{cursor:grabbing;-webkit-user-select:none;user-select:none}body.dragging *{cursor:grabbing!important}\n"
    "body.dragging .col[data-dropk]{outline:1px dashed rgba(61,123,255,.4);outline-offset:-1px}\n"
    ".dhov{background:var(--acc-t)!important;outline:2px solid rgba(61,123,255,.8)!important;outline-offset:-1px}\n"
    "#ddock{position:fixed;left:50%;transform:translateX(-50%);bottom:18px;z-index:9000;display:flex;gap:8px;align-items:center;padding:10px 12px;border-radius:16px;background:rgba(16,16,22,.97);border:1px solid var(--line2);box-shadow:0 26px 60px -10px rgba(0,0,0,.95);max-width:calc(100vw - 16px);overflow-x:auto}\n"
    "#ddock>span{font-size:12px;color:var(--muted);white-space:nowrap;padding:0 4px}#ddock .dd{min-width:62px;padding:8px 10px;border-radius:11px;border:1px dashed var(--line2);text-align:center;display:grid;gap:1px}#ddock .dd b{font-size:12.5px;color:var(--text);white-space:nowrap;font-weight:600}#ddock .dd small{font-size:10.5px;color:var(--muted)}#ddock .db{border-style:solid;border-color:rgba(61,123,255,.55)}\n"
    "@media (max-width:760px){#ddock{bottom:calc(84px + env(safe-area-inset-bottom));gap:5px;padding:8px}#ddock>span{display:none}#ddock .dd{min-width:44px;padding:7px 5px}.mvd{gap:3px}}\n"
    "@media (hover:hover) and (pointer:fine) and (min-width:900px){.board{grid-auto-flow:row;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));overflow-x:visible}}\n"
    "</style>")
open(dst, 'w', encoding='utf-8').write(s)
print('patched', n[0], 'edits;', len(s), 'chars')
