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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;

function render(){const v=document.querySelector('input[name="sf-view"]:checked').value;
 const surf=DATA.by_surface.find(s=>s.surface===v);
 const rows=[...surf.top,...surf.bottom];
 bars("#sf-bars",rows,"resid_shrunk",x=>sgn(x,1),r=>r.player,
  r=>`${r.matches} partidos · ${r.wins} victorias vs ${r.expected_wins} esperadas`);
 const sh=surf.split_half;
 document.querySelector("#sf-view-note").textContent=
  `${surf.surface_es}: residuo por 100 partidos contra el Elo general, encogido (mín. ${surf.min_matches} partidos). Persistencia split-half r=${sh.r} (${sh.players} jugadores).`;}
function renderTable(rows){document.querySelector("#sf-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${r.clay_matches}</td>
 <td class="num">${r.hard_matches}</td><td class="num">${sgn(r.clay_shrunk)}</td>
 <td class="num">${sgn(r.hard_shrunk)}</td>
 <td class="num">${sgn(r.clay_minus_hard_shrunk)}</td></tr>`).join("");}
fetch("../data/atp_surface_specialization.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sf-table",d.clay_minus_hard,renderTable,"clay_minus_hard_shrunk");
 document.querySelectorAll('input[name="sf-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sf-view-note").textContent="No se pudieron cargar los datos.";});
