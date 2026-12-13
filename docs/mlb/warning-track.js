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
function render(){const v=document.querySelector('input[name="wt-view"]:checked').value;
 if(v==="out"){bars("#wt-bars",DATA.bands,"out_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · jonrón "+pct(r.hr_pct));}
 else if(v==="sens"){bars("#wt-bars",DATA.sensitivity,"warning_per_100_flies",x=>x.toFixed(2),r=>r.group,r=>"warning outs="+num(r.warning_outs)+" · jonrón "+pct(r.hr_pct));}
 else if(v==="ev"){bars("#wt-bars",DATA.ev_bands_deep,"hr_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · out "+pct(r.out_pct)+" · mediana "+r.dist_median+" ft");}
 else{bars("#wt-bars",DATA.bands,"hr_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · out "+pct(r.out_pct)+" · EV "+r.ev_mean.toFixed(1));}
 document.querySelector("#wt-view-note").textContent=v==="out"?"375–389 ft: 46.8% out; 405+ ft: 4.0% out.":v==="sens"?"Umbral 370+: 2,244 warning outs; 390+: 617. El 380+ da 1,284.":v==="ev"?"Fly 380+ con EV 105+: 87.8% jonrón; EV 95–99: 38.7%.":"375–389 ft es la frontera: 39.3% jonrón, 46.8% out.";}
function renderTable(rows){{document.querySelector("#wt-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.park}</td><td class="num">${num(r.flies)}</td><td class="num">${r.warning_outs}</td><td class="num">${r.warning_per_100_flies.toFixed(2)}</td><td class="num">${pct(r.hr_share_deep_pct)}</td><td class="num">${r.hr_dist_median} ft</td></tr>`).join("");}}
fetch("../data/mlb_warning_track.json").then(r=>r.json()).then(d=>{{DATA=d;render();
 sortable("#wt-table",DATA.parks,renderTable,"warning_per_100_flies");
 document.querySelectorAll('input[name="wt-view"]').forEach(el=>el.addEventListener("change",render));
}}).catch(()=>{{document.querySelector("#wt-view-note").textContent="No se pudieron cargar los datos.";}});
