/* ===== v1.4: world maps, merged sources view, map-first divides and bridges, paper cards, search, stories, background refresh ===== */
const GEO=A.geo||{}, WMAP=A.worldmap||null;
function geoOf(code){ if(!code) return null; const g=GEO[code]||GEO[String(code).toUpperCase()]||GEO[String(code).split('-')[0]]; return g?{lat:g.lat,lon:g.lon,name:g.name}:(GEO.MULTI||null); }
const PX=(lon,lat)=>[(lon+180)/360*1000,(90-lat)/180*500];

/* ---------- World map component (SVG, equirectangular) ---------- */
const REGIONS={world:[0,40,1000,380],europe:[420,55,260,150],asia:[560,70,400,200],americas:[60,40,440,300]};
class WorldMap{
  constructor(host,o={}){ this.host=host; this.o=o; this.region='world';
    host.classList.add('wmap'); host.innerHTML=`<svg viewBox="0 40 1000 380" role="img" aria-label="${esc(o.label||'World map')}"><g class="base"></g><g class="arcs"></g><g class="pts"></g><g class="lbls"></g></svg><div class="ui"><div class="btns"></div><span class="hint">${esc(o.hint||'tap a point')}</span></div>`;
    this.svg=host.querySelector('svg'); const base=this.svg.querySelector('.base');
    let g=''; for(let x=0;x<=1000;x+=1000/12) g+=`<line class="grid" x1="${x}" y1="0" x2="${x}" y2="500"/>`; for(let y=0;y<=500;y+=500/6) g+=`<line class="grid" x1="0" y1="${y}" x2="1000" y2="${y}"/>`;
    base.innerHTML=g+(WMAP?`<path class="land" d="${WMAP.land}"/>`:'');
    const btns=host.querySelector('.btns'); Object.keys(REGIONS).forEach(r=>{const b=document.createElement('button');b.className='btn';b.textContent=r[0].toUpperCase()+r.slice(1);b.setAttribute('aria-pressed',r===this.region);b.onclick=()=>this.view(r);btns.appendChild(b);});
    this.svg.addEventListener('click',e=>{const t=e.target.closest('[data-key]'); if(t&&o.onPick){ e.stopPropagation(); o.onPick(t.dataset.key,t); } });
    this.svg.addEventListener('pointerover',e=>{const t=e.target.closest('[data-key]'); if(t&&e.pointerType==='mouse'&&!pinned){ const h=cardFor(t.dataset.key)||(o.cardFor&&o.cardFor(t.dataset.key)); if(h) showCard(h,e.clientX,e.clientY,false); }});
    this.svg.addEventListener('pointerout',e=>{ if(e.target.closest('[data-key]')) softHide(); });
  }
  view(r){ this.region=r; this.svg.setAttribute('viewBox',REGIONS[r].join(' ')); this.host.querySelectorAll('.btns .btn').forEach(b=>b.setAttribute('aria-pressed',b.textContent.toLowerCase()===r)); }
  /* points: [{code|lat,lon, r, color, key, label, dim}] — points sharing a place spiral out so none hide another */
  render({points=[],arcs=[],labels=[]}={}){
    const seen={}; const P=points.map(p=>{const g=p.lat!=null?p:geoOf(p.code); if(!g) return null; const k=`${g.lat.toFixed(1)},${g.lon.toFixed(1)}`; const n=seen[k]=(seen[k]||0)+1; let [x,y]=PX(g.lon,g.lat); if(n>1){const a=n*2.4,rr=4+Math.sqrt(n)*3.2; x+=Math.cos(a)*rr; y+=Math.sin(a)*rr;} return {...p,x,y}; }).filter(Boolean);
    this.svg.querySelector('.pts').innerHTML=P.map(p=>`<circle class="pt ${p.dim?'dim':''}" data-key="${esc(p.key||'')}" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${p.r||3}" fill="${p.color||'#9fe6d6'}" stroke="#0a0f1e" stroke-width=".8"><title>${esc(p.title||'')}</title></circle>`).join('');
    this.svg.querySelector('.arcs').innerHTML=arcs.map(a=>{const ga=a.a.lat!=null?a.a:geoOf(a.a), gb=a.b.lat!=null?a.b:geoOf(a.b); if(!ga||!gb) return ''; const [x1,y1]=PX(ga.lon,ga.lat),[x2,y2]=PX(gb.lon,gb.lat); const d=Math.hypot(x2-x1,y2-y1); const cx=(x1+x2)/2, cy=(y1+y2)/2-Math.min(90,d*.28);
      return `<path class="arc ${a.dim?'dim':''}" data-key="${esc(a.key||'')}" d="M${x1.toFixed(1)} ${y1.toFixed(1)} Q${cx.toFixed(1)} ${cy.toFixed(1)} ${x2.toFixed(1)} ${y2.toFixed(1)}" stroke="${a.color||'#9fe6d6'}" stroke-width="${a.w||1.2}" stroke-opacity="${a.op||.7}"><title>${esc(a.title||'')}</title></path>`;}).join('');
    const maxL=this.host.clientWidth<560?6:14; this.svg.querySelector('.lbls').innerHTML=labels.slice(0,maxL).map(l=>{const g=l.lat!=null?l:geoOf(l.code); if(!g) return ''; const [x,y]=PX(g.lon,g.lat); return `<text class="lbl" x="${(x+6).toFixed(1)}" y="${(y-5).toFixed(1)}">${esc(l.text)}</text>`;}).join('');
  }
}
const PWHEX=Object.fromEntries(POWERS.map(p=>[p.k,p.hex]));
const colorOfCode=c=>PWHEX[c]||'#9fe6d6';

