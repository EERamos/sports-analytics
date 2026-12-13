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

let DATA=null;const BANDS=["16-20","11-15","6-10","1-5","goal_to_go"];
function render(){const v=document.querySelector('input[name="zr-view"]:checked').value;
 if(v==="entry"){const rows=BANDS.slice(0,4).map(b=>({label:"Entra en "+b,
   val:DATA.drives.by_entry_band[b].td_pct,n:DATA.drives.by_entry_band[b].drives,
   fg:DATA.drives.by_entry_band[b].fg_pct}));
  bars("#zr-bars",rows,"val",x=>pct(x),r=>r.label,r=>`${r.n} drives · FG ${pct(r.fg)}`);
  document.querySelector("#zr-note").textContent="Porcentaje de drives que acaban en touchdown según la yarda de primera entrada a la zona roja.";return;}
 const rows=[];BANDS.forEach(b=>["pass","run"].forEach(t=>{const c=DATA.by_band_and_type[b+"_"+t];
  rows.push({label:(b==="goal_to_go"?"Goal-to-go":b)+" · "+(t==="pass"?"pase":"carrera"),
   val:v==="epa"?c.epa_per_play:c.td_pct,n:c.plays,to:c.turnover_pct});}));
 bars("#zr-bars",rows,"val",x=>v==="epa"?sgn(x):pct(x),r=>r.label,
  r=>`${r.n} jugadas · turnover ${pct(r.to,2)}`);
 document.querySelector("#zr-note").textContent=v==="epa"
  ?"EPA por jugada (nflfastR) por banda y tipo: el pase gana fuera de la 10, la carrera dentro."
  :"Touchdown por jugada: en 1–5 pase y carrera anotan casi igual; el EPA los separa por el turnover.";}
function renderTable(rows){document.querySelector("#zr-table tbody").innerHTML=rows.slice(0,25).map(r=>`<tr>
 <td class="player">${r.team}</td><td class="num">${r.season}</td><td class="num">${r.plays}</td>
 <td class="num">${sgn(r.epa_per_play)}</td><td class="num">${pct(r.drive_td_pct)}</td>
 <td class="num">${pct(r.pass_share)}</td></tr>`).join("");}
fetch("../data/nfl_red_zone.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#zr-table",d.team_seasons_min80,renderTable,"epa_per_play");
 document.querySelectorAll('input[name="zr-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#zr-note").textContent="No se pudieron cargar los datos.";});
