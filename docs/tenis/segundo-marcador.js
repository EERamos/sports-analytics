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
let DATA=null;
function render(){const v=document.querySelector('input[name="sm-view"]:checked').value;
 if(v==="tiebreaks"){bars("#sm-bars",DATA.by_tiebreaks,"second_won_pct",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · DF "+pct(r.df_pct_second,2));}
 else if(v==="superficie"){bars("#sm-bars",DATA.state_x_surface,"second_won_pct",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · ace "+pct(r.ace_pct,2));}
 else if(v==="ganador"){bars("#sm-bars",DATA.state_x_won,"second_won_pct",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · DF "+pct(r.df_pct_second,2));}
 else{bars("#sm-bars",DATA.by_state,"second_won_pct",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · DF "+pct(r.df_pct_second,2)+" · ace "+pct(r.ace_pct,2));}
 document.querySelector("#sm-view-note").textContent=v==="tiebreaks"?"0 tiebreaks 49.53%; 2+ tiebreaks 53.60%: selección de sacadores.":v==="superficie"?"Hierba con tiebreak 53.63%, el extremo del proxy.":v==="ganador"?"Ganador 57.57%→53.07%; perdedor 42.45%→48.87%: convergencia.":"Rutina 49.54%, con tiebreak 52.40%, decisivo 50.93%. Proxy ex-post.";}
function renderTable(rows){document.querySelector("#sm-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.n_tight)}</td><td class="num">${pct(r.second_tight_pct,2)}</td><td class="num">${pct(r.second_routine_pct,2)}</td><td class="num">${r.diff_shrunk_pp.toFixed(2)}</td></tr>`).join("");}
fetch("../data/atp_second_serve_score_state.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sm-table",DATA.players,renderTable,"diff_shrunk_pp");
 document.querySelectorAll('input[name="sm-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sm-view-note").textContent="No se pudieron cargar los datos.";});
