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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);
const SURF={Hard:"Dura",Clay:"Arcilla",Grass:"Hierba"};
const LEVEL={G:"Grand Slam",M:"Masters 1000",A:"ATP 500/250",D:"Davis Cup",F:"Finals"};
let DATA=null;
function render(){const v=document.querySelector('input[name="rp-view"]:checked').value;
 if(v==="nivel"){bars("#rp-bars",DATA.by_level,"sec_per_point",x=>x.toFixed(1)+" s",r=>LEVEL[r.group]||r.group,r=>"n="+num(r.n)+" · "+r.points_per_match.toFixed(0)+" puntos/partido");}
 else if(v==="sets"){bars("#rp-bars",DATA.by_sets,"sec_per_point",x=>x.toFixed(1)+" s",r=>r.group,r=>"n="+num(r.n)+" · "+r.minutes_per_match.toFixed(0)+" min/partido");}
 else if(v==="quintiles"){bars("#rp-bars",DATA.quintiles,"sec_per_point_next",x=>x.toFixed(1)+" s",r=>r.group,r=>"n="+num(r.n)+" · año t "+r.sec_per_point_t.toFixed(1)+" s");}
 else{bars("#rp-bars",DATA.by_surface,"sec_per_point",x=>x.toFixed(1)+" s",r=>SURF[r.group]||r.group,r=>"n="+num(r.n)+" · ace "+pct(r.ace_pct));}
 document.querySelector("#rp-view-note").textContent=v==="nivel"?"Grand Slam: 41.7 s/punto pero 229.6 puntos/partido.":v==="sets"?"5 sets: 42.1 s/punto; el formato alarga por puntos, no por ritmo.":v==="quintiles"?"Q5 lento: 46.4 → 46.2 s/punto; Q1 rápido: 38.5 → 39.3 (r=0.888).":"Arcilla 43.5 s/punto contra hierba 39.6: +3.9 s.";}
function renderTable(rows){document.querySelector("#rp-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${r.matches}</td><td class="num">${r.sec_per_point.toFixed(1)}</td><td class="num">${pct(r.ace_pct)}</td><td class="num">${pct(r.return_won_pct)}</td></tr>`).join("");}
fetch("../data/atp_minutes_point.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#rp-table",DATA.slowest,renderTable,"sec_per_point");
 document.querySelectorAll('input[name="rp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#rp-view-note").textContent="No se pudieron cargar los datos.";});
