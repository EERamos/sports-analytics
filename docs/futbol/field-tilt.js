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

function render(){const v=document.querySelector('input[name="ft-view"]:checked').value;
 const rows=v==="tardio"?DATA.phases.filter(r=>r.phase==="60+"):DATA.states;
 const key=v==="xg"?"xg_share":"tilt";
 bars("#ft-bars",rows,key,x=>pct(x),r=>r.group,r=>"n="+num(r.ft_actions)+(r.ft_per_min?" · "+r.ft_per_min.toFixed(2)+"/min":""));
 document.querySelector("#ft-view-note").textContent=v==="tardio"?"Desde el 60': perdiendo por uno 67.8% del ultimo tercio; ganando por uno 32.2%.":v==="xg"?"Cuota xG perdiendo por uno 54.5%, menos que su tilt 58.9%; ganando por 2+ 60.5%.":"Tilt -1: 58.9% y 2.60 acciones/min; +1: 41.1% y 1.82/min. Antes del 60 casi no inclina.";}
function renderTable(rows){document.querySelector("#ft-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.matches}</td><td class="num">${pct(r.tilt)}</td><td class="num">${r.tilt_leading==null?"—":pct(r.tilt_leading)}</td><td class="num">${r.tilt_trailing==null?"—":pct(r.tilt_trailing)}</td><td class="num">${num(r.ft_actions)}</td></tr>`).join("");}
fetch("../data/wc2022_field_tilt.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ft-table",DATA.teams,renderTable,"tilt");
 document.querySelectorAll('input[name="ft-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ft-view-note").textContent="No se pudieron cargar los datos.";});
