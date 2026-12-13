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
const fx=(v,d=3)=>v==null?"—":v.toFixed(d);
const sg=(v,d=2)=>(v>0?"+":"")+v.toFixed(d);
let DATA=null;
function render(){const v=document.querySelector('input[name="esp-view"]:checked').value;
 const cfg={group:[DATA.by_switch_group,"joint_entropy_bits",x=>x.toFixed(3)],exact:[DATA.exact_counts,"joint_entropy_bits",x=>x.toFixed(3)],dy30:[DATA.dy30_groups,"joint_entropy_bits",x=>x.toFixed(3)],first:[DATA.first_pass_only,"joint_entropy_bits",x=>x.toFixed(3)],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#esp-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" grupos"):("pases "+num(r.passes)+" · acierto "+pct(r.complete_pct,1)+" · xT/pase "+fx(r.xt_per_pass,4)));
 document.querySelector("#esp-view-note").textContent={group:"0 switches 5.141; 1 switch 5.339; 2+ 5.295 bits.",exact:"Conteo exacto: pico en 1; 3+ baja a 5.231 (35 posesiones).",dy30:"|Δy|≥30: pico también en 1 switch (5.318 bits).",first:"Solo 1º pase: 2+ cae a 4.811 bits.",corr:"Perímetro vs entropía r=0.703 (4 conteos exactos)."}[v];}
function renderTable(rows){document.querySelector("#esp-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.passes)}</td><td class="num">${fx(r.joint_entropy_bits)}</td><td class="num">${pct(r.complete_pct,1)}</td><td class="num">${fx(r.xt_per_pass,4)}</td><td class="num">${pct(r.shot_possession_pct,1)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_entropy_possession_switch_count.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#esp-view-table",DATA.by_switch_group,renderTable,"joint_entropy_bits");
 document.querySelectorAll('input[name="esp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#esp-view-note").textContent="No se pudieron cargar los datos.";});
