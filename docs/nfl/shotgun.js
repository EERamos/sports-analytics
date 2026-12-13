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

const epa=v=>(v>=0?"+":"")+v.toFixed(3);
function render(){const v=document.querySelector('input[name="sg-view"]:checked').value;
 if(v==="down"){bars("#sg-bars",DATA.by_down,"epa_per_play",epa,r=>r.group,r=>"n="+num(r.n)+" · pase "+pct(r.pass_rate,0)+" · por avanzar "+r.ydstogo_mean);}
 else if(v==="distancia"){bars("#sg-bars",DATA.by_dist,"epa_adj",epa,r=>r.group,r=>"n="+num(r.n)+" · EPA crudo "+epa(r.epa_per_play));}
 else if(v==="cuota"){bars("#sg-bars",DATA.by_year,"shotgun_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · pass rate "+pct(r.pass_rate));}
 else{bars("#sg-bars",DATA.by_type,"epa_adj",epa,r=>r.group,r=>"n="+num(r.n)+" · EPA crudo "+epa(r.epa_per_play)+" · éxito "+pct(r.success_pct));}
 document.querySelector("#sg-view-note").textContent=v==="down"?"3er down bajo centro va a 2.3 yardas; shotgun a 7.5. Sin distancia, la comparación engaña.":v==="distancia"?"Solo a 1-3 yardas gana bajo centro también ajustado (+0.016 contra -0.012).":v==="cuota"?"Shotgun 72.0% en 2023 a 61.7% en 2026 (en curso): la liga se baja.":"Pase bajo centro +0.065 ajustado y carrera shotgun +0.017: rinde lo que contradice el anuncio.";}
function renderTable(rows){document.querySelector("#sg-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${pct(r.shotgun_pct)}</td><td class="num">${epa(r.epa_shotgun)}</td><td class="num">${epa(r.epa_under)}</td><td class="num">${epa(r.epa_adj_shotgun)}</td><td class="num">${epa(r.epa_adj_under)}</td><td class="num">${pct(r.pass_rate)}</td></tr>`).join("");}
fetch("../data/nfl_shotgun_under_center.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sg-table",DATA.teams,renderTable,"shotgun_pct");
 document.querySelectorAll('input[name="sg-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sg-view-note").textContent="No se pudieron cargar los datos.";});
