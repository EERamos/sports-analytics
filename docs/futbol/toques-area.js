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
function render(){const v=document.querySelector('input[name="ta-view"]:checked').value;
 if(v==="zonas"){bars("#ta-bars",DATA.zones,"xg_per_poss",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · gol "+pct(r.goal_pct)+" · tiro "+pct(r.shot_pct));}
 else if(v==="patron"){bars("#ta-bars",DATA.patterns,"xg_per_poss",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · gol "+pct(r.goal_pct)+(r.penalty_pct>0.05?" · penal "+pct(r.penalty_pct,0):""));}
 else if(v==="eventos"){bars("#ta-bars",DATA.touch_bands,"xg_per_poss",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · gol "+pct(r.goal_pct)+" · tiro "+pct(r.shot_pct));}
 else{bars("#ta-bars",DATA.groups,"xg_per_poss",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · gol "+pct(r.goal_pct)+" · tiro "+pct(r.shot_pct));}
 document.querySelector("#ta-view-note").textContent=v==="zonas"?"Primer toque central: 0.081 xG y 8.8% gol; banda del área: 0.041 y 5.0%.":v==="patron"?"Other es casi todo penal (88%): no comparar. Contraataque 0.133 xG/posesión.":v==="eventos"?"5+ eventos en área: 0.118 xG y 9.6% gol; 1 evento: 0.028 y 3.3%.":"Tocar el área: 0.058 xG/posesión contra 0.003 del tercio sin área.";}
function renderTable(rows){document.querySelector("#ta-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.matches}</td><td class="num">${r.touch_events_per_match.toFixed(1)}</td><td class="num">${r.box_poss_per_match.toFixed(1)}</td><td class="num">${r.xg_per_box_poss.toFixed(3)}</td><td class="num">${pct(r.goal_pct_box_poss)}</td></tr>`).join("");}
fetch("../data/wc2022_box_touches.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ta-table",DATA.teams,renderTable,"touch_events_per_match");
 document.querySelectorAll('input[name="ta-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ta-view-note").textContent="No se pudieron cargar los datos.";});
