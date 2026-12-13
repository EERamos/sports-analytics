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
const sgn=(v,d=3)=>(v==null?"—":(v>=0?"+":"")+v.toFixed(d));
let DATA=null;
function render(){const v=document.querySelector('input[name="to-view"]:checked').value;
 if(v==="reloj"){bars("#to-bars",DATA.by_clock,"next_resid_signed",x=>sgn(x),r=>r.group,r=>"n="+num(r.n)+" · WP del que pide "+pct(r.caller_wp));}
 else if(v==="rol"){bars("#to-bars",DATA.by_role.filter(r=>r.next_resid_signed!=null),"next_resid_signed",x=>sgn(x),r=>r.group,r=>"n="+num(r.n)+" · WP "+pct(r.caller_wp));}
 else if(v==="icing"){bars("#to-bars",DATA.fg_icing,"made_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · distancia media "+r.dist_mean.toFixed(1));}
 else if(v==="sinusar"){bars("#to-bars",DATA.unused,"win_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" equipo-partido");}
 else{bars("#to-bars",DATA.by_quarter,"share",x=>pct(x),r=>"Cuarto "+r.group,r=>"n="+num(r.n)+" · residuo siguiente "+sgn(r.next_resid_signed));}
 document.querySelector("#to-view-note").textContent=v==="reloj"?"59.0% en los últimos 2:00 de mitad; residuo +0.018. En 2:00-5:00, +0.119 (WP 27.0%: se pide perdiendo).":v==="rol"?"Ofensiva siguiente +0.048; defensiva siguiente +0.037. Proxy firmado, no efecto causal.":v==="icing"?"FG 50+ con icing: 59.4% contra 69.5% sin (448 icing); en 40-49, empate. Selección declarada.":v==="sinusar"?"Guardar timeouts en la 2ª mitad acompaña ganar (selección: quien gana no los necesita), no lo causa.":"Q2 y Q4 concentran 89.3% de los timeouts pedidos.";}
function renderTable(rows){document.querySelector("#to-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.games}</td><td class="num">${r.per_game.toFixed(2)}</td><td class="num">${pct(r.late_share)}</td><td class="num">${pct(r.early_share)}</td><td class="num">${sgn(r.next_resid_signed)}</td></tr>`).join("");}
fetch("../data/nfl_timeouts.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#to-table",DATA.teams,renderTable,"per_game");
 document.querySelectorAll('input[name="to-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#to-view-note").textContent="No se pudieron cargar los datos.";});
