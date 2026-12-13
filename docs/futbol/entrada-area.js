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

function render(){const v=document.querySelector('input[name="ea-view"]:checked').value;
 if(v==="destino"){bars("#ea-bars",DATA.by_dest,"xg_per_entry",x=>x.toFixed(4),r=>r.group,r=>"n="+num(r.n)+" · tiro "+pct(r.shot_pct));}
 else if(v==="altura"){bars("#ea-bars",DATA.by_height,"xg_per_entry",x=>x.toFixed(4),r=>r.group,r=>"n="+num(r.n)+" · tiro "+pct(r.shot_pct));}
 else if(v==="tiro"){bars("#ea-bars",DATA.by_type,"shot_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · xG/entrada "+r.xg_per_entry);}
 else{bars("#ea-bars",DATA.by_type,"xg_per_entry",x=>x.toFixed(4),r=>r.group,r=>"n="+num(r.n)+" · tiro "+pct(r.shot_pct)+" · gol "+pct(r.goal_pct,2));}
 document.querySelector("#ea-view-note").textContent=v==="destino"?"Al punto penal 0.0410 xG/entrada; al área chica 0.0247.":v==="altura"?"Raso 0.0446 contra alto 0.0258: colgarla se paga.":v==="tiro"?"Cutback: 38.65% acaba en tiro, 24.23% directo.":"Filtrado 0.0552 xG/entrada; otro pase 0.0261. Denominador completo.";}
function renderTable(rows){document.querySelector("#ea-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${r.per_match.toFixed(1)}</td><td class="num">${r.xg_per_entry.toFixed(4)}</td><td class="num">${pct(r.shot_pct)}</td><td class="num">${pct(r.goal_pct,2)}</td></tr>`).join("");}
fetch("../data/wc2022_box_entries.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ea-table",DATA.teams,renderTable,"xg_per_entry");
 document.querySelectorAll('input[name="ea-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ea-view-note").textContent="No se pudieron cargar los datos.";});
