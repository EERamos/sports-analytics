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

const VIEWS={margin:["by_margin","Residuo/100 según margen del set previo."],
 surface:["by_surface","Residuo/100 por superficie."],
 era:["by_era","Residuo/100 por era."],
 path:["bo5_path","Residuo/100 según camino (orden G/P de A) en mejor de 5."]};
function render(){const v=document.querySelector('input[name="sd-view"]:checked').value;
 const [key,note]=VIEWS[v];
 bars("#sd-bars",DATA[key].filter(r=>r.n>=100),"resid_pp",x=>sgn(x),r=>r.group,
  r=>`n=${r.n.toLocaleString("es")} · obs ${pct(r.obs)} vs esp ${pct(r.exp)}`);
 document.querySelector("#sd-view-note").textContent=note;}
function renderTable(rows){document.querySelector("#sd-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${r.n}</td>
 <td class="num">${pct(r.obs)}</td><td class="num">${pct(r.exp)}</td>
 <td class="num">${sgn(r.resid_pp)}</td></tr>`).join("");}
fetch("../data/atp_deciding_momentum.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sd-table",d.players_min50,renderTable,"resid_pp");
 document.querySelectorAll('input[name="sd-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sd-view-note").textContent="No se pudieron cargar los datos.";});
