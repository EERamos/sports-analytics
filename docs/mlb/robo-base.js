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
let DATA=null;
function render(){const v=document.querySelector('input[name="rb-view"]:checked').value;
 if(v==="be"){const rows=DATA.steal_breakeven.map(s=>({label:`${s.from} → ${s.to} · ${s.outs} outs`,
   val:s.breakeven_success_pct,sub:`gana +${s.gain_if_safe} · pierde −${s.loss_if_caught}`}));
  bars("#rb-bars",rows,"val",x=>x.toFixed(1)+"%",r=>r.label,r=>r.sub);
  document.querySelector("#rb-note").textContent="Éxito mínimo para que el robo pague, desde la matriz RE condicional a bola en juego.";return;}
 const rows=[];
 DATA.re_matrix_conditional_bip.forEach(r=>{[0,1,2].forEach(o=>{
   rows.push({label:`${r.bases} · ${o} outs`,val:r[`re_${o}out`],n:r[`n_${o}out`]});});});
 bars("#rb-bars",rows,"val",x=>x.toFixed(3),r=>r.label,r=>`${r.n} turnos BIP`);
 document.querySelector("#rb-note").textContent="Carreras esperadas restantes del medio inning, condicional a bola en juego (no es RE24 clásica).";}
function renderTable(rows){document.querySelector("#rb-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.from} → ${r.to}</td><td class="num">${r.outs}</td>
 <td class="num">+${r.gain_if_safe.toFixed(3)}</td><td class="num">−${r.loss_if_caught.toFixed(3)}</td>
 <td class="num">${r.breakeven_success_pct.toFixed(1)}%</td></tr>`).join("");}
fetch("../data/mlb_run_expectancy.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#rb-table",d.steal_breakeven,renderTable,"breakeven_success_pct");
 document.querySelectorAll('input[name="rb-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#rb-note").textContent="No se pudieron cargar los datos.";});
