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
function render(){const v=document.querySelector('input[name="za-view"]:checked').value;
 if(v==="serve"){const rows=[];
  DATA.height_absolute.forEach(r=>{rows.push({label:r.band_cm+" cm · saque",val:r.serve_points_won_pct,sub:`aces ${pct(r.ace_pct)} · ${r.player_matches} partidos-jugador`});
   rows.push({label:r.band_cm+" cm · resto",val:r.return_points_won_pct,sub:`${r.player_matches} partidos-jugador`});});
  bars("#za-bars",rows,"val",x=>pct(x),r=>r.label,r=>r.sub);
  document.querySelector("#za-note").textContent="Puntos ganados al saque y al resto por banda de altura absoluta.";return;}
 if(v==="lefty"){const rows=["Clay","Hard","Grass"].map(s=>({label:"Zurdo vs diestro · "+({Clay:"arcilla",Hard:"dura",Grass:"hierba"}[s]),
   val:DATA.lefty_vs_righty_by_surface[s].residual_per100,n:DATA.lefty_vs_righty_by_surface[s].directed_matches,
   w:DATA.lefty_vs_righty_by_surface[s].win_pct}));
  bars("#za-bars",rows,"val",x=>sgn(x)+"/100",r=>r.label,r=>`${r.n} duelos · gana ${pct(r.w)}`);
  document.querySelector("#za-note").textContent="Residuo del zurdo contra diestro sobre la expectativa por ranking, por superficie.";return;}
 bars("#za-bars",DATA.height_diff_bands,"residual_per100",x=>sgn(x)+"/100",r=>r.band,
  r=>`${r.directed_matches} dirigidos · gana ${pct(r.win_pct)}`);
 document.querySelector("#za-note").textContent="Victorias por 100 sobre la expectativa por ranking según la ventaja de altura.";}
function renderTable(rows){document.querySelector("#za-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.feature}</td><td class="num">${r.coef.toFixed(3)}</td>
 <td class="num">${sgn(r.pp_at_center)} pp</td></tr>`).join("");}
fetch("../data/atp_lefty_height.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#za-table",d.joint_model,renderTable,"pp_at_center");
 document.querySelectorAll('input[name="za-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#za-note").textContent="No se pudieron cargar los datos.";});