/* ---------- Story overlay (Instagram-style) ---------- */
let SOV=null;
function openStories(slides,o={}){ closeStories(); const ov=document.createElement('div'); ov.className='sov'; let i=0;
  const grad=o.colors||['#1f2a63','#0e5a6b'];
  ov.innerHTML=`<div class="sbox" role="dialog" aria-label="${esc(o.label||'Story')}" style="background:linear-gradient(160deg,${grad[0]},${grad[1]})"><div class="bars">${slides.map(()=>'<i><b></b></i>').join('')}</div><button class="x" aria-label="Close">×</button><div class="body"></div><div class="foot"></div><div class="tap l" aria-hidden="true"></div><div class="tap r" aria-hidden="true"></div></div>`;
  document.body.appendChild(ov); SOV=ov;
  const body=ov.querySelector('.body'), foot=ov.querySelector('.foot'), bars=[...ov.querySelectorAll('.bars i')];
  const show=n=>{ i=clamp(n,0,slides.length-1); const s=slides[i]; body.innerHTML=`${s.kick?`<div class="kick">${esc(s.kick)}</div>`:''}${s.big?`<div class="big">${esc(s.big)}</div>`:''}${s.line?`<div class="line">${esc(s.line)}</div>`:''}${s.bullets?`<ul class="sl">${s.bullets.map(b=>`<li>${esc(b)}</li>`).join('')}</ul>`:''}${s.sub?`<div class="sub">${esc(s.sub)}</div>`:''}${s.html||''}`;
    foot.innerHTML=(i===slides.length-1&&o.cta)?`<button class="cta">${esc(o.cta.label)}</button>`:`<span style="font:11px var(--f-mono);opacity:.7">${i+1} / ${slides.length} · tap right for next</span>`;
    const c=foot.querySelector('.cta'); if(c) c.onclick=()=>{closeStories(); o.cta.go&&o.cta.go();};
    bars.forEach((b,j)=>{b.classList.toggle('done',j<i); b.querySelector('b').style.width=j<i?'100%':(j===i?'100%':'0'); b.querySelector('b').style.transition=j===i?'width 6s linear':'none'; if(j===i){b.querySelector('b').style.width='0';requestAnimationFrame(()=>b.querySelector('b').style.width='100%');}}); };
  ov.querySelector('.x').onclick=closeStories; ov.querySelector('.tap.l').onclick=()=>show(i-1); ov.querySelector('.tap.r').onclick=()=>{ if(i<slides.length-1) show(i+1); else if(!o.cta) closeStories(); };
  ov.addEventListener('click',e=>{ if(e.target===ov) closeStories(); });
  ov._key=e=>{ if(e.key==='Escape') closeStories(); if(e.key==='ArrowRight') show(i+1); if(e.key==='ArrowLeft') show(i-1); }; document.addEventListener('keydown',ov._key);
  show(0); }
function closeStories(){ if(SOV){ document.removeEventListener('keydown',SOV._key); SOV.remove(); SOV=null; } }
const sents=t=>String(t||'').replace(/\s+/g,' ').match(/[^.!?]+[.!?]+(?=\s|$)|[^.!?]+$/g)||[];

