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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;


const VIEWS={epa_per:[x=>sgn(x,3),"EPA por jugada según WP en posesión: los extremos no inflan, castigan."],
 pass_rate:[x=>pct(x),"Cuota de pase según WP: perdiendo feo se pasa el 77%, ganando feo el 35%."],
 yards_per:[x=>x.toFixed(2),"Yardas por jugada según WP: sin regalo defensivo medible en el extremo perdedor."],
 int_rate_pass:[x=>pct(x,2),"Intercepciones por pase según WP: el riesgo sube perdiendo feo."]};
function render(){const v=document.querySelector('input[name="gt-view"]:checked').value;
 const [fmt,note]=VIEWS[v];
 bars("#gt-bars",DATA.by_wp,v,fmt,r=>r.group,r=>`${r.n} jugadas · ${pct(r.share)} del total`);
 document.querySelector("#gt-view-note").textContent=note;}
function renderTable(rows){document.querySelector("#gt-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.qb}</td><td class="num">${r.dropbacks}</td>
 <td class="num">${sgn(r.epa_per,3)}</td><td class="num">${pct(r.garbage_yards_share)}</td>
 <td class="num">${r.epa_neutral==null?"—":sgn(r.epa_neutral,3)}</td>
 <td class="num">${r.epa_losing_big==null?"—":sgn(r.epa_losing_big,3)}</td></tr>`).join("");}
fetch("../data/nfl_garbage_time.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#gt-table",d.qbs,renderTable,"garbage_yards_share");
 document.querySelectorAll('input[name="gt-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#gt-view-note").textContent="No se pudieron cargar los datos.";});
