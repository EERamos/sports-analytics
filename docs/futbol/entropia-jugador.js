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

function render(){const v=document.querySelector('input[name="ej-view"]:checked').value;
 const cfg={players:[DATA.players.slice(0,20),"excess_joint_bits",x=>x.toFixed(3)],
  line:[DATA.by_line,"joint_entropy_bits",x=>x.toFixed(3)],
  corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#ej-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="players"?(r.team+" · pases "+num(r.passes)+" · conjunta "+r.joint_entropy_bits.toFixed(3)+" · exceso cond. "+r.excess_cond_bits.toFixed(3))
   :v==="line"?("pases "+num(r.passes)+" · condicional "+r.cond_entropy_bits.toFixed(3)+" · acierto "+pct(r.complete_pct,1))
   :("n="+r.players));
 document.querySelector("#ej-view-note").textContent={
  players:"Exceso conjunto máximo: Amrabat −0.155 bits. Nadie supera a su equipo.",
  line:"Defensa 5.141 y mediocampo 5.144; portero 3.483 conjunta pero 2.849 condicional.",
  corr:"Split-half r=0.875 (65); exceso condicional contra xT/pase r=−0.290."}[v];}
function renderTable(rows){document.querySelector("#ej-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${num(r.passes)}</td><td class="num">${r.joint_entropy_bits.toFixed(3)}</td><td class="num">${r.excess_joint_bits.toFixed(3)}</td><td class="num">${r.excess_cond_bits.toFixed(3)}</td><td class="num">${r.xt_per_pass.toFixed(4)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_entropy_player.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ej-view-table",DATA.players,renderTable,"excess_joint_bits");
 document.querySelectorAll('input[name="ej-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ej-view-note").textContent="No se pudieron cargar los datos.";});
