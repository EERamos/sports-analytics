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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);

let DATA=null;
function render(){const v=document.querySelector('input[name="tf-view"]:checked').value;
 const sub=r=>"n="+num(r.n)+" · favorito "+pct(r.fav_win_pct)+" vs esperado "+pct(r.expected_pct);
 if(v==="nivel"){bars("#tf-bars",DATA.by_level,"resid_per100",x=>sgn(x),r=>r.group,sub);}
 else if(v==="superficie"){bars("#tf-bars",DATA.by_surface,"resid_per100",x=>sgn(x),r=>r.group,sub);}
 else if(v==="margen"){bars("#tf-bars",DATA.margin,"resid_per100",x=>sgn(x),r=>r.group,sub);}
 else{bars("#tf-bars",DATA.by_kind,"resid_per100",x=>sgn(x),r=>r.group,r=>sub(r)+" · cuota decisivos "+pct(r.share_deciding));}
 document.querySelector("#tf-view-note").textContent=v==="nivel"?"Slam TB final −17.14/100 (favorito 49.2%); Masters −12.87 (54.0%).":v==="superficie"?"Arcilla TB final: favorito 50.0%; dura 53.6%.":v==="margen"?"Ni el TB extendido protege: perdedor 7+ pts, residuo −13.46/100.":"TB final −12.71/100 contra final normal −6.72 (selección declarada).";}
function renderTable(rows){document.querySelector("#tf-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${r.n}</td>
 <td class="num">${pct(r.win_pct)}</td><td class="num">${pct(r.expected_pct)}</td>
 <td class="num">${sgn(r.resid_shrunk)}</td></tr>`).join("");}
fetch("../data/atp_final_tiebreak.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#tf-table",d.players,renderTable,"resid_shrunk");
 document.querySelectorAll('input[name="tf-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#tf-view-note").textContent="No se pudieron cargar los datos.";});
