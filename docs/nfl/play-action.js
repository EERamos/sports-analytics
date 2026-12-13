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
function render(){const v=document.querySelector('input[name="pa-view"]:checked').value;
 if(v==="formation"){const rows=[];
  [["shotgun","Shotgun"],["bajo_centro","Bajo centro"]].forEach(([k,label])=>{
   [["pa","con engaño"],["no_pa","sin engaño"]].forEach(([t,tl])=>{
    const c=DATA.by_formation[k+"_"+t];
    rows.push({label:label+" · "+tl,val:c.epa_per_play,n:c.plays,sack:c.sack_pct});});});
  bars("#pa-bars",rows,"val",x=>sgn(x),r=>r.label,r=>`${r.n} pases · sack ${pct(r.sack)}`);
  document.querySelector("#pa-note").textContent="EPA por pase según formación y engaño (FTN charting 2022–2026).";return;}
 const rows=[];[1,2,3,4].forEach(d=>{[["pa","con engaño"],["no_pa","sin engaño"]].forEach(([t,tl])=>{
   const c=DATA.by_down[d+"_"+t];
   rows.push({label:d+"º down · "+tl,val:v==="adj"?c.epa_adj_context:c.epa_per_play,n:c.plays});});});
 bars("#pa-bars",rows,"val",x=>sgn(x),r=>r.label,r=>`${r.n} pases`);
 document.querySelector("#pa-note").textContent=v==="adj"
  ?"EPA menos la media de su cubeta down × distancia × zona: el engaño sobrevive al ajuste."
  :"EPA por pase por down: el play-action vive en 1er down y casi no existe en 3º.";}
function renderTable(rows){document.querySelector("#pa-table tbody").innerHTML=rows.slice(0,30).map(r=>`<tr>
 <td class="player">${r.team}</td><td class="num">${r.season}</td><td class="num">${r.plays}</td>
 <td class="num">${pct(r.pa_share)}</td><td class="num">${sgn(r.pa_epa_per_play)}</td>
 <td class="num">${sgn(r.epa_per_play)}</td></tr>`).join("");}
fetch("../data/nfl_play_action.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pa-table",d.team_seasons_min150,renderTable,"pa_share");
 document.querySelectorAll('input[name="pa-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pa-note").textContent="No se pudieron cargar los datos.";});
