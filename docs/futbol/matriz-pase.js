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


function render(){const v=document.querySelector('input[name="mp-view"]:checked').value;
 const cfg={third:[DATA.third_matrix,"xt_per_attempt",x=>x.toFixed(4)],
  channel:[DATA.channel_matrix,"xt_per_attempt",x=>x.toFixed(4)],
  entropy:[DATA.cond_entropy,"entropy_bits",x=>x.toFixed(3)]}[v];
 bars("#mp-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="entropy"?("n="+num(r.n)+" · destino top "+r.top_dest+" "+pct(r.top_dest_share,1))
   :("n="+num(r.n)+" · cuota origen "+pct(r.share_of_origin,1)+" · acierto "+pct(r.complete_pct,2)+" · xG/100 "+r.xg_after_per_100.toFixed(2)));
 document.querySelector("#mp-view-note").textContent={
  third:"Ataque a ataque: 12,980 (85.50% del origen), xT 0.0068 y 2.67 xG/100; defensivo a ataque solo 875 con acierto 23.77%.",
  channel:"Canal A a central xT 0.0058; el centro recibe el valor, los canales lo crean.",
  entropy:"Destino más abierto desde defensivo central (2.758 bits); más cerrado desde ataque canal B (1.602)."}[v];}
function renderTable(rows){document.querySelector("#mp-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.passer}</td><td class="num">${num(r.passes)}</td><td class="num">${pct(r.same_zone_share,1)}</td><td class="num">${pct(r.forward_third_share,1)}</td><td class="num">${r.dest_entropy_bits.toFixed(3)}</td><td class="num">${r.xt_per_pass.toFixed(4)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_matrix.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#mp-table",DATA.passers,renderTable,"dest_entropy_bits");
 document.querySelectorAll('input[name="mp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#mp-view-note").textContent="No se pudieron cargar los datos.";});
