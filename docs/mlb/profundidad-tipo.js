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

function render(){const v=document.querySelector('input[name="pt-view"]:checked').value;
 if(v==="mix"){bars("#pt-bars",DATA.mix,"share_gap_pp",x=>x.toFixed(2)+" pp",r=>r.label,
   r=>"n="+num(r.n)+" · xwOBA "+r.xwoba_first.toFixed(3)+" → "+r.xwoba_deep.toFixed(3));}
 else if(v==="depth"){bars("#pt-bars",DATA.by_depth,"xwoba",x=>x.toFixed(3),r=>r.group,
   r=>"n="+num(r.n)+" · HR "+pct(r.hr_pct,2));}
 else{bars("#pt-bars",DATA.by_type_depth.filter(r=>r.depth==="4º–6º"),"xwoba",x=>x.toFixed(3),r=>r.group,
   r=>"n="+num(r.n)+" · cuota "+pct(r.share_of_depth,2));}
 document.querySelector("#pt-view-note").textContent={
  mix:"Sinker −7.73 pp de mezcla; cambio +4.72 pp. Selección, no secuencia.",
  depth:"xwOBA 0.372 al 1º contra 0.356 en 4º–6º, condicional a BIP.",
  type:"Profundo (4º–6º): FF xwOBA 0.383, el más alto; cambio el más bajo."}[v];}
function renderTable(rows){document.querySelector("#pt-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.label}</td><td class="num">${num(r.n)}</td><td class="num">${pct(r.share_first,2)}</td><td class="num">${pct(r.share_deep,2)}</td><td class="num">${r.xwoba_first.toFixed(3)}</td><td class="num">${r.xwoba_deep.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_pa_depth_pitch_type.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pt-table",DATA.mix,renderTable,"share_gap_pp");
 document.querySelectorAll('input[name="pt-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pt-view-note").textContent="No se pudieron cargar los datos.";});
