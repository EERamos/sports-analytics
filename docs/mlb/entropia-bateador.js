"use strict";
function bars(el,rows,key,fmt,nameFn,subFn){const vals=rows.map(r=>r[key]).filter(v=>v!=null);
 const lo=Math.min(0,...vals),hi=Math.max(0,...vals),span=hi-lo||1;
 document.querySelector(el).innerHTML=rows.map(r=>{const v=r[key];
  const left=((Math.min(0,v)-lo)/span)*100,width=(Math.abs(v)/span)*100;
  return `<div class="bar-row"><span class="bar-name">${nameFn(r)}<span class="bar-team">${subFn(r)}</span></span>
  <span class="bar-track"><span class="bar-fill${v<0?" neg":""}" style="left:${left}%;width:${width}%"></span>
  ${lo<0?`<span class="bar-zero" style="left:${((0-lo)/span)*100}%"></span>`:""}</span>
  <span class="bar-val">${fmt(v)}</span></div>`;}).join("");}
function sortable(tableSel,rows,render,defaultKey){let key=defaultKey,dir=-1;
 const draw=()=>render(rows.slice().sort((a,b)=>dir*(((a[key]??-Infinity))-((b[key]??-Infinity)))));
 document.querySelectorAll(tableSel+" th.sortable").forEach(th=>{th.addEventListener("click",()=>{
  if(key===th.dataset.key)dir*=-1;else{key=th.dataset.key;dir=-1;}draw();});});draw();}
const pct=(v,d=1)=>(100*v).toFixed(d)+"%";
const num=v=>Math.round(v).toLocaleString("es");
let DATA=null;
function render(){const v=document.querySelector('input[name="eb-view"]:checked').value;
 if(v==="corr"){bars("#eb-bars",DATA.correlations,"r",x=>x.toFixed(3),r=>r.group,r=>r.batters+" bateadores");}
 else{bars("#eb-bars",DATA.by_entropy,"xwoba",x=>x.toFixed(3),r=>r.group,
   r=>r.batters+" bateadores · BIP "+num(r.bip)+" · hard-hit "+pct(r.hard_pct,2));}
 document.querySelector("#eb-view-note").textContent={
  bands:"xwOBA 0.339 (<2.65 bits) → 0.387 (2.85+).",
  corr:"Entropía-xwOBA r=0.248; split-half r=0.557."}[v];}
function renderTable(rows){document.querySelector("#eb-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.bip)}</td><td class="num">${r.entropy_bip.toFixed(3)}</td><td class="num">${r.effective_types.toFixed(2)}</td><td class="num">${pct(r.top_share,2)} ${r.top_type}</td><td class="num">${r.xwoba.toFixed(3)}</td><td class="num">${pct(r.hard_pct,2)}</td></tr>`).join("");}
fetch("../data/mlb_batter_entropy_bip.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#eb-table",DATA.batters,renderTable,"entropy_bip");
 document.querySelectorAll('input[name="eb-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#eb-view-note").textContent="No se pudieron cargar los datos.";});
