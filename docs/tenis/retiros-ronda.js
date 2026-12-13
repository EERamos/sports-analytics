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
function render(){const v=document.querySelector('input[name="rr-view"]:checked').value;
 const main=DATA.by_round.filter(r=>!["RR","BR"].includes(r.round));
 if(v==="retiro"){bars("#rr-bars",main,"ret_rate_started",x=>pct(x,2),r=>r.group,r=>"n="+num(r.started)+" · "+r.ret+" RET");}
 else if(v==="wo"){bars("#rr-bars",main,"wo_rate_scheduled",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · "+r.wo+" W/O");}
 else if(v==="nivel"){bars("#rr-bars",DATA.by_level_group,"incomplete_rate",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n));}
 else{bars("#rr-bars",main,"incomplete_rate",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · "+r.ret+" RET · "+r.wo+" W/O");}
 document.querySelector("#rr-view-note").textContent=v==="retiro"?"Retiro máximo en R128 (3.75%), mínimo en la final (1.09%).":v==="wo"?"Walkover: 0 en R128, pico en cuartos (1.80%). 60.0% cae en octavos/cuartos.":v==="nivel"?"Grand Slam en zona media: 5.74% no completado, lo más alto.":"Cuartos no se completa 4.84%; la final, solo 1.36%.";}
function renderTable(rows){document.querySelector("#rr-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${r.ret}</td><td class="num">${r.wo}</td><td class="num">${pct(r.incomplete_rate,2)}</td></tr>`).join("");}
fetch("../data/atp_retirement_round.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#rr-table",DATA.by_round,renderTable,"n");
 document.querySelectorAll('input[name="rr-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#rr-view-note").textContent="No se pudieron cargar los datos.";});
