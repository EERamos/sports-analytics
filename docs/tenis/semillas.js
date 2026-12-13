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
function sortableAsc(tableSel,rows,render,defaultKey){let key=defaultKey,dir=1;
 const draw=()=>render(rows.slice().sort((a,b)=>dir*(((a[key]??-Infinity))-((b[key]??-Infinity)))));
 document.querySelectorAll(tableSel+" th.sortable").forEach(th=>{th.addEventListener("click",()=>{
  if(key===th.dataset.key)dir*=-1;else{key=th.dataset.key;dir=-1;}draw();});});draw();}
let DATA=null;
function render(){const v=document.querySelector('input[name="sm-view"]:checked').value;
 if(v==="nivel"){bars("#sm-bars",DATA.by_level_group,"upset_rate",x=>pct(x),r=>r.group,r=>"cruces="+num(r.seed_vs_unseeded)+" · sorpresas "+num(r.upsets_unseeded));}
 else if(v==="banda"){bars("#sm-bars",DATA.by_seed_band,"upset_rate",x=>pct(x),r=>r.group,r=>"cruces="+num(r.seed_vs_unseeded)+" · sorpresas "+num(r.upsets_unseeded));}
 else{bars("#sm-bars",DATA.by_round,"upset_rate",x=>pct(x),r=>r.group,r=>"cruces="+num(r.seed_vs_unseeded)+" · sorpresas "+num(r.upsets_unseeded));}
 document.querySelector("#sm-view-note").textContent=v==="nivel"?"Temprana: Grand Slam 21.8% de sorpresa; ATP 250/500, 33.8%.":v==="banda"?"Semilla 1-4 cae 26.3%; la 5-8, 34.8% (composición de cuadros).":"R128 protege (21.2%); la semifinal es la ronda más porosa (37.5%).";}
function renderTable(rows){document.querySelector("#sm-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${num(r.seed_vs_unseeded)}</td><td class="num">${pct(r.upset_rate)}</td><td class="num">${num(r.seed_vs_seed)}</td><td class="num">${r.lower_seed_win_rate==null?"—":pct(r.lower_seed_win_rate)}</td></tr>`).join("");}
fetch("../data/atp_seed_upsets.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortableAsc("#sm-table",DATA.by_round,renderTable,"ord");
 document.querySelectorAll('input[name="sm-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sm-view-note").textContent="No se pudieron cargar los datos.";});
