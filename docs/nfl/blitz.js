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
let DATA=null;
function render(){const v=document.querySelector('input[name="bl-view"]:checked').value;
 if(v==="blitzers"){bars("#bl-bars",DATA.by_blitzers,"epa_resid",x=>x.toFixed(3),r=>r.group+" blitzer(s)",r=>"n="+num(r.n)+" · EPA "+r.epa.toFixed(3)+" · sack "+pct(r.sack_pct));}
 else if(v==="definiciones"){bars("#bl-bars",DATA.definitions,"epa",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · cuota "+pct(r.share));}
 else if(v==="situaciones"){bars("#bl-bars",DATA.situations,"blitz_share",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · EPA blitz "+r.epa_blitz.toFixed(3)+" vs "+r.epa_no_blitz.toFixed(3));}
 else if(v==="anos"){bars("#bl-bars",DATA.by_year,"blitz_share",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · rushers medios "+r.rush_mean.toFixed(2));}
 else{bars("#bl-bars",DATA.by_rushers,"epa",x=>x.toFixed(3),r=>r.group+" rushers",r=>"n="+num(r.n)+" · sack "+pct(r.sack_pct)+" · residuo "+r.epa_resid.toFixed(3));}
 document.querySelector("#bl-view-note").textContent=v==="blitzers"?"Residuo ajustado por down/distancia: 0 blitzers +0.007, 1 −0.009, 2+ −0.040.":v==="definiciones"?"Blitz FTN EPA 0.006; proxy rushers ≥5, 0.017: la definición importa. Blitz+PA 0.045.":v==="situaciones"?"Blitz en 25.3% de 1º down y 32.6% de 3º y 7+; ahí el EPA no mejora (−0.088 vs −0.083).":v==="anos"?"Cuota de blitz: 24.1% en 2022 a 31.3% en 2026 (en curso).":"EPA por rushers: ≤3 0.033, 4 0.029, 5 0.026, 6+ −0.012. El salto está en el sexto.";}
function renderTable(rows){document.querySelector("#bl-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${num(r.n)}</td>
 <td class="num">${pct(r.blitz_share)}</td><td class="num">${r.epa_blitz.toFixed(3)}</td>
 <td class="num">${r.epa_no_blitz.toFixed(3)}</td><td class="num">${r.diff_shrunk.toFixed(3)}</td>
 <td class="num">${r.resid_vs_rush_mix.toFixed(3)}</td></tr>`).join("");}
fetch("../data/nfl_blitz.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#bl-table",d.qbs,renderTable,"diff_shrunk");
 document.querySelectorAll('input[name="bl-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#bl-view-note").textContent="No se pudieron cargar los datos.";});