/* ---------- Sources: Sky · Map · List, filters, sort ---------- */
const CATL={government:'Government',intergovernmental:'Intergovernmental',academic:'Academic',ngo:'NGO / think tank','data-platform':'Data platform',media:'State media','court-legal':'Courts & law'};
const CATC={government:'#6fa8ff',intergovernmental:'#9fe6d6',academic:'#cfd88a',ngo:'#f2c14e','data-platform':'#4fd6e8',media:'#6f7a96','court-legal':'#b6a7ff'};
const FS={view:'sky',ev:new Set(),cat:new Set(),cov:new Set(),lang:new Set(),sort:'ev'};
try{ Object.assign(FS,JSON.parse(localStorage.getItem('atlas.sources.v1')||'{}'),{ev:new Set(JSON.parse(localStorage.getItem('atlas.sources.v1')||'{}').ev||[]),cat:new Set(JSON.parse(localStorage.getItem('atlas.sources.v1')||'{}').cat||[]),cov:new Set(JSON.parse(localStorage.getItem('atlas.sources.v1')||'{}').cov||[]),lang:new Set(JSON.parse(localStorage.getItem('atlas.sources.v1')||'{}').lang||[])}); }catch(e){}
function saveFS(){ try{localStorage.setItem('atlas.sources.v1',JSON.stringify({view:FS.view,sort:FS.sort,ev:[...FS.ev],cat:[...FS.cat],cov:[...FS.cov],lang:[...FS.lang]}));}catch(e){} }
const _matchesBase=matches;
matches=function(s){ if(!_matchesBase(s)) return false; if(FS.ev.size&&!FS.ev.has(s.ev)) return false; if(FS.cat.size&&!FS.cat.has(s.cat)) return false; if(FS.cov.size&&![...FS.cov].every(c=>s.cov.includes(c))) return false; if(FS.lang.size&&!(s.lang||[]).some(l=>FS.lang.has(l))) return false; return true; };
let srcMap=null;
function renderSourceTools(){
  const host=$('#srcTools'); if(!host) return;
  const chip=(group,val,label,on,extra='')=>`<button class="chip mini" data-g="${group}" data-v="${esc(val)}" aria-pressed="${on}" ${extra}>${label}</button>`;
  const langs=[...new Set(S.flatMap(s=>s.lang||[]))].sort();
  host.innerHTML=`<div class="viewtabs" role="tablist">${[['sky','✦ Sky'],['map','◎ Map'],['list','☰ List']].map(([k,l])=>`<button class="chip" role="tab" data-view="${k}" aria-pressed="${FS.view===k}">${l}<span class="n">${k==='list'?S.filter(matches).length:''}</span></button>`).join('')}</div>
  <div class="filters">
   <div class="frow"><span class="flab">Evidence</span>${Object.entries(EV).map(([k,e])=>chip('ev',k,`<i class="dot" style="background:${e.hex}"></i> ${k} ${e.name.toLowerCase()}`,FS.ev.has(k))).join('')}</div>
   <div class="frow"><span class="flab">Who</span>${Object.entries(CATL).map(([k,l])=>chip('cat',k,`<i class="dot" style="background:${CATC[k]}"></i> ${l} <span class="n">${S.filter(s=>s.cat===k).length}</span>`,FS.cat.has(k))).join('')}</div>
   <div class="frow"><span class="flab">Covers</span>${POWERS.map(p=>chip('cov',p.k,`<i class="dot" style="background:${p.hex}"></i> ${p.k}`,FS.cov.has(p.k))).join('')}</div>
   <div class="frow"><span class="flab">Language</span>${langs.map(l=>chip('lang',l,l,FS.lang.has(l))).join('')}${(FS.ev.size||FS.cat.size||FS.cov.size||FS.lang.size)?`<button class="chip mini" data-g="clear">✕ clear filters</button>`:''}</div>
  </div>
  <div class="sortbar" ${FS.view==='list'?'':'hidden'}>Sort <select id="srcSort" aria-label="Sort sources"><option value="ev">by evidence class</option><option value="name">by name</option><option value="cat">by who publishes</option><option value="hq">by country</option><option value="cad">by cadence</option></select><span class="count-line">${S.filter(matches).length} of ${S.length}</span></div>`;
  host.querySelector('#srcSort').value=FS.sort;
  host.querySelector('#srcSort').onchange=e=>{FS.sort=e.target.value;saveFS();renderCat();};
  host.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{FS.view=b.dataset.view;saveFS();applySourceView();});
  host.querySelectorAll('[data-g]').forEach(b=>b.onclick=()=>{const g=b.dataset.g; if(g==='clear'){FS.ev.clear();FS.cat.clear();FS.cov.clear();FS.lang.clear();} else {const set=FS[g]; set.has(b.dataset.v)?set.delete(b.dataset.v):set.add(b.dataset.v);} saveFS(); renderSourceTools(); renderCat(); drawSourceMap(); });
}
function applySourceView(){ const v=FS.view; $('#skyWrap').hidden=v!=='sky'; $('#srcMapWrap').hidden=v!=='map'; $('#srcListWrap').hidden=v!=='list'; $('#detail').hidden=v==='list'; renderSourceTools(); if(v==='map') drawSourceMap(); if(v==='list') renderCat(); }
function drawSourceMap(){ const host=$('#srcMap'); if(!host||$('#srcMapWrap').hidden) return; if(!srcMap) srcMap=new WorldMap(host,{label:'Where each source is published',hint:'tap a point · colour = evidence class',onPick:k=>{select(k.split(':')[1]); nudgeTo('#detail');}});
  const rows=S.filter(matches); const pts=S.map(s=>({code:s.hq||'MULTI',r:rows.includes(s)?(s.id===selected?7:4.2):2.5,color:EV[s.ev].hex,key:'src:'+s.id,title:s.name,dim:!rows.includes(s)}));
  const counts={}; rows.forEach(s=>{const c=s.hq||'MULTI';counts[c]=(counts[c]||0)+1;}); const labels=Object.entries(counts).sort((a,b)=>b[1]-a[1]).slice(0,8).map(([c,n])=>({code:c,text:`${(GEO[c]||{}).name||c} ${n}`}));
  srcMap.render({points:pts,labels}); }
