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
let DATA=null;
function render(){const v=document.querySelector('input[name="pe-view"]:checked').value;
 if(v==="valor"){bars("#pe-bars",DATA.value_proxy,"opp_xg_15",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · tiro rival 15s "+pct(r.opp_shot_15_pct));}
 else if(v==="bandas"){bars("#pe-bars",DATA.sweeper_x_bands,"claim_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · x media "+r.x_mean.toFixed(1));}
 else if(v==="patron"){bars("#pe-bars",DATA.patterns,"opp_shot_15_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · xG rival 15s "+r.opp_xg_15.toFixed(3));}
 else{bars("#pe-bars",DATA.by_action,"opp_shot_15_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · x media "+r.x_mean.toFixed(1)+" · xG 15s "+r.opp_xg_15.toFixed(3));}
 document.querySelector("#pe-view-note").textContent=v==="valor"?"Asegurar: 0.000 xG rival en 15 s; puño: 0.023; Clear de escoba: 0.013.":v==="bandas"?"Fuera del área (x 18+) solo 19.2% Claim; a x<12, 82-85%.":v==="patron"?"Desde córner: 25.6% con tiro rival en 15 s. From Keeper es etiqueta de posesión.":"Puño In Play Danger: 47.4% con tiro rival en 15 s; asegurar, 0%.";}
function renderTable(rows){document.querySelector("#pe-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.matches}</td><td class="num">${r.sweeper_per_match.toFixed(2)}</td><td class="num">${r.aerial_per100_crosses==null?"—":r.aerial_per100_crosses.toFixed(1)}</td><td class="num">${r.punch_share_aerial==null?"—":pct(r.punch_share_aerial)}</td><td class="num">${r.crosses_faced_box}</td></tr>`).join("");}
fetch("../data/wc2022_gk_sweeper.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pe-table",DATA.teams,renderTable,"sweeper_per_match");
 document.querySelectorAll('input[name="pe-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pe-view-note").textContent="No se pudieron cargar los datos.";});
