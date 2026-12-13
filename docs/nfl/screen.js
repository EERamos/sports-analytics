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
const num=v=>v.toLocaleString("es");
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);

let DATA=null;
function render(){const v=document.querySelector('input[name="sc-view"]:checked').value;
 const sub=r=>"n="+num(r.n)+" · EPA "+sgn(r.epa,3)+" · completos "+pct(r.comp_pct)+" · YAC "+r.yac_per_comp.toFixed(2);
 if(v==="blitz"){bars("#sc-bars",DATA.blitz_cut,"epa_resid",x=>sgn(x,3),r=>r.group,r=>sub(r)+" · YAC sobre esp. "+sgn(r.yac_over_expected));}
 else if(v==="down"){bars("#sc-bars",DATA.by_down,"epa",x=>sgn(x,3),r=>r.group,r=>sub(r)+" · cuota del down "+pct(r.screen_share_down));}
 else if(v==="anio"){bars("#sc-bars",DATA.by_year,"screen_share",x=>pct(x),r=>r.group,r=>"screens="+num(r.n)+" · EPA "+sgn(r.epa,3)+" · intentos "+num(r.attempts));}
 else{bars("#sc-bars",DATA.comparison,"epa_resid",x=>sgn(x,3),r=>r.group,r=>sub(r)+" · INT "+pct(r.int_pct,2)+" · negativo "+pct(r.negative_pct));}
 document.querySelector("#sc-view-note").textContent=v==="blitz"?"Screen vs blitz residuo −0.025; sin blitz −0.073.":v==="down"?"3º down screen: EPA −0.176, éxito 27.5%.":v==="anio"?"Cuota screen: 9.0% (2022) a 10.4% (2023), 9.1% en 2026 en curso.":"Residuo EPA: screen −0.060, corto no-screen −0.035, resto +0.038.";}
function renderTable(rows){document.querySelector("#sc-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.receiver}</td><td class="num">${r.screens}</td>
 <td class="num">${sgn(r.epa,3)}</td><td class="num">${r.yac_per_comp.toFixed(2)}</td>
 <td class="num">${sgn(r.yac_over_expected)}</td><td class="num">${r.td}</td></tr>`).join("");}
fetch("../data/nfl_screen.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sc-table",d.receivers,renderTable,"epa");
 document.querySelectorAll('input[name="sc-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sc-view-note").textContent="No se pudieron cargar los datos.";});
