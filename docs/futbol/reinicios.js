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

const VIEWS={type:"xG neto por lanzamiento en 15 s (a favor menos en contra); córner como referencia de la pieza 17.",
 throwin:"Saque de banda por tercio: neto en 15 s. El defensivo es negativo.",
 freekick:"Tiro libre por zona de inicio: solo el ofensivo (x≥60) genera ocasión.",
 goalkick:"Saque de meta por longitud: neto en 15 s; sub = % completado."};
function render(){const v=document.querySelector('input[name="re-view"]:checked').value;
 const rows=v==="type"?DATA.by_type:v==="throwin"?DATA.throwin_by_zone:v==="freekick"?DATA.freekick_by_zone:DATA.goalkick_by_length;
 bars("#re-bars",rows,"net_xg_per",x=>sgn(x,4),r=>r.group,
  r=>`${r.n} lanzamientos · ${r.xg_for_per.toFixed(4)} xG a favor · ${r.goals_for} goles`+(r.complete_pct!=null?` · completa ${pct(r.complete_pct)}`:""));
 document.querySelector("#re-view-note").textContent=VIEWS[v];}
function renderTable(rows){document.querySelector("#re-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.team}</td><td class="num">${r.restarts}</td>
 <td class="num">${sgn(r.net_xg)}</td><td class="num">${sgn(r.expected_net_xg)}</td>
 <td class="num">${sgn(r.residual)}</td><td class="num">${sgn(r.residual_per_shrunk,4)}</td></tr>`).join("");}
fetch("../data/wc2022_restarts.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#re-table",d.teams,renderTable,"residual_per_shrunk");
 document.querySelectorAll('input[name="re-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#re-view-note").textContent="No se pudieron cargar los datos.";});
