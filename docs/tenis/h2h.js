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


const VIEWS={abs:["mean_abs_resid_per100",x=>"±"+x.toFixed(1),"|Residuo| medio por 100 partidos según reuniones de la pareja: no se encoge con más datos."],
 z:["share_z2",x=>pct(x),"Cuota de parejas con |z|≥2: compatible con la cola del azar en 126 parejas."]};
function render(){const v=document.querySelector('input[name="h2-view"]:checked').value;
 const [key,fmt,note]=VIEWS[v];
 bars("#h2-bars",DATA.by_meetings,key,fmt,r=>r.group,r=>`${r.n} parejas`);
 document.querySelector("#h2-view-note").textContent=note;}
function renderTable(rows){document.querySelector("#h2-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td>${r.rival}</td><td class="num">${r.meetings}</td>
 <td class="num">${r.wins}–${r.losses}</td><td class="num">${r.expected_wins}</td>
 <td class="num">${sgn(r.resid_shrunk_per100,1)}</td><td class="num">${r.z}</td></tr>`).join("");}
fetch("../data/atp_h2h_residuals.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#h2-table",d.pairs,renderTable,"resid_shrunk_per100");
 document.querySelectorAll('input[name="h2-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#h2-view-note").textContent="No se pudieron cargar los datos.";});
