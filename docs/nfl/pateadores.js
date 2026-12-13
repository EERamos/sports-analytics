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

const VIEWS={buckets:["buckets","Acierto observado por distancia (el modelo va en la nota de cada barra)."],
 seasons:["seasons","Goles observados menos esperados por distancia, por temporada."],
 roofs:["roofs","Observados menos esperados por tipo de techo."],
 wind:["wind_outdoor","Observados menos esperados por viento, solo outdoor con dato de viento."]};
function render(){const v=document.querySelector('input[name="fg-view"]:checked').value;
 const [key,note]=VIEWS[v];
 if(v==="buckets")bars("#fg-bars",DATA.buckets,"rate",x=>pct(x),r=>r.group,
  r=>`n=${r.n.toLocaleString("es")} · modelo ${pct(r.exp_rate)}`);
 else bars("#fg-bars",DATA[key],"obs_minus_exp",x=>sgn(x,1),r=>r.group,
  r=>`n=${r.n.toLocaleString("es")} · acierto ${pct(r.rate)} vs modelo ${pct(r.exp_rate)}`);
 document.querySelector("#fg-view-note").textContent=note;}
function renderTable(rows){document.querySelector("#fg-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.kicker}</td><td class="num">${r.n}</td>
 <td class="num">${pct(r.rate)}</td><td class="num">${r.mean_dist}</td>
 <td class="num">${sgn(r.excess_shrunk,1)}</td></tr>`).join("");}
fetch("../data/nfl_field_goals.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#fg-table",d.kickers_min50,renderTable,"excess_shrunk");
 document.querySelectorAll('input[name="fg-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#fg-view-note").textContent="No se pudieron cargar los datos.";});
