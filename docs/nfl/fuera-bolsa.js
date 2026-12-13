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

function render(){const v=document.querySelector('input[name="fb-view"]:checked').value;
 if(v==="anio"){bars("#fb-bars",DATA.by_year,"out_share",x=>pct(x,2),r=>r.group,r=>"EPA fuera "+r.epa_out.toFixed(3)+" · dentro "+r.epa_in.toFixed(3));}
 else{const rows=v==="down"?DATA.by_down:DATA.groups;
  bars("#fb-bars",rows,"epa",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · sack "+pct(r.sack_rate)+" · TD "+pct(r.td_rate));}
 document.querySelector("#fb-view-note").textContent=v==="down"?"Fuera en 1o down +0.013 EPA; en 3o -0.321; en 4o -0.560.":v==="anio"?"Cuota fuera 12.14% (2022) a 16.22% (2026 en curso).":"Bootleg proxy 0.000 EPA; fuera sin PA -0.228; PA dentro +0.119.";}
function renderTable(rows){document.querySelector("#fb-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.qb} (${r.team})</td><td class="num">${r.season}</td><td class="num">${num(r.out_n)}</td><td class="num">${pct(r.out_share)}</td><td class="num">${r.epa_out.toFixed(3)}</td><td class="num">${r.epa_in.toFixed(3)}</td><td class="num">${pct(r.td_out)}</td></tr>`).join("");}
fetch("../data/nfl_out_of_pocket.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#fb-table",DATA.qbs,renderTable,"epa_out");
 document.querySelectorAll('input[name="fb-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#fb-view-note").textContent="No se pudieron cargar los datos.";});
