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
const VIEWS={attack:["attack_career_min1500","return_vs_second_pct","opp_second_pts","Ataque: % de segundos rivales ganados (2015–2026, mín. 1,500). Media de liga: 49.2%."],
 defense:["defense_career_min1500","second_won_pct","second_pts","Defensa: % ganado con el propio segundo, dobles incluidas (mín. 1,500). Media: 50.8%."],
 attack_recent:["attack_recent365_min400","return_vs_second_pct","opp_second_pts","Ataque últimos 365 días de datos (desde 17 may 2025, mín. 400): Sinner 56.4%."],
 defense_recent:["defense_recent365_min400","second_won_pct","second_pts","Defensa últimos 365 días (mín. 400): Sinner 59.2% con 5.3% de dobles."]};
function renderBars(){const v=VIEWS[document.querySelector('input[name="ss-rank"]:checked').value];
 const rows=DATA[v[0]].slice(0,15);
 bars("#ss-bars",rows,v[1],x=>(100*x).toFixed(1)+"%",r=>r.player,r=>`${r[v[2]].toLocaleString("es")} puntos`);
 document.querySelector("#ss-note").textContent=v[3];}
function renderTable(rows){document.querySelector("#ss-table tbody").innerHTML=rows.slice(0,40).map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${r.return_vs_second_pct!=null?(100*r.return_vs_second_pct).toFixed(1)+"%":"—"}</td>
 <td class="num">${r.opp_second_pts.toLocaleString("es")}</td>
 <td class="num">${r.second_won_pct!=null?(100*r.second_won_pct).toFixed(1)+"%":"—"}</td>
 <td class="num">${r.second_pts.toLocaleString("es")}</td>
 <td class="num">${r.df_pct_of_second!=null?(100*r.df_pct_of_second).toFixed(1)+"%":"—"}</td>
 <td class="num">${r.first_won_pct!=null?(100*r.first_won_pct).toFixed(1)+"%":"—"}</td></tr>`).join("");}
fetch("../data/atp_second_serve.json").then(r=>r.json()).then(d=>{DATA=d;renderBars();
 const both=d.attack_career_min1500.filter(r=>r.second_pts>=1500);
 scatter("#ss-scatter","#ss-tooltip",both,r=>100*r.df_pct_of_second,r=>100*r.second_won_pct,{
  xLabel:"% dobles sobre puntos de segundo →",yLabel:"% ganado con segundo",
  label:r=>`${r.player}: ${(100*r.df_pct_of_second).toFixed(1)}% dobles, ${(100*r.second_won_pct).toFixed(1)}% ganado`,
  text:r=>["Roger Federer","Ivo Karlovic","Milos Raonic","Jannik Sinner","Rafael Nadal"].includes(r.player)?r.player.split(" ").slice(-1)[0]:"",
  tip:r=>`<strong>${r.player}</strong><br>${(100*r.second_won_pct).toFixed(1)}% ganado al segundo · ${(100*r.df_pct_of_second).toFixed(1)}% dobles<br>Ataque al resto: ${(100*r.return_vs_second_pct).toFixed(1)}%`});
 sortable("#ss-table",both,renderTable,"return_vs_second_pct");
 document.querySelectorAll('input[name="ss-rank"]').forEach(el=>el.addEventListener("change",renderBars));
}).catch(()=>{document.querySelector("#ss-note").textContent="No se pudieron cargar los datos.";});
