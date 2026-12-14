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

const VIEWS={diff:"% de oportunidades en que se va por dos, según marcador tras el TD; sub: éxito de los intentos.",
 time:"% de intento por momento del partido; sub: éxito.",
 zones:"Q4 con 5 min o menos: % de intento por diferencial exacto; sub: EV en puntos de ir por dos (encogido) contra 0.951 de patear."};
function render(){const v=document.querySelector('input[name="dp-view"]:checked').value;
 if(v==="zones"){const rows=DATA.zones.filter(z=>z.time==="Q4, ≤5 min")
   .map(z=>({...z,group:(z.diff<0?"Abajo "+(-z.diff):z.diff>0?"Arriba "+z.diff:"Empate")}));
  bars("#dp-bars",rows,"attempt_rate",x=>pct(x,0),r=>r.group,
   r=>`${r.two_attempts}/${r.opportunities} · EV dos ${r.ev_two_points.toFixed(3)} vs XP ${r.ev_xp_points.toFixed(3)}`);}
 else if(v==="time")bars("#dp-bars",DATA.by_time,"attempt_rate",x=>pct(x,1),r=>r.group,
   r=>`${r.two_attempts}/${r.opportunities} · éxito ${pct(r.two_success_rate)}`);
 else bars("#dp-bars",DATA.by_diff,"attempt_rate",x=>pct(x,1),r=>r.group,
   r=>`${r.two_attempts}/${r.opportunities} · éxito ${r.two_rate==null?"-":pct(r.two_rate)}`);
 document.querySelector("#dp-view-note").textContent=VIEWS[v];}
function renderTable(rows){document.querySelector("#dp-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.team}</td><td class="num">${r.attempts}</td>
 <td class="num">${r.success}</td><td class="num">${pct(r.rate)}</td>
 <td class="num">${pct(r.rate_shrunk)}</td></tr>`).join("");}
fetch("../data/nfl_two_point.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#dp-table",d.teams_min10,renderTable,"rate_shrunk");
 document.querySelectorAll('input[name="dp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#dp-view-note").textContent="No se pudieron cargar los datos.";});
