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

function render(){const v=document.querySelector('input[name="eg-view"]:checked').value;
 const cfg={state:[DATA.by_state,"joint_entropy_bits",x=>x.toFixed(3)],
  collapsed:[DATA.by_collapsed,"joint_entropy_bits",x=>x.toFixed(3)],
  cross:[DATA.state_x_phase,"joint_entropy_bits",x=>x.toFixed(3)],
  exact:[DATA.by_exact_diff,"joint_entropy_bits",x=>x.toFixed(3)],
  corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#eg-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="corr"?("n="+r.groups+" grupos")
   :("pases "+num(r.passes)+" · condicional "+r.cond_entropy_bits.toFixed(3)+" · acierto "+pct(r.complete_pct,1)));
 document.querySelector("#eg-view-note").textContent={
  state:"+1 5.281 bits; empatado 5.252; ≥+2 5.200; ≤−2 5.236.",
  collapsed:"Perdiendo 5.246; empatado 5.252; ganando 5.256: colapsado, casi nada.",
  cross:"Desde el 75': +1 acierta 68.93%; ≥+2 marca 5.158 bits y 86.88%.",
  exact:"Diferencial +5: 4.834 bits (229 pases); −4: 5.099 (539).",
  corr:"Entropía contra acierto r=-0.941 entre solo 5 estados: cautela."}[v];}
function renderTable(rows){document.querySelector("#eg-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.state}</td><td class="num">${num(r.passes)}</td><td class="num">${fx(r.joint_entropy_bits)}</td><td class="num">${fx(r.cond_entropy_bits)}</td><td class="num">${sg(r.excess_vs_tied_bits,3)}</td><td class="num">${pct(r.complete_pct,1)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_entropy_game_state.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#eg-view-table",DATA.by_state,renderTable,"joint_entropy_bits");
 document.querySelectorAll('input[name="eg-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#eg-view-note").textContent="No se pudieron cargar los datos.";});
