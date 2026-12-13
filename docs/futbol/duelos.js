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
const sgn=(v,d=3)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;

function render(){const v=document.querySelector('input[name="du-view"]:checked').value;
 if(v==="zona"){bars("#du-bars",DATA.aerial_zones,"won_pct",x=>pct(x),r=>r.group,r=>r.won+" ganados · "+r.lost+" perdidos");}
 else if(v==="tiro"){bars("#du-bars",DATA.categories,"shot_for_10s_pct",x=>pct(x),r=>r.group,r=>"n="+r.n.toLocaleString("es"));}
 else{bars("#du-bars",DATA.categories,"xg_net_10s",x=>sgn(x,4),r=>r.group,r=>"n="+r.n.toLocaleString("es")+" · tiro "+pct(r.shot_for_10s_pct));}
 document.querySelector("#du-view-note").textContent=v==="cat"?"xG neto a 10 s: aéreo +0.0008/−0.0008; tackle +0.0039/−0.0038.":v==="zona"?"% aéreo ganado: 56.3% en tercio propio, 50.0% en el medio, 43.7% en el rival.":"Tiro propio en 10 s: 50/50 ganado 5.8% (muestra chica), aéreo ~2.6% gane o pierda.";}
function renderTable(rows){document.querySelector("#du-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td>${r.team}</td><td class="num">${r.aerials}</td>
 <td class="num">${pct(r.won_pct)}</td><td class="num">${sgn(r.xg_net_10s_per,4)}</td></tr>`).join("");}
fetch("../data/wc2022_duels.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#du-table",d.players,renderTable,"won_pct");
 document.querySelectorAll('input[name="du-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#du-view-note").textContent="No se pudieron cargar los datos.";});