function nudgeTo(sel){ const p=document.querySelector(sel); if(!p) return; const r=p.getBoundingClientRect(); if(r.top>innerHeight-120||r.bottom<0) p.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'}); }
const _renderCat=renderCat;
renderCat=function(){ const rows=S.filter(matches); const key={ev:s=>'ABCDEF'.indexOf(s.ev),name:s=>s.name.toLowerCase(),cat:s=>s.cat||'',hq:s=>(GEO[s.hq]||{}).name||'zz',cad:s=>s.cad}[FS.sort]||(s=>0);
  rows.sort((a,b)=>{const x=key(a),y=key(b);return x<y?-1:x>y?1:a.name.localeCompare(b.name);});
  const host=$('#cat'); if(!host) return; host.className='srcgrid';
  host.innerHTML=rows.map(s=>`<div class="srccard" data-card="src:${s.id}" data-sel="${s.id}" style="border-left-color:${EV[s.ev].hex}"><b>${esc(s.name)}</b><div class="m"><span style="color:${EV[s.ev].hex}">${s.ev} ${EV[s.ev].name}</span><span style="color:${CATC[s.cat]||'#ccc'}">${CATL[s.cat]||s.cat||''}</span><span>${esc((GEO[s.hq]||{}).name||s.hq||'')}</span><span>${esc(s.cad)}</span></div><div class="w">${esc(s.watch)}</div><div class="m">${covHTML(s.cov)}</div></div>`).join('')||'<p style="color:var(--muted)">No sources match these filters.</p>';
  host.querySelectorAll('[data-sel]').forEach(el=>el.onclick=()=>{select(el.dataset.sel); FS.view='sky'; saveFS(); applySourceView(); nudgeTo('#detail');});
  const cl=$('#countLine'); if(cl) cl.textContent=`${rows.length} of ${S.length} sources`; const sb=$('#srcTools .count-line'); if(sb) sb.textContent=`${rows.length} of ${S.length}`; const tab=$('#srcTools [data-view="list"] .n'); if(tab) tab.textContent=rows.length; };

/* ---------- Bridges across divides: map first, concise cards, story overlay ---------- */
let divMap=null;
pairKey=b=>[...b.pair].sort().join('–');
function divideSides(b){ const sd=b.sides&&b.sides.length===2?b.sides:b.pair; const sorted=[...b.pair].sort(); return sorted[0]===b.pair[0]?sd:[sd[1],sd[0]]; }
const KINDI={'disaster-aid':'🆘','rescue':'🛟','statement':'🕊','cultural':'🎭','humanitarian':'🤝','economic':'💱','personal':'👤','institutional':'🏛'};
renderDivides=function(){ if(!BST.length) return; $('#sec-divides').hidden=false; $('#navDiv').hidden=false;
  const pairs=[...new Map(BST.map(b=>[pairKey(b),b])).values()];
  const host=$('#divMap'); if(!divMap) divMap=new WorldMap(host,{label:'Where people reached across a divide',hint:'tap a line to filter · thicker = more stories',onPick:k=>{ if(k.startsWith('pair:')){ divPair=divPair===k.slice(5)?'all':k.slice(5); renderDivides(); } }, cardFor:k=>{ if(!k.startsWith('pair:')) return null; const list=BST.filter(b=>pairKey(b)===k.slice(5)); const sd=divideSides(list[0]); return `<h4>${esc(sd[0])} – ${esc(sd[1])}</h4><p>${list.length} documented moment${list.length>1?'s':''}</p><p class="muted">${list.slice(0,3).map(b=>esc(b.title)).join(' · ')}</p>`; }});
  const arcs=pairs.map(b=>{const k=pairKey(b); const n=BST.filter(x=>pairKey(x)===k).length; const on=divPair==='all'||divPair===k; return {a:b.pair[0],b:b.pair[1],w:1+Math.sqrt(n)*1.6,color:on?'#9fe6d6':'#8e99b6',op:on?.85:.25,key:'pair:'+k,title:`${divideSides(b).join(' – ')}: ${n}`,dim:!on};});
  const cnt={}; BST.forEach(b=>b.pair.forEach(c=>{cnt[c]=(cnt[c]||0)+1;})); const codes=Object.keys(cnt).sort((a,b)=>cnt[b]-cnt[a]); const pts=codes.map(c=>({code:c,r:2.5+Math.sqrt(cnt[c])*1.3,color:'#e7ebf5',key:'',title:(GEO[c]||{}).name||c})); const labels=codes.map(c=>({code:c,text:(GEO[c]||{}).name||c}));
  const ab=$('#divAbout'); if(ab){ const full=ab.textContent||''; const first=sents(full)[0]||''; ab.innerHTML=`${esc(first.trim())} <details style="display:inline"><summary style="display:inline;cursor:pointer;color:var(--mint);font-size:13px">how stories are checked ▾</summary><span class="muted" style="display:block;margin-top:6px;font-size:13px;color:var(--muted)">${esc(full.slice(first.length).trim())}</span></details>`; }
  divMap.render({arcs,points:pts,labels});
  const shown=BST.filter(b=>divPair==='all'||pairKey(b)===divPair);
  $('#divPairs').innerHTML=[`<button class="chip mini" data-pair="all" aria-pressed="${divPair==='all'}">All ${BST.length}</button>`,...pairs.map(b=>{const k=pairKey(b),sd=divideSides(b),n=BST.filter(x=>pairKey(x)===k).length;return `<button class="chip mini" data-pair="${esc(k)}" aria-pressed="${divPair===k}">${esc(sd[0])} – ${esc(sd[1])}<span class="n">${n}</span></button>`;})].join('');
  $('#divStories').className='divcards';
  $('#divStories').innerHTML=shown.map(b=>{const sd=divideSides(b); const what=sents(b.what).slice(0,3); const fl=confOf(b.conf)[2];
    return `<article class="dcard" id="story-${esc(b.id)}"><div class="top"><span class="pairline"><i style="background:${colorOfCode(b.pair[0])}"></i>${esc(sd[0])} <i style="background:${colorOfCode(b.pair[1])}"></i>${esc(sd[1])}</span><span class="yr">${esc(b.year)}</span><span class="kindtag">${KINDI[b.kind]||'•'} ${esc(b.kind)}</span>${fl?`<span class="flag">${fl}</span>`:''}</div><h3>${esc(b.title)}</h3><ul>${what.map(s=>`<li>${esc(s.trim())}</li>`).join('')}</ul>${b.why_it_matters?`<div class="why">${esc(sents(b.why_it_matters)[0]||b.why_it_matters)}</div>`:''}<div class="acts"><button class="btn p" data-story="${esc(b.id)}">▶ Story</button>${(b.src||[]).slice(0,2).map(s=>`<a class="btn o" href="${esc(s.url)}" target="_blank" rel="noopener">${esc((s.label||'source').slice(0,28))}${(s.label||'').length>28?'…':''} ↗</a>`).join('')}${(b.src||[]).length>2?`<span class="tag">+${b.src.length-2} sources in story</span>`:''}</div></article>`;}).join('');
  $('#divStories').querySelectorAll('[data-story]').forEach(btn=>btn.onclick=()=>storyForBridge(BBY[btn.dataset.story]));
};
function storyForBridge(b){ const sd=divideSides(b); const what=sents(b.what); const slides=[
  {kick:`${sd[0]} – ${sd[1]} · ${b.year}`,big:KINDI[b.kind]||'🕊',line:b.title,sub:b.who?`Who: ${b.who}`:''},
  {kick:'What happened',bullets:what.slice(0,4).map(s=>s.trim())},
  ...(what.length>4?[{kick:'What happened · more',bullets:what.slice(4,8).map(s=>s.trim())}]:[]),
  ...(b.why_it_matters?[{kick:'Why it matters',line:sents(b.why_it_matters)[0]||b.why_it_matters,sub:sents(b.why_it_matters).slice(1).join(' ')}]:[]),
  ...(b.note?[{kick:'Caveats',bullets:sents(b.note).slice(0,4).map(s=>s.trim())}]:[]),
  {kick:'Sources',line:`${(b.src||[]).length} primary source${(b.src||[]).length===1?'':'s'}`,html:`<div class="links">${(b.src||[]).map(s=>`<a href="${esc(s.url)}" target="_blank" rel="noopener">↗ ${esc(s.label||s.url)}</a>`).join('')}</div>`}];
  openStories(slides,{label:b.title,colors:[colorOfCode(b.pair[0])+'cc',colorOfCode(b.pair[1])+'99']}); }

/* ---------- Bridges: map beside the matrix ---------- */
let brMap=null;
const _renderBridges=renderBridges;
renderBridges=function(){ _renderBridges(); const host=$('#brMap'); if(!host) return;
  if(!brMap) brMap=new WorldMap(host,{label:'Bridge people: where they came from and where they worked',hint:'tap a line = that pair',onPick:k=>{ if(k.startsWith('pair:')){ const [a,b]=k.slice(5).split('>'); cell=[a,b]; renderBridges(); } }, cardFor:k=>{ if(!k.startsWith('pair:')) return null; const [a,b]=k.slice(5).split('>'); const v=val(a,b); return `<h4>${PW[a].name} → ${PW[b].name}</h4><p>${v==null?'pending':big(v)} ${metric==='curated'?'documented people':metric==='nobel'?'Nobel laureates':'people living there'}</p>`; }});
  const arcs=[]; POWERS.forEach(a=>POWERS.forEach(b=>{ if(a.k===b.k) return; const v=val(a.k,b.k); if(!v) return; const on=!cell||(cell[0]===a.k&&cell[1]===b.k); arcs.push({a:a.k,b:b.k,w:.8+Math.log(1+v)*(metric==='curated'?.9:.35),color:a.hex,op:on?.8:.15,key:`pair:${a.k}>${b.k}`,title:`${a.name} → ${b.name}: ${big(v)}`,dim:!on}); }));
  brMap.render({arcs,points:POWERS.map(p=>({code:p.k,r:6,color:p.hex,key:'power:'+p.k,title:p.name})),labels:POWERS.map(p=>({code:p.k,text:p.k}))}); };

/* ---------- Live pulse: paper cards, satellite purposes ---------- */
function pulseExtras(){ const P=live('openalex'); const cards=[...document.querySelectorAll('#pulse .pcard')];
  const byTitle=t=>cards.find(c=>(c.querySelector('h3')||{}).textContent===t);
  const oa=byTitle('Co-authored papers by pair');
  if(oa&&P){ const last=String(NOW_YEAR-1); const pairs=Object.entries(P.pairs).map(([k,s])=>{const [a,b]=k.split('-');const cur=s[last]??Object.values(s).slice(-1)[0];const f=((P.fields||{})[k]||[])[0];return {k,a,b,cur,f};}).sort((x,y)=>y.cur-x.cur);
    const body=oa.querySelector('div'); body.outerHTML=`<div class="pairgrid">${pairs.map(p=>`<button class="pcell" data-pair="${p.k}"><span class="nm">${pdot(p.a)}${p.a} – ${pdot(p.b)}${p.b}</span><b>${big(p.cur)}</b><span class="fld">${p.f?esc(p.f.field):`${last} papers`}</span></button>`).join('')}</div><p class="src">${last} co-authored papers. Tap a pair for its fields, top papers and map.${P.papers?'':' Paper lists arrive with the next data run.'}</p>`;
    oa.querySelectorAll('[data-pair]').forEach(b=>b.onclick=()=>openPairStory(b.dataset.pair)); }
  const sat=byTitle('Active satellites by owner'); const SP=live('satcat');
  if(sat&&SP&&SP.purpose){ const CATS2=['communications','navigation','earth-observation','science','military','stations','other']; const CC2={communications:'#4fd6e8',navigation:'#f2c14e','earth-observation':'#57d68d',science:'#b6a7ff',military:'#ff6e5a',stations:'#e7ebf5',other:'#5a6684'};
    const ks=Object.keys(SP.purpose).filter(k=>PW[k]).sort((x,y)=>Object.values(SP.purpose[y]).reduce((s,v)=>s+v,0)-Object.values(SP.purpose[x]).reduce((s,v)=>s+v,0));
    const html=`<div style="display:grid;gap:6px">${ks.map(k=>{const d=SP.purpose[k];const tot=Object.values(d).reduce((s,v)=>s+v,0)||1;return `<div class="stack"><span>${pdot(k)} ${PW[k].name}</span><div class="bar">${CATS2.map(c=>d[c]?`<i style="width:${d[c]/tot*100}%;background:${CC2[c]}" title="${c}: ${d[c]}"></i>`:'').join('')}</div><span class="n">${big(tot)}</span></div>`;}).join('')}</div><div class="leg">${CATS2.map(c=>`<span><i style="background:${CC2[c]}"></i>${c.replace('-',' ')}</span>`).join('')}</div><p class="src">What each power's active satellites are for, from CelesTrak's group lists. "Other" = not in any purpose list.</p>`;
    const first=sat.querySelector('div'); if(first) first.outerHTML=html; } }
function openPairStory(k){ const P=live('openalex'); const [a,b]=k.split('-'); const s=P.pairs[k]||{}; const years=Object.keys(s).filter(y=>+y<NOW_YEAR).sort(); const last=years[years.length-1]; const first=years[0];
  const fields=((P.fields||{})[k]||[]).slice(0,6); const papers=((P.papers||{})[k]||[]); let sortBy='cited';
  const mapHost=document.createElement('div'); const mini=new WorldMap(mapHost,{label:`${PW[a].name} – ${PW[b].name}`,hint:''}); mini.render({arcs:[{a,b,w:3,color:'#fff',op:.9}],points:[{code:a,r:6,color:PW[a].hex},{code:b,r:6,color:PW[b].hex}],labels:[{code:a,text:PW[a].name},{code:b,text:PW[b].name}]}); mapHost.querySelector('.ui').remove();
  const chg=s[first]?Math.round((s[last]-s[first])/s[first]*100):null;
  const slides=[{kick:`${PW[a].name} – ${PW[b].name}`,big:big(s[last]),line:`co-authored papers in ${last}`,sub:chg!=null?`${chg>=0?'+':''}${chg}% since ${first}`:'',html:mapHost.outerHTML},
    {kick:'Top fields, last 3 years',html:fields.length?`<div style="display:grid;gap:6px">${fields.map(f=>`<div class="stack" style="grid-template-columns:minmax(0,1fr) 60px"><span style="font-size:14px">${esc(f.field)}</span><span class="n">${big(f.count)}</span></div>`).join('')}</div>`:'<div class="sub">Field breakdown arrives with the next data run.</div>'},
    {kick:'Most-cited recent papers',html:papers.length?`<div id="paperTable"></div>`:'<div class="sub">Paper list arrives with the next data run.</div>'}];
  openStories(slides,{label:`${a}–${b} research`,colors:[PW[a].hex+'bb',PW[b].hex+'99'],cta:{label:'Open OpenAlex ↗',go:()=>open(`https://openalex.org/works?filter=authorships.institutions.country_code:${a==='UK'?'GB':a},authorships.institutions.country_code:${b==='UK'?'GB':b}`,'_blank')}});
  const draw=()=>{ const t=document.getElementById('paperTable'); if(!t) return; const rows=[...papers].sort((x,y)=>sortBy==='cited'?y.cited-x.cited:sortBy==='year'?y.year-x.year:String(x.field).localeCompare(String(y.field)));
    t.innerHTML=`<table class="ptable"><tr>${[['title','Paper'],['field','Field'],['year','Year'],['cited','Cited']].map(([k,l])=>`<th data-s="${k}" ${sortBy===k?'aria-sort="descending"':''}>${l}</th>`).join('')}</tr>${rows.map(p=>`<tr><td><a href="${esc(p.url)}" target="_blank" rel="noopener" style="color:#fff">${esc(p.title)}</a></td><td style="font-size:12px;opacity:.85">${esc(p.field||'')}</td><td class="n">${p.year}</td><td class="n">${big(p.cited)}</td></tr>`).join('')}</table>`;
    t.querySelectorAll('th[data-s]').forEach(th=>th.onclick=()=>{ if(th.dataset.s!=='title'){sortBy=th.dataset.s;draw();} }); };
  const obs=new MutationObserver(()=>draw()); if(SOV) obs.observe(SOV.querySelector('.body'),{childList:true}); draw(); }
const _renderPulse=renderPulse; renderPulse=function(){ _renderPulse(); pulseExtras(); };

/* ---------- Search: zero-token, as you type, every text on the site ---------- */
const IDX=A.index||[], SYN=A.synonyms||{};
const qnorm=s=>String(s||'').toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g,'');
const toks=s=>qnorm(s).split(/[^a-z0-9\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]+/).filter(Boolean);
function expand(ts){ const out=new Set(ts); ts.forEach(t=>(SYN[t]||[]).forEach(x=>out.add(qnorm(x)))); return [...out]; }
function fuzzy(a,b){ if(a===b) return 1; if(b.startsWith(a)) return .9; if(a.length>=5&&b.length>=5){ let d=0; const L=Math.min(a.length,b.length); for(let i=0;i<L;i++) if(a[i]!==b[i]) d++; d+=Math.abs(a.length-b.length); if(d<=1) return .7; } return 0; }
function searchIndex(q){ const qt=expand(toks(q)); if(!qt.length) return []; const out=[];
  for(const it of IDX){ let score=0, hitAll=true; for(const t of qt){ let best=0; for(const w of it.tt){ const f=fuzzy(t,w); if(f>best) best=f*2; if(best>=2) break; } if(best<1.2) for(const w of it.tx){ const f=fuzzy(t,w); if(f>best) best=f; if(best>=1) break; } if(!best){hitAll=false;break;} score+=best; }
    if(hitAll) out.push({it,score:score+(it.boost||0)}); }
  return out.sort((x,y)=>y.score-x.score).slice(0,24); }
