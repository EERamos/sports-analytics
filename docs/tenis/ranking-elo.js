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

function render(){const v=document.querySelector('input[name="rk-view"]:checked').value;
 const rows=(v==="gap"?DATA.disagree_by_gap:DATA.disagree_by_surface.filter(r=>r.n>=100))
  .map(r=>({...r,edge:r.elo_pick_win_pct-0.5}));
 bars("#rk-bars",rows,"edge",x=>pct(x+0.5),r=>r.group,r=>r.n.toLocaleString("es")+" desacuerdos");
 document.querySelector("#rk-view-note").textContent=v==="gap"?"Gana el pick del Elo según el tamaño de la brecha: solo 150+ es señal.":"Por superficie (100+ desacuerdos): en arcilla el Elo pierde el desacuerdo.";}
function renderTable(rows){document.querySelector("#rk-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${r.atp_rank_last}</td>
 <td class="num">${r.elo}</td><td class="num">${r.elo_rank_active}</td>
 <td class="num">${sgn(r.gap,0)}</td><td class="num">${r.recent_matches}</td></tr>`).join("");}
fetch("../data/atp_rank_vs_elo.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#rk-table",d.players,renderTable,"gap");
 document.querySelectorAll('input[name="rk-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#rk-view-note").textContent="No se pudieron cargar los datos.";});
