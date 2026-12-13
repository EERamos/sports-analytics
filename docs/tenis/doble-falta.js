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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);

let DATA=null;
function render(){const v=document.querySelector('input[name="df-view"]:checked').value;
 if(v==="df"){bars("#df-bars",DATA.by_surface,"df_per_second_pct",x=>pct(x),r=>r.group,r=>"DF="+num(r.df)+" · costo/DF "+r.cost_per_df_pts.toFixed(3));}
 else if(v==="resultado"){bars("#df-bars",DATA.by_result,"cost_pts_per_match",x=>x.toFixed(2),r=>r.group,r=>"DF/2º "+pct(r.df_per_second_pct)+" · costo/DF "+r.cost_per_df_pts.toFixed(3));}
 else if(v==="sens"){bars("#df-bars",DATA.sensitivity,"gain_pts_per_100_second",x=>x.toFixed(2),r=>r.group,r=>"puede caer el 2º sin DF hasta "+r.max_win_non_df_drop_pp.toFixed(2)+" pp");}
 else{bars("#df-bars",DATA.by_surface,"cost_pts_per_match",x=>x.toFixed(2),r=>r.group,r=>"DF/2º "+pct(r.df_per_second_pct)+" · costo/DF "+r.cost_per_df_pts.toFixed(3));}
 document.querySelector("#df-view-note").textContent=v==="df"?"Hierba 10.3% de DF por segundo; arcilla 9.0%.":v==="resultado"?"Perdedor 1.71 puntos/partido; ganador 1.62, pero a mayor costo por DF.":v==="sens"?"−1 pp de DF gana 0.56/100 segundos si el 2º sin DF no cae más de 0.61 pp.":"Costo por partido: hierba 2.03, dura 1.70, arcilla 1.51.";}
function renderTable(rows){{document.querySelector("#df-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${num(r.svpt)}</td><td class="num">${pct(r.df_per_second_pct)}</td><td class="num">${r.df_per_sv_game.toFixed(3)}</td><td class="num">${r.cost_pts_per_match.toFixed(2)}</td><td class="num">${r.ace_per_df.toFixed(2)}</td></tr>`).join("");}}
fetch("../data/atp_double_fault.json").then(r=>r.json()).then(d=>{{DATA=d;render();
 sortable("#df-table",DATA.players_lowest_df,renderTable,"df_per_second_pct");
 document.querySelectorAll('input[name="df-view"]').forEach(el=>el.addEventListener("change",render));
}}).catch(()=>{{document.querySelector("#df-view-note").textContent="No se pudieron cargar los datos.";}});
