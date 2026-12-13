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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);

let DATA=null;
function render(){const v=document.querySelector('input[name="hs-view"]:checked').value;
 const rows=v==="superficie"?DATA.by_surface:v==="nivel"?DATA.by_level:v==="resultado"?DATA.by_result:DATA.by_sets;
 bars("#hs-bars",rows,"hold_pct",x=>pct(x),r=>r.group,r=>"juegos saque "+num(r.sv_games)+" · break resto "+pct(r.break_pct_return)+" · BP salvados "+pct(r.bp_saved_pct));
 document.querySelector("#hs-view-note").textContent=v==="superficie"?"Hierba 83.3%, dura 80.2%, arcilla 76.2%.":v==="nivel"?"Finales 82.8% (élite), Davis 77.2%; Slam y Masters 79.3%.":v==="resultado"?"Ganador 88.0% de hold, perdedor 70.5%: selección declarada.":"Bo5 a 3 sets 78.1% contra 79.8% a 5 sets: paridad, no frescura.";}
function renderTable(rows){document.querySelector("#hs-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${num(r.sv_games)}</td>
 <td class="num">${pct(r.hold_pct)}</td><td class="num">${pct(r.hold_shrunk)}</td>
 <td class="num">${pct(r.break_pct_return)}</td><td class="num">${pct(r.bp_saved_pct)}</td></tr>`).join("");}
fetch("../data/atp_hold_sets.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#hs-table",d.players,renderTable,"hold_shrunk");
 document.querySelectorAll('input[name="hs-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#hs-view-note").textContent="No se pudieron cargar los datos.";});