const KINDLAB={src:'Sources',ch:'Channels',project:'Joint projects',person:'Bridge people',peace:'Peace Lab',bridge:'Across divides',word:'Words for peace',panel:'Sections'};
function goHit(it){ hideCard(); closeStories(); const [kind,id]=it.key.split(':'); const sec=it.p; if(sec) goTo(sec,true);
  if(kind==='src'){ select(id); FS.view='sky'; saveFS(); applySourceView(); nudgeTo('#detail'); }
  else if(kind==='bridge'){ divPair='all'; renderDivides(); const el=document.getElementById('story-'+id); if(el){ el.scrollIntoView({block:'center',behavior:reduce?'auto':'smooth'}); el.style.outline='2px solid var(--mint)'; setTimeout(()=>el.style.outline='',2500); } }
  else if(kind==='peace'){ if(typeof selectPeace==='function') selectPeace(id); nudgeTo('#labPanel'); }
  else if(kind==='ch'){ const row=document.querySelector(`.ch[data-card="ch:${CSS.escape(id)}"]`); const c=CHANNELS.find(x=>x.id===id); if(c){ dyad=c.dyad; renderDyad(); } const r2=document.querySelector(`.ch[data-card="ch:${CSS.escape(id)}"]`); if(r2){ r2.classList.add('open'); r2.scrollIntoView({block:'center',behavior:reduce?'auto':'smooth'}); } }
  else if(kind==='person'||kind==='project'){ WEB.sel=it.key; web.counts=null; nudgeTo('#webSide'); }
  else if(kind==='panel'){ /* already there */ }
  else { const h=cardFor(it.key); if(h) showCard(h,innerWidth/2,120,true); } }
