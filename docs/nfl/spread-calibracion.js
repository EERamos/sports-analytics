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
function render(){const v=document.querySelector('input[name="sp-view"]:checked').value;
 if(v==="cubre"){bars("#sp-bars",DATA.bands,"fav_cover_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · push "+pct(r.push_pct));}
 else if(v==="anio"){bars("#sp-bars",DATA.by_year,"fav_cover_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · gana "+pct(r.fav_win_pct));}
 else{bars("#sp-bars",DATA.bands,"fav_win_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · cubre "+pct(r.fav_cover_pct));}
 document.querySelector("#sp-view-note").textContent=v==="cubre"?"Cubre 41.2% con spread 7-7.5 y 55.5% con 11+. Agregado 49.7%.":v==="anio"?"Cobertura por temporada entre 45.2% (2022) y 53.4% (2024): ruido alrededor de 50%.":"El favorito gana de 54.1% (spread corto) a 87.8% (11+).";}
function renderTable(rows){document.querySelector("#sp-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${pct(r.fav_win_pct)}</td><td class="num">${pct(r.fav_cover_pct)}</td><td class="num">${pct(r.push_pct)}</td><td class="num">${r.fav_bias.toFixed(2)}</td></tr>`).join("");}
fetch("../data/nfl_spread_calibration.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sp-table",DATA.bands,renderTable,"n");
 document.querySelectorAll('input[name="sp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sp-view-note").textContent="No se pudieron cargar los datos.";});
