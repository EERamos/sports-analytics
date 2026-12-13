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

const VIEWS={delay:["by_delay","Conversión según espera falta→tiro (proxy, no VAR)."],
 state:["by_state","Conversión según marcador del lanzador."],
 stage:["by_stage","Conversión por fase (n pequeño en eliminatorias)."],
 placement:["by_placement","Conversión por colocación horizontal (y de StatsBomb)."]};
function render(){const v=document.querySelector('input[name="pen-view"]:checked').value;
 const [key,note]=VIEWS[v];
 bars("#pen-bars",DATA[key],"conversion",x=>pct(x),r=>r.group,r=>`${r.goals}/${r.pens} goles`);
 document.querySelector("#pen-view-note").textContent=note;}
function renderTable(rows){document.querySelector("#pen-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.taker}</td><td>${r.team}</td><td class="num">${r.minute}</td>
 <td class="num">${r.delay_s}</td><td>${r.state}</td><td>${r.outcome}</td></tr>`).join("");}
fetch("../data/wc2022_penalties.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pen-table",d.pens,renderTable,"delay_s");
 document.querySelectorAll('input[name="pen-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pen-view-note").textContent="No se pudieron cargar los datos.";});
