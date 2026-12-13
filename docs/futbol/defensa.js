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
const sgn=(v,d=3)=>(v>=0?"+":"")+v.toFixed(d);

let DATA=null;
const NOTES={actions_per_100_opp_passes:"Acciones defensivas por cada 100 pases del rival: normaliza cuánto te atacan.",
mean_action_x:"x media de la acción (0=portería propia, 120=rival): más alto, defiende más lejos.",
block_rate_shots_faced:"Tiros sin penal recibidos que terminaron bloqueados.",
xg_conceded_per_match:"xG sin penales concedido por partido (StatsBomb)."};
function render(){const v=document.querySelector('input[name="df-view"]:checked').value;
 const rows=DATA.teams.slice().sort((a,b)=>b[v]-a[v]).slice(0,16);
 bars("#df-bars",rows,v,x=>v==="block_rate_shots_faced"?pct(x):x.toFixed(v==="xg_conceded_per_match"?3:1),
  r=>r.team,r=>`${r.matches} partidos · ${r.actions_per_match}/partido`);
 document.querySelector("#df-note").textContent=NOTES[v];}
function renderTable(rows){document.querySelector("#df-table tbody").innerHTML=rows.slice(0,25).map(r=>`<tr>
 <td class="player">${r.player}</td><td class="team-cell">${r.team}</td>
 <td class="num">${r.minutes}</td><td class="num">${r.actions_per90.toFixed(1)}</td>
 <td class="num">${r.pressures_per90.toFixed(1)}</td><td class="num">${r.tackles_interceptions_per90.toFixed(2)}</td>
 <td class="num">${r.blocks_per90.toFixed(2)}</td></tr>`).join("");}
fetch("../data/wc2022_defensive.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#df-table",d.players_min180,renderTable,"actions_per90");
 document.querySelectorAll('input[name="df-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#df-note").textContent="No se pudieron cargar los datos.";});
