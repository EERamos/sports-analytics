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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;
function render(){const v=document.querySelector('input[name="fo-view"]:checked').value;
 const rows=DATA.formations.filter(r=>r.minutes>=400);
 if(v==="share"){bars("#fo-bars",rows,"share",x=>pct(x),r=>r.formation,
   r=>`${r.starts} salidas · ${Math.round(r.minutes)} min`);
  document.querySelector("#fo-note").textContent="Cuota de minutos del torneo por formación activa (mínimo 400 minutos).";return;}
 if(v==="losing"){bars("#fo-bars",rows,"min_losing_share",x=>pct(x),r=>r.formation,
   r=>`ganando ${pct(r.min_winning_share)} de minutos`);
  document.querySelector("#fo-note").textContent="Porcentaje de minutos de cada dibujo con el marcador en contra: el contexto que sesga el xG.";return;}
 bars("#fo-bars",rows,"xg_diff_per90",x=>sgn(x),r=>r.formation,
  r=>`${r.starts} salidas · ${Math.round(r.minutes)} min · xG ${r.xg_for_per90}/${r.xg_against_per90}`);
 document.querySelector("#fo-note").textContent="Diferencia de xG sin penales por 90 minutos en cada formación activa. Selección y marcador dentro: descriptivo.";}
function renderTable(rows){document.querySelector("#fo-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.team}</td><td class="num">${r.matches}</td><td>${r.modal_formation}</td>
 <td class="num">${pct(r.modal_share)}</td><td class="num">${r.distinct_formations}</td>
 <td class="num">${r.shifts}</td><td class="num">${sgn(r.xg_diff_per90)}</td></tr>`).join("");}
fetch("../data/wc2022_formations.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#fo-table",d.teams,renderTable,"modal_share");
 document.querySelectorAll('input[name="fo-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#fo-note").textContent="No se pudieron cargar los datos.";});
