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

function render(){const v=document.querySelector('input[name="ce-view"]:checked').value;
 const rows=v==="origen"?DATA.by_origin:v==="dy"?DATA.by_dy:DATA.comparison;
 bars("#ce-bars",rows,"xt_per_attempt",x=>x.toFixed(4),r=>r.group,r=>"n="+num(r.n)+" · completo "+pct(r.complete_pct)+" · tiro "+pct(r.shot_after_pct));
 document.querySelector("#ce-view-note").textContent=v==="origen"?"Origen 70–100: 0.0032 xT/intento; 100+: ~0 con 50.00% completos.":v==="dy"?"|Δy| 40–55: 0.0026; 55+: 0.0021 con 62.91% completos.":"Estricto 0.0018 contra 0.0084 del ancho que no cruza de tercio a tercio.";}
function renderTable(rows){document.querySelector("#ce-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.n}</td><td class="num">${r.switches_per_match.toFixed(2)}</td><td class="num">${pct(r.complete_pct)}</td><td class="num">${r.xt_per_attempt.toFixed(4)}</td></tr>`).join("");}
fetch("../data/wc2022_switch_full.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ce-table",DATA.teams,renderTable,"n");
 document.querySelectorAll('input[name="ce-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ce-view-note").textContent="No se pudieron cargar los datos.";});
