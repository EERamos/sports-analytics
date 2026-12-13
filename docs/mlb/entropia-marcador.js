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

function render(){const v=document.querySelector('input[name="es-view"]:checked').value;
 const cfg={league:[DATA.league,"entropy_bits",x=>x.toFixed(3)],
  cross:[DATA.by_cross,"entropy_bits",x=>x.toFixed(3)],
  delta:[DATA.by_delta,"delta_mean",x=>x.toFixed(3)]}[v];
 bars("#es-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="delta"?("lanzadores "+r.pitchers+" · cerrado "+r.entropy_close.toFixed(3)+" · paliza "+r.entropy_blow.toFixed(3))
   :("BIP "+num(r.bip)+" · tipos efectivos "+r.effective_types.toFixed(2)+" · "+r.top_type+" "+pct(r.top_share,1)+" · xwOBA "+r.xwoba.toFixed(3)));
 document.querySelector("#es-view-note").textContent={
  league:"Ganando por 5+: 3.041 bits (EP 4.00%); perdiendo por 5+: 2.791.",
  cross:"Paliza tardía 2.981 contra paliza temprana 2.820; cerrado tardío 2.774.",
  delta:"35 lanzadores con Δ: 21 estrechan y 13 abren en paliza."}[v];}
function renderTable(rows){document.querySelector("#es-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.bip)}</td><td class="num">${r.entropy_close.toFixed(3)}</td><td class="num">${r.entropy_blow.toFixed(3)}</td><td class="num">${r.delta_blow_minus_close.toFixed(3)}</td><td class="num">${r.xwoba_blow.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_entropy_score_diff.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#es-view-table",DATA.pitchers.filter(p=>p.delta_blow_minus_close!=null),renderTable,"delta_blow_minus_close");
 document.querySelectorAll('input[name="es-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#es-view-note").textContent="No se pudieron cargar los datos.";});
