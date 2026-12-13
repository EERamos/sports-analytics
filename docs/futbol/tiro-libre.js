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

function render(){const v=document.querySelector('input[name="tl-view"]:checked').value;
 if(v==="distancia"){bars("#tl-bars",DATA.by_dist,"conv",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · "+r.goals+" goles · xG/tiro "+r.xg_per.toFixed(3));}
 else if(v==="barrera"){bars("#tl-bars",DATA.by_wall,"blocked_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · "+r.goals+" goles · dist. "+r.dist_mean);}
 else if(v==="fase"){bars("#tl-bars",DATA.by_phase,"conv",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · xG/tiro "+r.xg_per.toFixed(3));}
 else{bars("#tl-bars",DATA.by_kind,"conv",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · "+r.goals+" goles · xG/tiro "+r.xg_per.toFixed(3)+" · bloqueado "+pct(r.blocked_pct));}
 document.querySelector("#tl-view-note").textContent=v==="distancia"?"Indirecto a menos de 20 unidades: 16.6% (25/151). Directo de 20-25: cero goles y cero al arco en 7.":v==="barrera"?"Barrera proxy 5+: cero goles en 16 y 56.3% bloqueados, pese a ser los directos más cercanos.":v==="fase"?"Segunda fase indirecta (21 tiros): 9.5%, parecida al primer tiro (11.5%).":"Directo 4.3% contra indirecto 11.3%; el córner tuvo mejor xG/tiro (0.103) y peor definición.";}
function renderTable(rows){document.querySelector("#tl-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.n}</td><td class="num">${r.direct_n}</td><td class="num">${r.indirect_n}</td><td class="num">${r.goals}</td><td class="num">${r.xg.toFixed(2)}</td><td class="num">${r.goals_minus_xg>=0?"+":""}${r.goals_minus_xg.toFixed(2)}</td><td class="num">${pct(r.blocked_pct)}</td></tr>`).join("");}
fetch("../data/wc2022_direct_indirect_fk.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#tl-table",DATA.teams,renderTable,"xg");
 document.querySelectorAll('input[name="tl-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#tl-view-note").textContent="No se pudieron cargar los datos.";});
