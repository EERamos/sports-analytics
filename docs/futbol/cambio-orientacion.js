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

function render(){const v=document.querySelector('input[name="sw-view"]:checked').value;
 if(v==="shot"){bars("#sw-bars",DATA.categories,"shot_after_pct",x=>pct(x),r=>r.group,r=>r.n.toLocaleString("es")+" pases · acierto "+pct(r.completion_pct));}
 else{const rows=v==="cat"?DATA.categories:DATA.dy_buckets;
  bars("#sw-bars",rows,"xt_added_per_attempt",x=>x.toFixed(4),r=>r.group,r=>r.n.toLocaleString("es")+" pases · Δx "+sgn(r.dx_mean,1));}
 document.querySelector("#sw-view-note").textContent=v==="cat"?"xT añadido por intento (no completado suma 0): el switch triplica al resto.":v==="dy"?"El xT por intento crece con el desplazamiento lateral |Δy|.":"% de posesiones que acaban en tiro tras el pase: ventaja pequeña del switch.";}
function renderTable(rows){document.querySelector("#sw-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td>${r.team}</td><td class="num">${r.carries}</td>
 <td class="num">${r.xt_pos}</td><td class="num">${r.xt_net}</td>
 <td class="num">${r.xt_pos_per_carry}</td><td class="num">${r.progressive}</td></tr>`).join("");}
fetch("../data/wc2022_switch_carries.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sw-table",d.carry_players,renderTable,"xt_pos");
 document.querySelectorAll('input[name="sw-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sw-view-note").textContent="No se pudieron cargar los datos.";});
