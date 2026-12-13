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

let tableRows=[];
function render(){const v=document.querySelector('input[name="bp-view"]:checked').value;
 const note=document.querySelector("#bp-view-note");
 if(v==="surface"||v==="era"){const rows=v==="surface"?DATA.by_surface.filter(r=>r.bp_faced>1000):DATA.by_era;
  bars("#bp-bars",rows,"save_resid_pp",x=>sgn(x),r=>r.group,
   r=>`salva ${pct(r.save_rate)} vs ${pct(r.save_exp_nonbp)} no BP · n=${r.bp_faced.toLocaleString("es")}`);
  note.textContent="Residuo de salvamento/100 contra nivel fuera de break point (negativo: se salva peor).";}
 else{const rows=(v==="savers"?DATA.savers_min300:DATA.converters_min300).slice(0,12);
  bars("#bp-bars",rows,"resid_shrunk_pp",x=>sgn(x),r=>r.player,
   r=>`n=${r.n.toLocaleString("es")} · obs ${pct(r.obs)} vs esp ${pct(r.exp_nonbp)}`);
  note.textContent=v==="savers"?"Top 12 salvadores por residuo encogido (mín. 300 enfrentados).":
   "Top 12 convertidores por residuo encogido (mín. 300 oportunidades).";
  tableRows=v==="savers"?DATA.savers_min300:DATA.converters_min300;
  renderTable(tableRows.slice().sort((a,b)=>b.resid_shrunk_pp-a.resid_shrunk_pp));}}
function renderTable(rows){document.querySelector("#bp-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${r.n.toLocaleString("es")}</td>
 <td class="num">${pct(r.obs)}</td><td class="num">${pct(r.exp_nonbp)}</td>
 <td class="num">${sgn(r.resid_shrunk_pp)}</td></tr>`).join("");}
fetch("../data/atp_break_points.json").then(r=>r.json()).then(d=>{DATA=d;
 tableRows=d.savers_min300;sortable("#bp-table",tableRows,renderTable,"resid_shrunk_pp");render();
 document.querySelectorAll('input[name="bp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#bp-view-note").textContent="No se pudieron cargar los datos.";});
