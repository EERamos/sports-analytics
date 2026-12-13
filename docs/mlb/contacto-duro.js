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
function render(){const v=document.querySelector('input[name="cd-view"]:checked').value;
 if(v==="xwoba"){bars("#cd-bars",DATA.league_by_type,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · duro "+pct(r.hard_hit_pct));}
 else if(v==="barrel"){bars("#cd-bars",DATA.league_by_type,"barrel_pct",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · HR "+pct(r.hr_pct,2));}
 else if(v==="persist"){const rows=[["Total","overall"],["Recta","FF"],["Sinker","SI"],["Slider","SL"],["Cambio","CH"],["Cutter","FC"],["Sweeper","ST"]].map(([g,k])=>({group:g,r:DATA.meta.persistence[k].r,pitchers:DATA.meta.persistence[k].pitchers}));
  bars("#cd-bars",rows,"r",x=>x==null?"—":x.toFixed(3),r=>r.group,r=>r.pitchers+" lanzadores");}
 else{bars("#cd-bars",DATA.league_by_type,"hard_hit_pct",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · EV "+r.ev_mean.toFixed(1));}
 document.querySelector("#cd-view-note").textContent=v==="xwoba"?"Recta 0.384 xwOBA al contacto; cambio 0.334 y splitter 0.336.":v==="barrel"?"Recta 9.73% barrel; sweeper 7.60% pese a poco contacto duro.":v==="persist"?"Total r=0.433; recta r=0.165; cutter r=-0.079.":"Recta 44.31% duro; sweeper 30.44%; liga 38.93%.";}
function renderTable(rows){document.querySelector("#cd-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.pitcher}</td><td>${r.team}</td><td class="num">${num(r.bip)}</td><td class="num">${pct(r.hard_hit_pct,2)}</td><td class="num">${r.xwoba_allowed.toFixed(3)}</td><td>${r.worst_type}</td><td class="num">${(100*r.worst_delta>=0?"+":"")+(100*r.worst_delta).toFixed(1)} pp</td></tr>`).join("");}
fetch("../data/mlb_hard_hit_pitch.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cd-table",DATA.pitchers_most_hard.concat(DATA.pitchers_least_hard),renderTable,"hard_hit_pct");
 document.querySelectorAll('input[name="cd-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cd-view-note").textContent="No se pudieron cargar los datos.";});
