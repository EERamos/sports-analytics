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
const fx=(v,d=3)=>v==null?"-":v.toFixed(d);
const sg=(v,d=2)=>(v>0?"+":"")+v.toFixed(d);
let DATA=null;

function render(){const v=document.querySelector('input[name="ef-view"]:checked').value;
 const cfg={formations:[DATA.formations.filter(r=>r.passes>=438),"joint_entropy_bits",x=>x.toFixed(3)],
  back:[DATA.by_back_line,"joint_entropy_bits",x=>x.toFixed(3)],
  segment:[DATA.by_segment,"joint_entropy_bits",x=>x.toFixed(3)],
  corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#ef-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="corr"?("n="+r.formations+" formaciones")
   :("pases "+num(r.passes)+" · condicional "+r.cond_entropy_bits.toFixed(3)+" · acierto "+pct(r.complete_pct,1)+(r.teams?" · "+r.teams+" equipos":"")));
 document.querySelector("#ef-view-note").textContent={
  formations:"4-4-2 5.343 bits; 3-5-2 5.288; 4-3-3 5.204 (formaciones 438+ pases en barras; tabla completa).",
  back:"Línea de 3: 5.269 bits; línea de 4: 5.249.",
  segment:"Tras cambio táctico 5.274 contra dibujo inicial 5.237.",
  corr:"Entropía contra acierto r=-0.658 (9 formaciones 1,000+)."}[v];}
function renderTable(rows){document.querySelector("#ef-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.formation}</td><td class="num">${num(r.passes)}</td><td class="num">${fx(r.joint_entropy_bits)}</td><td class="num">${fx(r.cond_entropy_bits)}</td><td class="num">${sg(r.excess_vs_league_bits,3)}</td><td class="num">${pct(r.complete_pct,1)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_entropy_formation.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ef-view-table",DATA.formations,renderTable,"joint_entropy_bits");
 document.querySelectorAll('input[name="ef-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ef-view-note").textContent="No se pudieron cargar los datos.";});
