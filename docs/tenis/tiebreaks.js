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

const VIEWS={margin:"Cuota por puntos del perdedor del tiebreak (paréntesis del marcador).",
 calib:"Observado menos esperado por decil de probabilidad saque/resto: el modelo es tímido en los extremos.",
 context:"Cuota de tiebreaks extendidos (>7 puntos del ganador) por contexto y superficie."};
function render(){const v=document.querySelector('input[name="tb-view"]:checked').value;
 if(v==="margin"){bars("#tb-bars",DATA.margin_distribution,"share",x=>pct(x),r=>r.group,r=>`${r.n} tiebreaks`);}
 else if(v==="calib"){const rows=DATA.calibration_deciles.map(r=>({...r,gap:r.observed-r.expected}));
  bars("#tb-bars",rows,"gap",x=>sgn(100*x,1)+" pp",r=>r.group,r=>`esperado ${pct(r.expected)} · observado ${pct(r.observed)} · n=${r.n}`);}
 else{const rows=[...DATA.contexts,...DATA.by_surface];
  bars("#tb-bars",rows,"extended_pct",x=>pct(x),r=>r.group,r=>`${r.n} tiebreaks · perdedor ${r.mean_loser_pts} pts de media`);}
 document.querySelector("#tb-view-note").textContent=VIEWS[v];}
function renderTable(rows){document.querySelector("#tb-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${r.tiebreaks}</td>
 <td class="num">${pct(r.win_pct)}</td><td class="num">${pct(r.expected_pct)}</td>
 <td class="num">${sgn(r.residual_per100,1)}</td><td class="num">${sgn(r.residual_per100_shrunk,1)}</td></tr>`).join("");}
fetch("../data/atp_tiebreak_deep.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#tb-table",d.players_min40,renderTable,"residual_per100_shrunk");
 document.querySelectorAll('input[name="tb-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#tb-view-note").textContent="No se pudieron cargar los datos.";});
