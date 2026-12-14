/* Energy & Power: official independent measurements and honest coverage. */
const Energy=(()=>{
 const keys=['energy_demand','energy_generation','energy_frequency','energy_forecast','energy_price','energy_notices','energy_carbon','energy_mix','energy_regions','powercuts'];
 const panels=['National grid','Generation mix','Power cuts','International flows','Carbon & prices','Forecast & notices'];
 const palette={wind:'#37aeb3',solar:'#f1c457',gas:'#ef954b',nuclear:'#ac99e5',biomass:'#85b562',hydro:'#64b2f0',coal:'#8290a1',other:'#93a8b8',imports:'#e49abd'};
 const names={wind:'Wind',solar:'Solar',gas:'Gas',nuclear:'Nuclear',biomass:'Biomass',hydro:'Hydro',coal:'Coal',other:'Other',imports:'Imports'};
 const linkNames={INTFR:'France · IFA',INTIFA2:'France · IFA2',INTELEC:'France · ElecLink',INTNED:'Netherlands',INTNEM:'Belgium',INTNSL:'Norway',INTVKL:'Denmark',INTIRL:'N. Ireland · Moyle',INTEW:'Ireland · East West',INTGRNL:'Ireland · Greenlink'};
 const get=k=>active(k)?rows(k):[];
 const latest=k=>get(k).at(-1);
 const value=k=>latest(k)?.value;
 const stamp=k=>latest(k)?.time?when(latest(k).time):'Unavailable';
 const sum=(a,key)=>a.reduce((s,x)=>s+(Number.isFinite(x[key])?x[key]:0),0);
 const carbonColour=v=>v<=100?'#69c6a1':v<=200?'#e1c16b':'#ec8d78';
 const num=(n,d=1)=>fmt(n,d);
 const renew=()=>active('energy_mix')?sum(get('energy_mix').filter(x=>['wind','solar','hydro','biomass'].includes(x.id)),'value'):null;
 const networkIds={'UK Power Networks':'ukpn','Northern Powergrid':'npg','National Grid Electricity Distribution':'nged','SSEN':'ssen','SP Energy Networks':'spen','Electricity North West':'enwl','NIE Networks':'nie'};
 const shortNames={'UK Power Networks':'UKPN','Northern Powergrid':'NPG','National Grid Electricity Distribution':'NGED','SSEN':'SSEN','SP Energy Networks':'SPEN','Electricity North West':'ENW','NIE Networks':'NIE'};
 const providers=()=>Object.keys(networkIds).map(n=>[n,feed('powercuts').coverage?.[n]]);
 const reporting=()=>providers().filter(([,v])=>active('powercuts')&&v?.status==='available');
 function ssenQualityNote(){const v=feed('powercuts').coverage?.SSEN;return active('powercuts')&&v?.status==='available'&&v.quality?.withheld?'SSEN: '+v.quality.withheld+' ambiguous report(s) excluded. ':'';}
 function ngedEvidenceNote(){const v=feed('powercuts').coverage?.['National Grid Electricity Distribution'],s=v?.reconciliation;if(!active('powercuts')||v?.status!=='available'||!s)return '';return 'NGED: '+s.availableSources+' feeds · '+s.matched+' matched · '+s.singleSource+' single-source · '+s.conflicting+' conflicting · '+s.withheld+' withheld · '+s.planned+' planned. Same publisher.'; }
 const cov=()=>reporting().length;
 const links=()=>get('energy_generation').filter(x=>x.id.startsWith('INT')).map(x=>({...x,label:linkNames[x.id]||x.id})).sort((a,b)=>Math.abs(b.mw)-Math.abs(a.mw));
 const missing=()=>'<div class="energy-empty">Data unavailable</div>';
 const chartStats=(a,unit,d=1)=>{const v=a.map(x=>x.value).filter(Number.isFinite);return v.length?'<div class="energy-range">'+stat('Low',num(Math.min(...v),d),unit)+stat('High',num(Math.max(...v),d),unit)+stat('Latest',num(v.at(-1),d),unit)+'</div>':''};
 const header=(title,source)=>'<h2><span class="energy-bolt">ϟ</span><span class="panel-title">'+esc(title)+'</span><small>'+esc(source)+'</small></h2>';
 const panel=(title,source,body)=>'<section class="railpanel energy-rail">'+header(title,source)+body+'</section>';
 const stat=(label,n,unit,note='')=>`<div class="energy-stat"><span>${esc(label)}</span><strong>${esc(n)}<small> ${esc(unit)}</small></strong>${note?'<em>'+esc(note)+'</em>':''}</div>`;
 function line(items,colour,unit,zero=false){
  const a=items.filter(x=>Number.isFinite(x.value)&&Number.isFinite(Date.parse(x.time))).slice().sort((a,b)=>Date.parse(a.time)-Date.parse(b.time));
  if(a.length<2)return missing();
  const vs=a.map(x=>x.value),lo=zero?Math.min(0,...vs):Math.min(...vs)-.03,hi=Math.max(lo+.1,...vs),t0=Date.parse(a[0].time),t1=Date.parse(a.at(-1).time),X=t=>47+445*(Date.parse(t)-t0)/Math.max(1,t1-t0),Y=v=>120-96*(v-lo)/(hi-lo);
  const ticks=[lo,(lo+hi)/2,hi], pts=a.map(x=>X(x.time)+','+Y(x.value)).join(' '),last=a.at(-1),fill=pts+' '+X(last.time)+',120 47,120';
  return `<svg class="energy-line" viewBox="0 0 510 150" role="img" aria-label="${esc(unit)} trend">${ticks.map(v=>`<path d="M47 ${Y(v)}H492" stroke="#3b5265" stroke-width="1"/><text x="41" y="${Y(v)+4}" text-anchor="end">${num(v,unit==='Hz'?2:1)}</text>`).join('')}<polygon points="${fill}" fill="${colour}" opacity=".09"/><polyline points="${pts}" fill="none" stroke="${colour}" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/><circle cx="${X(last.time)}" cy="${Y(last.value)}" r="3.5" fill="${colour}" stroke="#e1eff8" stroke-width="1"/><text x="47" y="142">${esc(new Date(t0).toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit',timeZone:'Europe/London'}))}</text><text x="492" y="142" text-anchor="end">${esc(new Date(t1).toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit',timeZone:'Europe/London'}))}</text></svg>`;
 }
 function gauge(){
  let v=value('energy_frequency'),a=Math.PI*(1+Math.min(1,Math.max(0,(Number.isFinite(v)?v-49.5:.5)))),x=135+Math.cos(a)*82,y=109+Math.sin(a)*82;
  return `<div class="energy-gauge"><svg viewBox="0 0 270 125" role="img" aria-label="Grid frequency"><path d="M34 109A101 101 0 0 1 236 109" fill="none" stroke="#b38b43" stroke-width="13"/><path d="M53.29 49.63A101 101 0 0 1 216.71 49.63" fill="none" stroke="#4aa6a2" stroke-width="13"/>${[0,.2,.4,.5,.6,.8,1].map(t=>{let a=Math.PI*(1+t);return `<line x1="${135+Math.cos(a)*91}" y1="${109+Math.sin(a)*91}" x2="${135+Math.cos(a)*109}" y2="${109+Math.sin(a)*109}" stroke="#cbd9df" stroke-width="1.5"/>`}).join('')}<text x="25" y="124">49.5</text><text x="135" y="28" text-anchor="middle">50.0</text><text x="245" y="124" text-anchor="end">50.5</text>${Number.isFinite(v)?`<line x1="135" y1="109" x2="${x}" y2="${y}" stroke="#f5fbff" stroke-width="3.4" stroke-linecap="round"/><circle cx="135" cy="109" r="7" fill="#c4eeee"/>`:''}</svg><strong>${num(v,3)} <small>Hz</small></strong><span>${esc(stamp('energy_frequency'))}</span></div>`;
 }
 function mix(){
  const a=get('energy_mix').slice().sort((a,b)=>b.value-a.value);
  if(!a.length)return missing();
  return '<div class="energy-mix"><div class="energy-stack">'+a.filter(x=>x.value>0).map(x=>`<i style="flex:${x.value};background:${palette[x.id]||palette.other}">${x.value>=24?esc(names[x.id]||x.id)+' '+num(x.value,0)+'%':''}</i>`).join('')+'</div><div class="energy-mix-key">'+a.map(x=>`<span><i style="background:${palette[x.id]||palette.other}"></i>${esc(names[x.id]||x.id)} <b>${num(x.value,1)}%</b></span>`).join('')+'</div></div>';
 }
 function rail(){
  return panel('ELECTRICITY DEMAND','Great Britain',`<div class="energy-national">${stat('Latest national demand',num(value('energy_demand')),'GW',stamp('energy_demand'))}<div class="energy-stat-pair">${stat('Renewables',num(renew(),0),'%',stamp('energy_mix'))}${stat('Customers affected',cov()?num(sum(get('powercuts'),'customers'),0):'—','',cov()+' / 7 UK networks')}</div></div>`)+panel('GRID FREQUENCY','Elexon',gauge())+panel('GENERATION MIX','Carbon Intensity API',mix()+'<p class="railnote">Modelled supply mix · '+esc(stamp('energy_mix'))+'</p>');
 }
 function bars(items,unit,colour='#4daeb5'){
  if(!items.length)return missing();
  const max=Math.max(1,...items.map(x=>Math.abs(x[1])));
  return '<div class="energy-bars">'+items.map(([n,v,c])=>`<div class="energy-bar"><span>${esc(n)}</span><div><i style="width:${Math.abs(v)/max*100}%;background:${c||colour}"></i></div><b>${num(unit==='flow'&&v!==0&&Math.abs(v)<.1?v*1000:v,unit==='flow'&&v!==0&&Math.abs(v)<.1?0:unit==='GW'||unit==='flow'?2:0)} <small>${esc(unit==='flow'?(v!==0&&Math.abs(v)<.1?'MW':'GW'):unit)}</small></b></div>`).join('')+'</div>';
 }
 function view(i,focus){
  let summary='',detail='',title=panels[i],note='',legend='Regional carbon forecasts · gCO₂/kWh · green ≤100 · amber 101–200 · coral >200';
  if(focus?.topic==='powercuts'){title=focus.name;summary=big(fmt(focus.customers),'customers',(focus.countBasis==='reported'?'Reported affected · ':'Power cut · ')+focus.company);detail='<div class="callout">Reported '+esc(when(focus.time))+(focus.etr&&Date.parse(focus.etr)>Date.now()?'<br>Estimated restoration: '+esc(when(focus.etr)):'')+'</div>'+incidentContext(focus);note='Reported location';legend='Power cut · approximate location';}
  else if(i===0){summary=big(num(value('energy_demand')),'GW','Great Britain demand · '+stamp('energy_demand'));detail='<h2 class="energy-subtitle">Demand over the last 24 hours</h2>'+line(get('energy_demand'),'#72c6ee','GW',true)+chartStats(get('energy_demand'),'GW')+'<h2 class="energy-subtitle">Recent grid frequency</h2>'+line(get('energy_frequency'),'#5ad0bb','Hz')+((feed('energy_ni_demand').source||feed('energy_ni_generation').source||feed('energy_ni_wind').source)?'<div class="energy-coverage-note"><b>Northern Ireland · actual MW</b><span>Demand '+num(value('energy_ni_demand'),0)+' · Generation '+num(value('energy_ni_generation'),0)+' · Wind '+num(value('energy_ni_wind'),0)+'</span><small>Supported by EirGrid Group Data · not included in GB figures</small></div>':chartStats(get('energy_frequency'),'Hz',3));}
  else if(i===1){summary=big(num(renew(),1),'%','Renewable share of modelled supply');const generation=get('energy_generation');const fuel=generation.filter(x=>!x.id.startsWith('INT')&&x.mw>0).sort((a,b)=>b.mw-a.mw);const labels={CCGT:'Gas · CCGT',OCGT:'Gas · OCGT',WIND:'Wind',NUCLEAR:'Nuclear',BIOMASS:'Biomass',NPSHYD:'Hydro',PS:'Pumped storage',COAL:'Coal',OIL:'Oil',OTHER:'Other'};detail='<div class="energy-range energy-range-two">'+stat('Positive metered output',generation.length?num(sum(fuel,'mw')/1000,2):'—','GW')+stat('Wind output',get('energy_generation').some(x=>x.id==='WIND')?num(get('energy_generation').find(x=>x.id==='WIND').mw/1000,2):'—','GW')+'</div><h2 class="energy-subtitle">Metered generation · GW</h2>'+bars(fuel.map(x=>[labels[x.id]||x.id,x.mw/1000,({WIND:palette.wind,CCGT:palette.gas,OCGT:palette.gas,NUCLEAR:palette.nuclear,BIOMASS:palette.biomass,NPSHYD:palette.hydro,COAL:palette.coal}[x.id]||palette.other)]),'GW')+'<p class="railnote">Metered output excludes some embedded generation. Modelled mix includes estimated solar.</p>';}
  else if(i===2){let a=get('powercuts');summary=big(cov()?num(sum(a,'customers'),0):'—','customers','Reported affected · reporting operators only');detail='<div class="energy-range energy-range-two">'+stat('Reported incidents',cov()?num(a.length,0):'—','')+stat('Reporting networks',cov()+' / 7','')+'</div>'+table(['Network','Status','Customers'],providers().map(([n,v])=>[shortNames[n],active('powercuts')&&v?.status==='available'?fmt(v.incidents)+(v.incidents===1?' cut':' cuts')+(v.partial?' *':''):v?.status==='not_configured'?'Not connected':'Unavailable',active('powercuts')&&v?.status==='available'?fmt(v.customers):'—']))+'<h2 class="energy-subtitle">Largest reported power cuts</h2>'+(a.length?'<div class="energy-cut-list">'+table(['Area','Network','Customers'],a.slice(0,4).map(x=>[x.name+(x.planned?' (planned)':''),shortNames[x.company]||x.company,fmt(x.customers)]))+'</div>':cov()?'<div class="energy-empty">No undisputed qualifying cuts in reporting feeds.</div>':missing())+'<div class="energy-coverage-note"><b>Outside live feed coverage</b><span>'+esc(providers().filter(([n,v])=>!active('powercuts')||v?.status!=='available').map(([n])=>shortNames[n]).join(' · ')||'None')+'</span><small>Totals exclude unresolved conflicts. No data does not mean no outages.</small></div><p class="railnote">'+esc(ngedEvidenceNote()+' '+ssenQualityNote())+' Approximate locations. Call 105 in GB for power cuts.</p>';legend='Power cuts · provider-reported customers · partial coverage';}
  else if(i===3){const a=links(),imports=sum(a.filter(x=>x.mw>0),'mw')/1000,exports=-sum(a.filter(x=>x.mw<0),'mw')/1000;summary=big(active('energy_generation')?num(imports-exports,2):'—','GW','Net imports · negative = net exports');detail='<div class="energy-stat-pair">'+stat('Imports',active('energy_generation')?num(imports,2):'—','GW')+stat('Exports',active('energy_generation')?num(exports,2):'—','GW')+'</div><h2 class="energy-subtitle">Interconnector flows · signed power</h2>'+bars(a.map(x=>[x.label,x.mw/1000,x.mw<0?'#b79ae8':'#4eb8b0']),'flow')+'<p class="railnote">Teal imports · purple exports. Positive = imports to GB; negative = exports. '+esc(stamp('energy_generation'))+'</p>';legend='Schematic net flows · arrows show direction, not cable routes';}
  else if(i===4){let c=latest('energy_carbon');summary=big(num(c?.value,0),'gCO₂/kWh',c?(c.kind==='actual'?'National actual':'National forecast')+' · '+stamp('energy_carbon'):'National carbon intensity unavailable');detail='<div class="energy-price">'+stat('Wholesale market index',num(value('energy_price'),2),'£/MWh','APXMIDP · '+stamp('energy_price'))+line(get('energy_price'),'#efaa61','£/MWh')+'</div><h2 class="energy-subtitle">Regional carbon intensity · forecast</h2>'+bars(get('energy_regions').slice().sort((a,b)=>b.value-a.value).slice(0,5).map(x=>[x.name,x.value,carbonColour(x.value)]),'');legend='Regional forecasts · gCO₂/kWh · green ≤100 · amber 101–200 · coral >200';}
  else {let a=get('energy_forecast').filter(x=>Date.parse(x.time)>Date.now()),w=get('energy_notices').filter(x=>Date.now()-Date.parse(x.time)<=86400000);legend='Regional carbon context · demand forecast is national';summary=big(num(a[0]?.value),'GW','Next forecast period · '+(a[0]?when(a[0].time):'Unavailable'));detail='<h2 class="energy-subtitle">National demand forecast · next 12 hours</h2>'+line(a,'#ac99e5','GW',true)+(a.length?'<div class="energy-range energy-range-two">'+stat('Forecast low',num(Math.min(...a.map(x=>x.value))),'GW')+stat('Forecast peak',num(Math.max(...a.map(x=>x.value))),'GW')+'</div>':'')+'<h2 class="energy-subtitle">Grid notices · last 24 hours</h2>'+(!active('energy_notices')?missing():w.length?w.slice(0,2).map(x=>`<div class="energy-notice"><b>${esc(x.name)}</b><span>${esc(when(x.time))}</span><p>${esc(x.detail.slice(0,180))}${x.detail.length>180?'…':''}</p></div>`).join(''):'<div class="energy-empty">No notices published in this window.</div>')+'<p class="railnote">Published notices do not establish current grid alert status.</p>';}
  return {summary,detail,title,note,legend};
 }
 // Clip schematic links to the visible map; preserve their actual direction.
 function clipFlow(p,q){
  const dx=q[0]-p[0],dy=q[1]-p[1];let lo=0,hi=1;
  for(const [d,n] of [[-dx,p[0]-24],[dx,canvas.width-28-p[0]],[-dy,p[1]-100],[dy,canvas.height-65-p[1]]]){
   if(d===0){if(n<0)return null;continue;}const u=n/d;if(d<0)lo=Math.max(lo,u);else hi=Math.min(hi,u);if(lo>hi)return null;
  }
  return [[p[0]+lo*dx,p[1]+lo*dy],[p[0]+hi*dx,p[1]+hi*dy]];
 }
 function flowMap(t){
  const refs={France:{ids:['INTFR','INTIFA2','INTELEC'],near:[.6,50.95],far:[2.65,50.55]},Netherlands:{ids:['INTNED'],near:[.7,51.85],far:[3.25,52.15]},Belgium:{ids:['INTNEM'],near:[1.1,51.1],far:[3.8,51.15]},Norway:{ids:['INTNSL'],near:[-1.6,55.1],far:[1.4,56.15]},Denmark:{ids:['INTVKL'],near:[.2,53.1],far:[3.8,54]},Ireland:{ids:['INTEW','INTGRNL'],near:[-4.5,52.1],far:[-7.6,52.35]},'Northern Ireland':{ids:['INTIRL'],near:[-4.6,55.65],far:[-6.45,54.8]}};
  const all=links();
  for(const [label,r] of Object.entries(refs)){
   const parts=all.filter(x=>r.ids.includes(x.id));if(!parts.length)continue;
   const mw=sum(parts,'mw');if(Math.abs(mw)<1)continue;
   const imp=mw>0,c=imp?'#66d1bf':'#b69ae8',segment=clipFlow(project(...(imp?r.far:r.near)),project(...(imp?r.near:r.far)));if(!segment)continue;
   const [p,q]=segment,dx=q[0]-p[0],dy=q[1]-p[1],len=Math.hypot(dx,dy);if(len<18)continue;
   const w=Math.min(7,2+Math.sqrt(Math.abs(mw)/150)),ang=Math.atan2(dy,dx);
   ctx.save();ctx.strokeStyle=c;ctx.fillStyle=c;ctx.globalAlpha=.8;ctx.lineWidth=w;ctx.setLineDash([8,6]);ctx.lineDashOffset=-(t/90)%14;ctx.beginPath();ctx.moveTo(...p);ctx.lineTo(...q);ctx.stroke();ctx.setLineDash([]);ctx.beginPath();ctx.moveTo(...q);ctx.lineTo(q[0]-13*Math.cos(ang-.45),q[1]-13*Math.sin(ang-.45));ctx.lineTo(q[0]-13*Math.cos(ang+.45),q[1]-13*Math.sin(ang+.45));ctx.closePath();ctx.fill();ctx.restore();
   reserveMarker(q[0],q[1],20);const value=Math.abs(mw);city(label,value<100?num(value,0)+' MW':num(value/1000,2)+' GW',(p[0]+q[0])/2,(p[1]+q[1])/2);
  }
 }
 // Inspired by the UK Power Cuts project's separate incident overlay: outages
 // remain visible independently of the active energy metric layer.
 function outageMarkers(t,spotlight=false,mapped=get('powercuts').filter(r=>Number.isFinite(r.lat)&&Number.isFinite(r.lon))){
  // Nearby reports remain individually represented in the detail table.
  // Group only visually overlapping markers, not provider incident records.
  const clusters=[];
  for(const r of mapped){
   const [x,y]=project(r.lon,r.lat);
   if(x<-25||y<-25||x>canvas.width+25||y>canvas.height+25)continue;
   const existing=clusters.find(c=>Math.hypot(c.x-x,c.y-y)<Math.min(38,Math.max(24,(Math.sqrt(c.customers)+Math.sqrt(r.customers))*.215+14)));
   if(existing){existing.count++;existing.customers+=r.customers;if(r.customers>existing.largest.customers)existing.largest=r;}
   else clusters.push({x,y,count:1,customers:r.customers,largest:r});
  }
  for(const c of clusters){
   const {x,y}=c,size=Math.min(34,Math.max(15,12+Math.sqrt(c.customers)*.43)),rad=size/2;
   reserveMarker(x,y,size+24);
   ctx.save();
   if(c.customers>=100){const phase=(t%2200)/2200;ctx.globalAlpha=.5*(1-phase);ctx.strokeStyle='#ffab76';ctx.lineWidth=2;ctx.beginPath();ctx.arc(x,y,rad+3+phase*9,0,Math.PI*2);ctx.stroke();ctx.globalAlpha=1;}
   ctx.fillStyle='#d95d35';ctx.strokeStyle='#ffcf9e';ctx.lineWidth=1.6;ctx.beginPath();ctx.arc(x,y,rad,0,Math.PI*2);ctx.fill();ctx.stroke();
   ctx.fillStyle='#fff7ea';ctx.beginPath();ctx.moveTo(x+1,y-rad*.67);ctx.lineTo(x-rad*.47,y+.5);ctx.lineTo(x-.5,y+.5);ctx.lineTo(x-1,y+rad*.67);ctx.lineTo(x+rad*.47,y-.5);ctx.lineTo(x+.5,y-.5);ctx.closePath();ctx.fill();ctx.restore();
   if(spotlight||c.customers>=100)city(c.count>1?c.count+' nearby cuts':c.largest.name,fmt(c.customers)+' off',x,y,false,10,Math.ceil(rad+17));
  }
  return clusters.length;
 }
 function coverageMap(){
  if(typeof EnergyNetworkAreas==='undefined')return;
  const reportingAreas=new Set(reporting().map(([n])=>networkIds[n]));
  for(const f of EnergyNetworkAreas){const covered=reportingAreas.has(f.properties.network),polys=f.geometry.type==='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates;
   ctx.save();ctx.beginPath();for(const poly of polys)for(const ring of poly){ring.forEach((p,i)=>{const [x,y]=project(p[0],p[1]);i?ctx.lineTo(x,y):ctx.moveTo(x,y);});ctx.closePath();}
   ctx.fillStyle=covered?'rgba(61,166,155,.16)':'rgba(120,145,168,.035)';ctx.fill('evenodd');ctx.strokeStyle=covered?'#508c8e':'#526678';ctx.globalAlpha=.78;ctx.lineWidth=1.15;ctx.setLineDash(covered?[]:[3,4]);ctx.stroke();ctx.restore();
  }
 }
 function map(i,t,deferOutages=false){
  const spotlight=focus?.topic==='powercuts',mapped=get('powercuts').filter(r=>Number.isFinite(r.lat)&&Number.isFinite(r.lon));
  if(i===2&&!spotlight)coverageMap();
  if(i===3&&!spotlight)flowMap(t);
  else if(i===1&&!spotlight&&active('energy_sites')){
   const sites=rows('energy_sites').slice(0,65);for(const r of sites){const [x,y]=project(r.lon,r.lat);const colour=/wind/i.test(r.technology)?'#76c9c0':/solar/i.test(r.technology)?'#e2c16c':'#b39cdb';const size=Math.min(26,11+Math.sqrt(r.value)*.4);mapMarker('marker-air',x,y,size,colour);if(r.value>=500)city(r.name,fmt(r.value)+' MW',x,y,false,2,18);}
  }else if(i!==2&&!spotlight){
   // Retain the regional context but keep outage symbols on top.
   const outagePositions=mapped.map(o=>project(o.lon,o.lat));
   for(const r of get('energy_regions')){const [x,y]=project(r.lon,r.lat),c=carbonColour(r.value);mapMarker('marker-air',x,y,20,c);if(!outagePositions.some(([ox,oy])=>Math.hypot(ox-x,oy-y)<28))city(r.name,fmt(r.value),x,y);}
  }
  return deferOutages?0:outageMarkers(t,i===2||spotlight,mapped);
 }
 function legend(i,focus){
  const key=(title,items,note='')=>'<div class="legend-head">'+esc(title)+'</div><div class="energy-legend-keys">'+items.map(([colour,label])=>'<div><i style="background:'+colour+'"></i><span>'+esc(label)+'</span></div>').join('')+'</div>'+(note?'<div class="legend-note">'+esc(note)+'</div>':'');
  const unmapped=get('powercuts').filter(r=>!Number.isFinite(r.lat)||!Number.isFinite(r.lon)).length;
  const outage='<div class="energy-outage-key"><b>ϟ</b><div><strong>Power cuts</strong><small>'+esc(cov()?fmt(get('powercuts').length)+(get('powercuts').length===1?' report · ':' reports · ')+cov()+' / 7 UK networks'+(unmapped?' · '+unmapped+' unmapped':''):'Data unavailable')+'</small></div></div>';
  if(focus?.topic==='powercuts')return key('Reported power cuts',[],'Approximate locations · partial coverage')+outage;
  if(i===2)return key('Network coverage',[['#508c8e','Reporting area'],['#526678','Not reporting']],'Approximate network areas · not outage extent')+outage;
  if(i===1&&active('energy_sites'))return key('Installed capacity',[['#76c9c0','Wind'],['#e2c16c','Solar'],['#b39cdb','Other projects']],'Selected operational REPD projects · not live output')+outage;
  if(i===3)return key('International flows',[['#66d1bf','Imports into GB'],['#b69ae8','Exports from GB']],'Schematic arrows · not cable routes')+outage;
  if(!active('energy_regions'))return key('Regional carbon',[],'Regional data unavailable')+outage;
  return key(i===5?'Regional carbon context':'Regional carbon',[['#69c6a1','≤100'],['#e1c16b','101–200'],['#ec8d78','>200']],i===5?'Forecast gCO₂/kWh · demand chart is national':'Forecast gCO₂/kWh')+outage;
 }
 return {keys,panels,rail,view,map,outages:outageMarkers,legend,latest,value,cov,renew};
})();
