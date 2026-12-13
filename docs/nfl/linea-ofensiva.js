"use strict";
/* Segundo saque ATP. Datos: data/atp_second_serve.json */

function bars(el,rows,key,fmt,nameFn,subFn){const vals=rows.map(r=>r[key]).filter(v=>v!=null);
 const lo=Math.min(0,...vals),hi=Math.max(0,...vals),span=hi-lo||1;
 document.querySelector(el).innerHTML=rows.map(r=>{const v=r[key];
  const left=((Math.min(0,v)-lo)/span)*100,width=(Math.abs(v)/span)*100;
  return `<div class="bar-row"><span class="bar-name">${nameFn(r)}<span class="bar-team">${subFn(r)}</span></span>
  <span class="bar-track"><span class="bar-fill${v<0?" neg":""}" style="left:${left}%;width:${width}%"></span>
  ${lo<0?`<span class="bar-zero" style="left:${((0-lo)/span)*100}%"></span>`:""}</span>
  <span class="bar-val">${fmt(v)}</span></div>`;}).join("");}
function scatter(svgSel,tipSel,rows,xFn,yFn,opts){const svg=document.querySelector(svgSel),tip=document.querySelector(tipSel);
 const W=1200,H=svg.viewBox.baseVal.height,m={l:90,r:40,t:44,b:76};
 let x0=Math.min(...rows.map(xFn)),x1=Math.max(...rows.map(xFn)),y0=Math.min(...rows.map(yFn)),y1=Math.max(...rows.map(yFn));
 const px=(x1-x0)*.06||1,py=(y1-y0)*.1||1;x0-=px;x1+=px;y0-=py;y1+=py;
 if(opts.yZero){y0=Math.min(y0,0);y1=Math.max(y1,0);}
 const X=v=>m.l+((v-x0)/(x1-x0))*(W-m.l-m.r),Y=v=>H-m.b-((v-y0)/(y1-y0))*(H-m.t-m.b);
 let html=`<text x="${W-m.r}" y="${H-22}" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="17">${opts.xLabel}</text>
 <text x="24" y="${m.t-12}" font-family="IBM Plex Mono,monospace" font-size="17">${opts.yLabel}</text>`;
 if(opts.yZero)html+=`<line x1="${m.l}" x2="${W-m.r}" y1="${Y(0)}" y2="${Y(0)}" stroke="#1a1712" stroke-width="1.5"/>`;
 rows.forEach((r,i)=>{html+=`<g class="pt" tabindex="0" role="img" data-i="${i}" aria-label="${opts.label(r)}">
  <circle cx="${X(xFn(r))}" cy="${Y(yFn(r))}" r="${opts.radius?opts.radius(r):8}" fill="${opts.fill?opts.fill(r):"#c8102e"}" fill-opacity="0.78" stroke="#1a1712"/></g>`;
  if(opts.text&&opts.text(r))html+=`<text x="${X(xFn(r))+12}" y="${Y(yFn(r))+5}" font-size="16.5" font-family="Newsreader,serif">${opts.text(r)}</text>`;});
 svg.innerHTML=html;
 svg.querySelectorAll(".pt").forEach(g=>{const r=rows[Number(g.dataset.i)];
  const show=()=>{tip.innerHTML=opts.tip(r);const wrap=svg.parentElement.getBoundingClientRect();tip.hidden=false;
   tip.style.left=Math.min(wrap.width-290,Math.max(4,(X(xFn(r))/W)*wrap.width+10))+"px";
   tip.style.top=Math.max(4,(Y(yFn(r))/H)*wrap.height-12)+"px";};
  g.addEventListener("mouseenter",show);g.addEventListener("focus",show);g.addEventListener("click",show);
  g.addEventListener("mouseleave",()=>{tip.hidden=true;});g.addEventListener("blur",()=>{tip.hidden=true;});});}
function sortable(tableSel,rows,render,defaultKey){let key=defaultKey,dir=-1;
 const draw=()=>render(rows.slice().sort((a,b)=>dir*(((a[key]??-Infinity))-((b[key]??-Infinity)))));
 document.querySelectorAll(tableSel+" th.sortable").forEach(th=>{th.addEventListener("click",()=>{
  if(key===th.dataset.key)dir*=-1;else{key=th.dataset.key;dir=-1;}draw();});});draw();}


let DATA=null;
function renderBars(){const v=document.querySelector('input[name="lo-rank"]:checked').value;
 const teams=DATA.team_seasons_min300,qbs=DATA.qb_seasons_min300;
 const rows=v==="team_best"?teams.slice(0,15):v==="team_worst"?teams.slice(-15).reverse()
   :v==="qb_best"?qbs.slice(0,15):qbs.slice(-15).reverse();
 bars("#lo-bars",rows,"sack_pct",x=>(100*x).toFixed(1)+"%",
   r=>r.qb?`${r.qb} · ${r.team} ${r.season}`:`${r.team} ${r.season}`,
   r=>`obs/esp ${r.sack_observed_over_expected}`);
 document.querySelector("#lo-note").textContent="Sack% por dropback (mín. 300). Liga: 6.5%. Obs/esp ajusta por down y distancia.";}
function renderTable(rows){document.querySelector("#lo-table tbody").innerHTML=rows.slice(0,40).map(r=>`<tr>
 <td class="player">${r.team}</td><td class="num">${r.season}</td>
 <td class="num">${(100*r.sack_pct).toFixed(1)}%</td><td class="num">${r.sack_observed_over_expected}</td>
 <td class="num">${(100*r.qb_hit_pct).toFixed(1)}%</td><td class="num">${r.epa_per_dropback>=0?"+":""}${r.epa_per_dropback.toFixed(3)}</td>
 <td class="num">${r.dropbacks.toLocaleString("es")}</td></tr>`).join("");}
fetch("../data/nfl_oline_sack_rate.json").then(r=>r.json()).then(d=>{DATA=d;renderBars();
 scatter("#lo-scatter","#lo-tooltip",d.team_seasons_min300,r=>100*r.sack_pct,r=>r.epa_per_dropback,{
  xLabel:"sack% →",yLabel:"EPA por dropback",yZero:true,
  label:r=>`${r.team} ${r.season}: ${(100*r.sack_pct).toFixed(1)}% sacks, EPA ${r.epa_per_dropback}`,
  text:r=>[["BUF",2024],["NYG",2023],["TB",2021],["KC",2022]].some(([t,y])=>r.team===t&&r.season===y)?`${r.team} ${r.season}`:"",
  tip:r=>`<strong>${r.team} ${r.season}</strong><br>Sack% ${(100*r.sack_pct).toFixed(1)} · obs/esp ${r.sack_observed_over_expected}<br>EPA/db ${r.epa_per_dropback} · hit% ${(100*r.qb_hit_pct).toFixed(1)}`});
 sortable("#lo-table",d.team_seasons_min300,renderTable,"sack_pct");
 document.querySelectorAll('input[name="lo-rank"]').forEach(el=>el.addEventListener("change",renderBars));
}).catch(()=>{document.querySelector("#lo-note").textContent="No se pudieron cargar los datos.";});
