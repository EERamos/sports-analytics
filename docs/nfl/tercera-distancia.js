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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);

let DATA=null;
function render(){const v=document.querySelector('input[name="td-view"]:checked').value;
 if(v==="bandas"){bars("#td-bars",DATA.bands,"conv_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · EPA "+sgn(r.epa,3));}
 else if(v==="epa"){bars("#td-bars",DATA.bands,"epa",x=>sgn(x,3),r=>r.group,r=>"n="+num(r.n)+" · conversión "+pct(r.conv_pct));}
 else if(v==="equipos"){bars("#td-bars",DATA.teams,"resid_shrunk",x=>sgn(x),r=>r.team,r=>"n="+num(r.n)+" · conversión "+pct(r.conv_pct)+" · esperado "+pct(r.expected_pct));}
 else{bars("#td-bars",DATA.curve,"conv_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · pase "+pct(r.pass_share)+" · EPA "+sgn(r.epa,3));}
 document.querySelector("#td-view-note").textContent=v==="bandas"?"Carrera convierte más hasta 3º y 9; en 10+ manda el pase (20.8% contra 16.4%).":v==="epa"?"EPA carrera positivo en toda banda: selección situacional, no receta.":v==="equipos"?"Buffalo +5.35 encogido, Carolina −4.12; persistencia entre temporadas r=0.336.":"69.3% en 3º y 1 → 9.9% en 3º y 15+, sin meseta.";}
function renderTable(rows){document.querySelector("#td-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.qb}</td><td class="num">${num(r.n)}</td>
 <td class="num">${pct(r.conv_pct)}</td><td class="num">${pct(r.expected_pct)}</td>
 <td class="num">${sgn(r.resid_shrunk)}</td><td class="num">${sgn(r.epa,3)}</td></tr>`).join("");}
fetch("../data/nfl_third_down.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#td-table",d.qbs,renderTable,"resid_shrunk");
 document.querySelectorAll('input[name="td-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#td-view-note").textContent="No se pudieron cargar los datos.";});
