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

function render(){const v=document.querySelector('input[name="em-view"]:checked').value;
 const cfg={teams:[DATA.teams,"joint_entropy_bits",x=>x.toFixed(3)],
  cond:[DATA.teams,"cond_entropy_bits",x=>x.toFixed(3)],
  volume:[DATA.by_volume,"joint_entropy_bits",x=>x.toFixed(3)]}[v];
 bars("#em-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="volume"?("equipos "+r.teams+" · pases media "+num(r.passes_mean)+" · condicional "+r.cond_entropy_bits.toFixed(3))
   :("pases "+num(r.passes)+" · celdas efectivas "+r.effective_cells.toFixed(1)+" · info mutua "+r.mutual_info_bits.toFixed(3)+" · acierto "+pct(r.complete_pct,1)));
 document.querySelector("#em-view-note").textContent={
  teams:"Irán 5.367 bits (41.3 celdas efectivas); España 5.034 (32.8). Liga 5.257.",
  cond:"Destino menos predecible dado el origen: Polonia 2.313 bits; más predecible: Arabia Saudita 2.080.",
  volume:"3 partidos: 5.240 bits de media; 6-7 partidos: 5.164. Avanzar cierra la matriz."}[v];}
function renderTable(rows){document.querySelector("#em-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.passer}</td><td class="num">${num(r.passes)}</td><td class="num">${r.joint_entropy_bits.toFixed(3)}</td><td class="num">${r.cond_entropy_bits.toFixed(3)}</td><td class="num">${r.mutual_info_bits.toFixed(3)}</td><td class="num">${r.xt_per_pass.toFixed(4)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_matrix_entropy_team.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#em-view-table",DATA.passers,renderTable,"joint_entropy_bits");
 document.querySelectorAll('input[name="em-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#em-view-note").textContent="No se pudieron cargar los datos.";});
