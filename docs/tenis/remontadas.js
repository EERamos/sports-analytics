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

const VIEWS={by_gap:"Remontada según brecha de ranking del que va set abajo (negativo = favorito).",
 by_first_set:"Perder el primer set en tiebreak remonta más: señal de paridad.",
 by_format:"Best-of-5 da más tiempo para corregir que best-of-3.",
 by_surface:"Por superficie la remontada apenas se mueve."};
function render(){const v=document.querySelector('input[name="rm-view"]:checked').value;
 bars("#rm-bars",DATA[v],"rate",x=>pct(x),r=>r.group,
  r=>`${r.n} veces set abajo · ${r.comebacks} remontadas`);
 document.querySelector("#rm-view-note").textContent=VIEWS[v];}
function renderTable(rows){document.querySelector("#rm-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${r.down}</td><td class="num">${r.comebacks}</td>
 <td class="num">${pct(r.rate)}</td><td class="num">${pct(r.rate_shrunk)}</td></tr>`).join("");}
fetch("../data/atp_comeback.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#rm-table",d.players,renderTable,"rate_shrunk");
 document.querySelectorAll('input[name="rm-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#rm-view-note").textContent="No se pudieron cargar los datos.";});
