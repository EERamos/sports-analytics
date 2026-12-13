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

function render(){const v=document.querySelector('input[name="hz-view"]:checked').value;
 const rows=v==="manos"?DATA.by_hands:v==="general"?DATA.by_hand:DATA.cross_surface;
 bars("#hz-bars",rows,"hold_pct",x=>pct(x,2),r=>r.group,r=>num(r.serve_games)+" games · BP/game "+r.bp_faced_per_game.toFixed(4)+" · salvados "+pct(r.bp_saved_pct));
 document.querySelector("#hz-view-note").textContent=v==="manos"?"Zurdo contra zurdo: 77.42%, lo peor; diestro contra zurdo: 79.77%.":v==="general"?"Zurdo 78.81% contra diestro 79.47%.":"Brecha zurdo: dura −0.71 pp, arcilla −0.22, hierba −0.48.";}
function renderTable(rows){document.querySelector("#hz-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${r.n}</td><td class="num">${pct(r.hold_pct,2)}</td><td class="num">${r.bp_faced_per_game.toFixed(4)}</td><td class="num">${pct(r.ace_pct,2)}</td></tr>`).join("");}
fetch("../data/atp_lefty_hold_surface.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#hz-table",DATA.lefty_servers,renderTable,"hold_pct");
 document.querySelectorAll('input[name="hz-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#hz-view-note").textContent="No se pudieron cargar los datos.";});
