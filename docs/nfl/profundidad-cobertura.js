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
function render(){const v=document.querySelector('input[name="pc-view"]:checked').value;
 if(v==="banda"){bars("#pc-bars",DATA.by_band,"epa",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · disputado "+pct(r.contested_pct));}
 else if(v==="caja"){bars("#pc-bars",DATA.depth_x_box,"epa",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · TD "+pct(r.td_pct));}
 else if(v==="ubicacion"){bars("#pc-bars",DATA.depth_x_loc,"epa",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · INT "+pct(r.int_pct,2));}
 else{bars("#pc-bars",DATA.depth_x_contested,"epa",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · comp "+pct(r.comp_pct));}
 document.querySelector("#pc-view-note").textContent=v==="banda"?"Intermedio +0.345 y profundo +0.340 EPA; detrás de línea −0.116.":v==="caja"?"Corto contra caja pesada TD 23.95%: selección de goal-line.":v==="ubicacion"?"Middle profundo +0.461 con INT 9.55%: todo o nada.":"Corto disputado −0.248; profundo disputado +0.267. Proxy endógeno.";}
function renderTable(rows){document.querySelector("#pc-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.n)}</td><td class="num">${pct(r.deep_share)}</td><td class="num">${pct(r.deep_contested_pct)}</td><td class="num">${r.deep_epa.toFixed(3)}</td><td class="num">${r.adot.toFixed(1)}</td></tr>`).join("");}
fetch("../data/nfl_target_depth_coverage.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pc-table",DATA.receivers,renderTable,"deep_epa");
 document.querySelectorAll('input[name="pc-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pc-view-note").textContent="No se pudieron cargar los datos.";});
