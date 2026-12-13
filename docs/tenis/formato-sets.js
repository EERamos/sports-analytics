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
function render(){const v=document.querySelector('input[name="fs-view"]:checked').value;
 if(v==="brecha"){bars("#fs-bars",DATA.by_gap,"resid_per100",x=>x.toFixed(2),r=>r.group,r=>"n="+num(r.n)+" · favorito "+pct(r.fav_win_pct)+" vs esp. "+pct(r.expected_pct));}
 else if(v==="superficie"){bars("#fs-bars",DATA.by_surface,"resid_per100",x=>x.toFixed(2),r=>r.group,r=>"n="+num(r.n)+" · favorito "+pct(r.fav_win_pct));}
 else if(v==="decisivo"){bars("#fs-bars",DATA.deciding,"deciding_share",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · favorito en decisivo "+pct(r.fav_win_deciding_pct)+" vs esp. "+pct(r.fav_expected_deciding_pct));}
 else{bars("#fs-bars",DATA.by_format,"resid_per100",x=>x.toFixed(2),r=>r.group,r=>"n="+num(r.n)+" · favorito "+pct(r.fav_win_pct)+" vs esp. "+pct(r.expected_pct));}
 document.querySelector("#fs-view-note").textContent=v==="brecha"?"Brecha 100-200: Bo5 +4.04/100 contra Bo3 -3.22; con brecha 0-50, casi nada.":v==="superficie"?"El patrón se repite en dura, arcilla y césped: Bo5 positivo, Bo3 negativo.":v==="decisivo"?"Llega al decisivo el 36.1% de Bo3 y el 20.3% de Bo5; ahí el favorito gana ~57% en ambos.":"Bo5 +1.51/100 contra Bo3 -3.00: brecha de formato de 4.51 por 100.";}
function renderTable(rows){document.querySelector("#fs-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${r.n_bo5}</td>
 <td class="num">${r.resid_bo5_per100.toFixed(2)}</td><td class="num">${r.resid_bo3_per100.toFixed(2)}</td>
 <td class="num">${r.diff_shrunk.toFixed(2)}</td></tr>`).join("");}
fetch("../data/atp_format.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#fs-table",d.players,renderTable,"diff_shrunk");
 document.querySelectorAll('input[name="fs-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#fs-view-note").textContent="No se pudieron cargar los datos.";});
