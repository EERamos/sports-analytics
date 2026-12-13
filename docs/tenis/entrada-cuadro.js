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

function render(){const v=document.querySelector('input[name="en-view"]:checked').value;
 const rows=v==="surf"?DATA.by_surface:v==="nivel"?DATA.by_level:DATA.groups;
 bars("#en-bars",rows,"residual_per_100",x=>sgn(x,2),r=>r.group,r=>"n="+r.n.toLocaleString("es")+" · gana "+pct(r.win_pct)+" vs "+pct(r.expected_pct));
 document.querySelector("#en-view-note").textContent=v==="grupo"?"Residuo/100: Q +4.25, WC −2.33, LL −1.04, directo no sembrado +0.07.":v==="surf"?"Q: arcilla +5.06, dura +4.49, césped +0.14. WC en arcilla −4.92.":"Q en Masters +7.42; WC en 250/500 −3.40; LL en Slam −5.47 (n=164).";}
function renderTable(rows){document.querySelector("#en-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.group}</td><td class="num">${r.n.toLocaleString("es")}</td>
 <td class="num">${pct(r.win_pct)}</td><td class="num">${pct(r.expected_pct)}</td>
 <td class="num">${sgn(r.residual_per_100,2)}</td></tr>`).join("");}
fetch("../data/atp_entry_types.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#en-table",d.groups,renderTable,"residual_per_100");
 document.querySelectorAll('input[name="en-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#en-view-note").textContent="No se pudieron cargar los datos.";});
