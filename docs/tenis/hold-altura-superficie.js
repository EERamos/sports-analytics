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

function render(){const v=document.querySelector('input[name="ha-view"]:checked').value;
 const rows=DATA.cross.filter(r=>r.surface===v);
 bars("#ha-bars",rows,"hold_pct",x=>pct(x,2),r=>r.band,r=>"n="+num(r.n)+" · BP/game "+r.bp_faced_per_game.toFixed(3)+" · salvados "+pct(r.bp_saved_pct,1));
 document.querySelector("#ha-view-note").textContent=v+": prima 198+ contra <183 cm de +"+rows[rows.length-1].premium_pp.toFixed(2)+" pp.";}
function renderTable(rows){document.querySelector("#ha-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td>${r.surface}</td><td class="num">${r.ht}</td><td class="num">${r.n}</td><td class="num">${pct(r.hold_pct,2)}</td><td class="num">${r.bp_faced_per_game.toFixed(3)}</td></tr>`).join("");}
fetch("../data/atp_hold_height_surface.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ha-table",DATA.players,renderTable,"hold_pct");
 document.querySelectorAll('input[name="ha-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ha-view-note").textContent="No se pudieron cargar los datos.";});
