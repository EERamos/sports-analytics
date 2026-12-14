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
const sgn=(v,d=3)=>(v>=0?"+":"")+v.toFixed(d);

let DATA=null;
function render(){const v=document.querySelector('input[name="es-view"]:checked').value;
 const rows=DATA.archetype_pairs.filter(r=>r.archetype!==r.vs)
  .map(r=>({...r,label:`${r.archetype} vs ${r.vs}`,
    residual:r.residual_wins_per100_vs_rank,winpct:100*(r.win_pct-0.5)}))
  .sort((a,b)=>b[v]-a[v]);
 bars("#es-bars",rows,v,x=>sgn(x,2),r=>r.label,r=>`${r.directed_matches} dirigidos · ${pct(r.win_pct)} victorias`);
 document.querySelector("#es-note").textContent=v==="residual"
  ?"Residuo = victorias reales menos esperadas por ranking, por 100 partidos dirigidos."
  :"Desviación del % de victorias respecto al 50% (puntos porcentuales).";}
function renderTable(rows){document.querySelector("#es-table tbody").innerHTML=rows.slice(0,25).map(r=>`<tr>
 <td class="player">${r.player}</td><td class="team-cell">${r.archetype}</td>
 <td class="num">${pct(r.ace_pct,2)}</td><td class="num">${pct(r.serve_won_pct)}</td>
 <td class="num">${pct(r.return_won_pct)}</td><td class="num">${r.height_cm??"-"}</td></tr>`).join("");}
fetch("../data/atp_matchup_styles.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#es-table",d.players,renderTable,"return_won_pct");
 document.querySelectorAll('input[name="es-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#es-note").textContent="No se pudieron cargar los datos.";});
