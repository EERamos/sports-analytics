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
let DATA=null;
function render(){const v=document.querySelector('input[name="co-view"]:checked').value;
 if(v==="tiro"){bars("#co-bars",DATA.by_duration,"shot_pct",x=>pct(x),r=>r.group,r=>"n="+r.n.toLocaleString("es")+" · "+r.passes_mean+" pases");}
 else if(v==="calidad"){bars("#co-bars",DATA.by_duration,"xg_per_shot",x=>x.toFixed(3),r=>r.group,r=>"n="+r.n.toLocaleString("es")+" · tiro "+pct(r.shot_pct));}
 else if(v==="zona"){bars("#co-bars",DATA.by_zone_speed,"xg_per_poss",x=>x.toFixed(4),r=>r.group,r=>"n="+r.n.toLocaleString("es")+" · tiro "+pct(r.shot_pct));}
 else{bars("#co-bars",DATA.by_duration,"xg_per_poss",x=>x.toFixed(4),r=>r.group,r=>"n="+r.n.toLocaleString("es")+" · tiro "+pct(r.shot_pct));}
 document.querySelector("#co-view-note").textContent=v==="xg"?"xG/posesión crece con la duración: 0.0008 (0–5 s) a 0.0201 (45+ s). Supervivencia declarada.":v==="tiro"?"Tiro en 0.8% de posesiones de 0–5 s y 18.1% de las de 45+ s.":v==="calidad"?"xG/tiro pico 0.113 en 10–20 s; 30–45 s cae a 0.080.":"Desde propio, rápida ≤10 s: 0.0013; elaborada >20 s: 0.0148. En el medio, 0.0067 contra 0.0176.";}
function renderTable(rows){document.querySelector("#co-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.team}</td><td class="num">${r.matches}</td>
 <td class="num">${r.duration_med.toFixed(1)}</td><td class="num">${r.passes_per_poss.toFixed(2)}</td>
 <td class="num">${r.directness.toFixed(2)}</td><td class="num">${r.xg_per_poss.toFixed(4)}</td></tr>`).join("");}
fetch("../data/wc2022_buildup.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#co-table",d.teams,renderTable,"directness");
 document.querySelectorAll('input[name="co-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#co-view-note").textContent="No se pudieron cargar los datos.";});
