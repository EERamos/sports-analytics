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

function render(){const v=document.querySelector('input[name="ar-view"]:checked').value;
 const rows=DATA.referees.slice();
 if(v==="cards"){rows.sort((a,b)=>b.cards_per_100_fouls-a.cards_per_100_fouls);
  bars("#ar-bars",rows,"cards_per_100_fouls",x=>x.toFixed(1),r=>r.referee,
   r=>`${r.matches} partidos · ${r.cards} tarjetas`);
  document.querySelector("#ar-view-note").textContent="Tarjetas (falta + conducta) por 100 faltas pitadas, por árbitro.";return;}
 if(v==="residual"){rows.sort((a,b)=>b.residual_per_match-a.residual_per_match);
  bars("#ar-bars",rows,"residual_per_match",x=>sgn(x,1),r=>r.referee,
   r=>`${r.matches} partidos · ${r.fouls_per_match} faltas/partido`);
  document.querySelector("#ar-view-note").textContent="Faltas por partido por encima de lo esperado según los demás partidos de ambos equipos (leave-one-out).";return;}
 bars("#ar-bars",rows,"fouls_per_match_shrunk",x=>x.toFixed(1),r=>r.referee,
  r=>`${r.matches} partidos · crudo ${r.fouls_per_match}`);
 document.querySelector("#ar-view-note").textContent="Faltas por partido encogidas hacia la media del torneo (27.7) con prior de 3 partidos.";}
function renderTable(rows){document.querySelector("#ar-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.team}</td><td class="num">${r.matches}</td>
 <td class="num">${r.fouls_per_match}</td><td class="num">${r.fouls_won_per_match}</td>
 <td class="num">${r.cards}</td><td class="num">${r.cards_per_100_fouls}</td>
 <td class="num">${r.penalties_conceded}</td></tr>`).join("");}
fetch("../data/wc2022_referee_fouls.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ar-table",d.teams,renderTable,"fouls_per_match");
 document.querySelectorAll('input[name="ar-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ar-view-note").textContent="No se pudieron cargar los datos.";});
