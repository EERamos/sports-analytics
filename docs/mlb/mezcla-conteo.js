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
function render(){const v=document.querySelector('input[name="mc-view"]:checked').value;
 const cfg={entropy:["entropy_bits",x=>x.toFixed(3)],fastball:["fastball_share",x=>pct(x,1)],
  breaking:["breaking_share",x=>pct(x,1)],xwoba:["xwoba",x=>x.toFixed(3)]}[v];
 bars("#mc-bars",DATA.by_count,cfg[0],cfg[1],r=>r.group,
  r=>"n="+num(r.n)+" · dominante "+r.top_type+" "+pct(r.top_type_share,1));
 document.querySelector("#mc-view-note").textContent={
  entropy:"Entropía máxima en 0-1 (2.959 bits); mínima en 3-0 (1.574).",
  fastball:"Rectas: 94.29% en 3-0 contra 41.05% en 0-2.",
  breaking:"Rompientes: 39.09% en 0-2 contra 4.08% en 3-0.",
  xwoba:"xwOBA al contacto: 0.463 en 3-0 (245 BIP) contra 0.325 en 0-2."}[v];}
function renderTable(rows){document.querySelector("#mc-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.label}</td><td class="num">${num(r.n)}</td><td class="num">${pct(r.share_0_0,2)}</td><td class="num">${pct(r.share_3_0,2)}</td><td class="num">${pct(r.share_0_2,2)}</td><td class="num">${pct(r.share_3_2,2)}</td><td class="num">${r.gap_0_2_pp.toFixed(2)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_mix_count.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#mc-table",DATA.mix,renderTable,"gap_0_2_pp");
 document.querySelectorAll('input[name="mc-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#mc-view-note").textContent="No se pudieron cargar los datos.";});
