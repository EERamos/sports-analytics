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
let DATA=null;

function render(){const v=document.querySelector('input[name="ep-view"]:checked').value;
 const cfg={positions:[DATA.positions,"joint_entropy_bits",x=>x.toFixed(3)],
  line:[DATA.by_line,"joint_entropy_bits",x=>x.toFixed(3)],
  pairs:[DATA.left_right_pairs,"gap_left_minus_right_bits",x=>(x>0?"+":"")+x.toFixed(3)],
  corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#ep-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="positions"?(r.line+" · pases "+num(r.passes)+" · condicional "+r.cond_entropy_bits.toFixed(3)+" · acierto "+pct(r.complete_pct,1))
   :v==="line"?("pases "+num(r.passes)+" · condicional "+r.cond_entropy_bits.toFixed(3))
   :v==="pairs"?("izq. "+r.left_joint_bits.toFixed(3)+" ("+num(r.left_passes)+") · der. "+r.right_joint_bits.toFixed(3)+" ("+num(r.right_passes)+")")
   :("n="+r.positions));
 document.querySelector("#ep-view-note").textContent={
  positions:"Pivotes 5.128/5.126/5.119 bits; carrileros 3.676/3.542; portero 3.483.",
  line:"Defensa 5.141 y mediocampo 5.144; la posición exacta separa lo que la línea aplana.",
  pairs:"Simetría: Defensive Midfield +0.009 bits; mayor brecha +0.232 con n chico.",
  corr:"Exceso vs línea contra xT/pase r=−0.562 (21 posiciones 500+)."}[v];}
function renderTable(rows){document.querySelector("#ep-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.position}</td><td class="num">${num(r.passes)}</td><td class="num">${fx(r.joint_entropy_bits)}</td><td class="num">${fx(r.cond_entropy_bits)}</td><td class="num">${fx(r.excess_vs_line_bits)}</td><td class="num">${pct(r.complete_pct,1)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_entropy_position.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ep-view-table",DATA.positions,renderTable,"joint_entropy_bits");
 document.querySelectorAll('input[name="ep-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ep-view-note").textContent="No se pudieron cargar los datos.";});
