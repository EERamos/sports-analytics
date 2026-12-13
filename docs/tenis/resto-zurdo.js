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

function render(){const v=document.querySelector('input[name="rz-view"]:checked').value;
 const rows=v==="superficie"?DATA.cross_surface:DATA.by_hands;
 bars("#rz-bars",rows,"return_won_pct",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · breaks/game "+r.break_per_game.toFixed(4));
 document.querySelector("#rz-view-note").textContent=v==="superficie"?"Brecha contra zurdo: hierba +0.61 pp, dura +0.44, arcilla +0.17.":"Zurdo contra zurdo 37.24%; zurdo contra diestro 35.93%.";}
function renderTable(rows){document.querySelector("#rz-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${r.n}</td><td class="num">${pct(r.return_won_pct,2)}</td><td class="num">${pct(r.return_vs_1st_pct,2)}</td><td class="num">${r.break_per_game.toFixed(4)}</td></tr>`).join("");}
fetch("../data/atp_return_lefty_server.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#rz-table",DATA.returners_vs_lefty,renderTable,"return_won_pct");
 document.querySelectorAll('input[name="rz-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#rz-view-note").textContent="No se pudieron cargar los datos.";});
