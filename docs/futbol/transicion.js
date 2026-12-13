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

const VIEWS={bands:["bands","xG por tiro según segundos desde la recuperación (última fila: posesión sin recuperación)."],
 zones:["zones","xG en ≤10 s por recuperación, según zona donde se recupera."],
 windows:["windows","xG/tiro de transición según ventana (sensibilidad)."]};
function render(){const v=document.querySelector('input[name="tr-view"]:checked').value;
 const [key,note]=VIEWS[v];
 if(v==="zones")bars("#tr-bars",DATA.zones,"xg_per_regain_le10",x=>x.toFixed(4),r=>r.group,
  r=>`${r.regains.toLocaleString("es")} recuperaciones · tiro ≤10 s ${pct(r.shot_le10_rate)}`);
 else if(v==="windows")bars("#tr-bars",DATA.windows.map(w=>({group:"≤"+w.window_s+" s",...w.transition})),
  "xg_per_shot",x=>x.toFixed(3),r=>r.group,r=>`${r.shots} tiros · ${r.goals} goles`);
 else bars("#tr-bars",DATA.bands,"xg_per_shot",x=>x.toFixed(3),r=>r.group,
  r=>`${r.shots} tiros · ${r.goals} goles`);
 document.querySelector("#tr-view-note").textContent=note;}
function renderTable(rows){document.querySelector("#tr-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.team}</td><td class="num">${r.regains}</td>
 <td class="num">${pct(r.shot_le10_rate)}</td><td class="num">${r.tr_xg.toFixed(2)}</td>
 <td class="num">${r.xg_per_regain_le10.toFixed(4)}</td></tr>`).join("");}
fetch("../data/wc2022_transitions.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#tr-table",d.teams,renderTable,"xg_per_regain_le10");
 document.querySelectorAll('input[name="tr-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#tr-view-note").textContent="No se pudieron cargar los datos.";});
