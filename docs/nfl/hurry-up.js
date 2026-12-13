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

function render(){const v=document.querySelector('input[name="hu-view"]:checked').value;
 if(v==="mediana"){bars("#hu-bars",DATA.by_state,"tempo_median",x=>x.toFixed(1)+" s",r=>r.group,r=>"n="+num(r.tempo_n)+" · EPA "+r.epa_per_play.toFixed(3));}
 else if(v==="epa"){bars("#hu-bars",DATA.by_tempo_hurry,"epa_per_play",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · éxito "+pct(r.success_pct));}
 else if(v==="drive"){bars("#hu-bars",DATA.by_drive_state,"score_pct",x=>pct(x),r=>r.group,r=>"drives="+num(r.n)+" · puntos proxy "+r.points_proxy);}
 else{bars("#hu-bars",DATA.by_state,"fast_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.tempo_n)+" · mediana "+r.tempo_median+" s · EPA "+r.epa_per_play.toFixed(3));}
 document.querySelector("#hu-view-note").textContent=v==="mediana"?"Ganando 1-8 al final: 51.9 s/jugada. Perdiendo, la mediana casi no se mueve: cambia la cola.":v==="epa"?"Perdiendo a 25 s o menos: +0.053 EPA. A 35+ s: -0.001. Selección declarada.":v==="drive"?"Drives que nacen perdiendo 1-8 en los últimos 5:00 anotan 46.1%; perdiendo en 2:00, 21.2%.":"Perdiendo en los últimos 2:00, 20.9% de jugadas a 25 s o menos; en neutral, 3.1%.";}
function renderTable(rows){document.querySelector("#hu-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${num(r.n)}</td><td class="num">${r.tempo_median.toFixed(1)}</td><td class="num">${pct(r.fast_pct)}</td><td class="num">${r.epa_per_play.toFixed(3)}</td><td class="num">${pct(r.no_huddle_pct)}</td></tr>`).join("");}
fetch("../data/nfl_hurry_up_tempo_state.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#hu-table",DATA.teams_hurry,renderTable,"fast_pct");
 document.querySelectorAll('input[name="hu-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#hu-view-note").textContent="No se pudieron cargar los datos.";});