function mountSearch(){ const box=document.createElement('div'); box.className='fsearch'; box.innerHTML=`<button class="ico" aria-label="Search the atlas">🔎</button><input id="gq" type="search" placeholder="Search everything… e.g. uranium, Rotblat, Indus" aria-label="Search the atlas" autocomplete="off"><button class="cls" aria-label="Close search">✕</button>`;
  const res=document.createElement('div'); res.className='sres'; res.hidden=true; res.setAttribute('role','listbox'); document.body.append(box,res);
  const inp=box.querySelector('#gq'); let hits=[],sel=-1,T=null;
  const openS=()=>{box.classList.add('open'); setTimeout(()=>inp.focus(),60);}; const closeS=()=>{box.classList.remove('open'); res.hidden=true; inp.value=''; hits=[]; };
  box.querySelector('.ico').onclick=()=>box.classList.contains('open')?inp.focus():openS(); box.querySelector('.cls').onclick=closeS;
  const paint=()=>{ if(!inp.value.trim()){res.hidden=true;return;} res.hidden=false; if(!hits.length){ res.innerHTML=`<div class="none">No matches for “${esc(inp.value)}”.<span>Try a country, a person, a treaty, or a word like “satellite”.</span><a class="btn o" target="_blank" rel="noopener" href="${REPO}/issues/new?labels=search-gap&title=${encodeURIComponent('[search gap] '+inp.value.trim())}&body=${encodeURIComponent('I searched for: '+inp.value.trim()+'\nI expected to find: ')}">Tell us what you expected</a></div>`; logGap(inp.value); return; }
    const groups={}; hits.forEach((h,i)=>{(groups[h.it.k]=groups[h.it.k]||[]).push([h,i]);}); const q=toks(inp.value);
    const hl=t=>{let s=esc(t); q.forEach(w=>{ if(w.length<2) return; s=s.replace(new RegExp('('+w.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+')','ig'),'<mark>$1</mark>'); }); return s;};
    res.innerHTML=Object.entries(groups).map(([k,arr])=>`<div class="grp">${KINDLAB[k]||k}</div>`+arr.map(([h,i])=>`<button class="hit ${i===sel?'sel':''}" data-i="${i}" role="option"><span class="ht">${hl(h.it.t)}</span><span class="hs">${hl(h.it.s||'')}</span></button>`).join('')).join('');
    res.querySelectorAll('.hit').forEach(b=>b.onclick=()=>{ goHit(hits[+b.dataset.i].it); logQuery(inp.value,hits[+b.dataset.i].it.key); closeS(); }); };
  inp.addEventListener('input',()=>{ clearTimeout(T); T=setTimeout(()=>{ hits=searchIndex(inp.value); sel=hits.length?0:-1; paint(); },70); });
  inp.addEventListener('keydown',e=>{ if(e.key==='Escape') closeS(); if(e.key==='ArrowDown'){sel=Math.min(hits.length-1,sel+1);paint();e.preventDefault();} if(e.key==='ArrowUp'){sel=Math.max(0,sel-1);paint();e.preventDefault();} if(e.key==='Enter'&&hits[sel]){ goHit(hits[sel].it); logQuery(inp.value,hits[sel].it.key); closeS(); } });
  document.addEventListener('keydown',e=>{ if(e.key==='/'&&!e.target.matches('input,textarea,select,[contenteditable]')){ e.preventDefault(); openS(); } });
  document.addEventListener('pointerdown',e=>{ if(!box.contains(e.target)&&!res.contains(e.target)&&box.classList.contains('open')&&!inp.value) closeS(); }); }
