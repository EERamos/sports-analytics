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
function render(){const v=document.querySelector('input[name="bt-view"]:checked').value;
 const indoorEvents=DATA.by_event.filter(r=>r.venue==="indoor");
 if(v==="ace"){const rows=[];DATA.by_venue.forEach(r=>{rows.push({group:r.group+" · aces",val:r.ace_pct,n:r.n});rows.push({group:r.group+" · dobles faltas",val:r.df_pct,n:r.n});});
  bars("#bt-bars",rows,"val",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" partidos");}
 else if(v==="favorito"){bars("#bt-bars",DATA.by_venue,"residual_per_100",x=>x.toFixed(2),r=>r.group,r=>"n="+num(r.n)+" · favorito gana "+pct(r.win_pct));}
 else if(v==="eventos"){bars("#bt-bars",indoorEvents,"residual_per_100",x=>x.toFixed(2),r=>r.event,r=>"n="+num(r.n)+" · favorito gana "+pct(r.win_pct));}
 else{bars("#bt-bars",DATA.by_venue,"serve_won_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · resto gana "+pct(r.return_won_pct));}
 document.querySelector("#bt-view-note").textContent=v==="ace"?"Aces 9.2% indoor-proxy contra 8.8% fuera; dobles faltas 3.3% contra 4.0%.":v==="favorito"?"Favorito vs Elo: −1.36/100 bajo techo, −2.30 fuera. El Elo sobreestima en dura.":v==="eventos"?"Por torneo indoor-proxy el favorito oscila: Stockholm +3.62, Tour Finals −5.47 (n=150).":"Saque ganado 65.0% bajo techo-proxy contra 64.0% al aire libre; resto 35.0% contra 36.0%.";}
function renderTable(rows){document.querySelector("#bt-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${r.n_indoor}</td>
 <td class="num">${r.residual_indoor.toFixed(2)}</td><td class="num">${r.residual_outdoor.toFixed(2)}</td>
 <td class="num">${r.diff_shrunk.toFixed(2)}</td></tr>`).join("");}
fetch("../data/atp_indoor.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#bt-table",d.players,renderTable,"diff_shrunk");
 document.querySelectorAll('input[name="bt-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#bt-view-note").textContent="No se pudieron cargar los datos.";});