function logGap(q){ try{const k='atlas.searchgaps.v1';const m=JSON.parse(localStorage.getItem(k)||'{}');m[qnorm(q).slice(0,60)]=(m[qnorm(q).slice(0,60)]||0)+1;localStorage.setItem(k,JSON.stringify(m));}catch(e){} }
function logQuery(q,key){ try{const k='atlas.searchlog.v1';const m=JSON.parse(localStorage.getItem(k)||'[]');m.push([qnorm(q).slice(0,60),key,Date.now()]);localStorage.setItem(k,JSON.stringify(m.slice(-200)));}catch(e){} }

/* ---------- Background refresh: new numbers slide in, your place is never lost ---------- */
const REFRESH_MS=20*60*1000; let lastBuilt=A.built_at, refT=null;
async function refreshData(){ try{ const r=await fetch('data.json?t='+Date.now(),{cache:'no-store'}); if(!r.ok) return; const d=await r.json(); if(!d||d.built_at===lastBuilt) return;
    if(d.version&&A.version&&d.version!==A.version){ showRefPill(`New version of the atlas is ready`,'Reload',()=>location.reload()); }
    A.live=d.live||A.live; A.health=d.health||A.health; A.links=d.links||A.links; lastBuilt=d.built_at;
    try{ renderPulse(); }catch(e){} try{ renderHealth(); }catch(e){} try{ renderBridges(); }catch(e){} try{ web.counts=null; }catch(e){}
    showRefPill(`Numbers updated · ${fmtDate(d.built_at)}`,null,null,4000);
  }catch(e){ /* offline or not deployed with data.json: stay quiet */ } }
function showRefPill(text,btn,fn,ttl){ let p=$('#refpill'); if(!p){ p=document.createElement('div'); p.id='refpill'; p.className='refpill'; document.body.appendChild(p); } p.hidden=false; p.innerHTML=`<span>${esc(text)}</span>${btn?`<button>${esc(btn)}</button>`:'<button aria-label="Dismiss">✕</button>'}`; p.querySelector('button').onclick=()=>{ p.hidden=true; fn&&fn(); }; if(ttl) setTimeout(()=>{p.hidden=true;},ttl); }
function startRefresh(){ if(!/^https?:/.test(location.protocol)) return; refT=setInterval(refreshData,REFRESH_MS); document.addEventListener('visibilitychange',()=>{ if(document.visibilityState==='visible') refreshData(); }); }

/* ---------- boot of the extras ---------- */
applySourceView(); drawSourceMap(); mountSearch(); startRefresh();
if(typeof renderDivides==='function'&&BST.length) renderDivides();
renderBridges(); renderPulse();
