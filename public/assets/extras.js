/* Additional editorial scenes. Never invent positions for unmapped reports. */
const Extras=(()=>{
 const get=k=>active(k)?rows(k):[];
 const panel=(title,content,note='')=>'<section class="extra-panel"><h2>'+esc(title)+'</h2>'+content+(note?'<p>'+esc(note)+'</p>':'')+'</section>';
 const empty=()=>'<div class="empty">No verified data currently available.</div>';
 const range=(a)=>a.length?fmt(Math.min(...a),1)+' to '+fmt(Math.max(...a),1):'—';
 function dateKey(phase){const dates=[...new Set(get('weather').flatMap(r=>(r.daily||[]).map(d=>d.date)))].filter(d=>d>=new Date().toISOString().slice(0,10)).sort();return dates[Math.min(dates.length-1,phase?1:0)];}
 function forecast(phase){const day=dateKey(phase);return get('weather').flatMap(r=>{const d=(r.daily||[]).find(x=>x.date===day);return d?[{...r,...d}]:[];});}
 function coastalMode(phase){return active('marine')&&(phase||!active('coastal'))?'marine':'coastal';}
 const roadRegions=()=>[['Wales','traffic'],['Northern Ireland','traffic_ni'],['London','traffic_london'],...(feed('traffic_scotland_works').source?[['Scotland works','traffic_scotland_works']]:[]),...(feed('traffic_waze').source?[['Waze','traffic_waze']]:[])];
 const trafficKeys=()=>roadRegions().map(x=>x[1]);
 const trafficPhaseCount=()=>Math.max(3,roadRegions().filter(([,key])=>active(key)).length);
 const roadLabel=key=>roadRegions().find(x=>x[1]===key)?.[0]||'Regional';
 function trafficMode(phase){const available=roadRegions().filter(([,key])=>active(key));return (available.length?available[Math.min(Math.max(0,Number(phase)||0),available.length-1)]:roadRegions()[Math.min(Math.max(0,Number(phase)||0),roadRegions().length-1)])[1];}
 const capitals=['London','Cardiff','Edinburgh','Belfast'];
 const finite=(r,key)=>r.map(x=>x[key]).filter(Number.isFinite);
 const max=(r,key)=>{const a=finite(r,key);return a.length?Math.max(...a):null;};
 const min=(r,key)=>{const a=finite(r,key);return a.length?Math.min(...a):null;};
 const latest=r=>r.map(x=>x.time).filter(t=>Number.isFinite(Date.parse(t))).sort().at(-1);
 const mini=(label,value,unit='',note='')=>'<div class="context-stat"><span>'+esc(label)+'</span><strong>'+esc(value)+' <small>'+esc(unit)+'</small></strong>'+(note?'<em>'+esc(note)+'</em>':'')+'</div>';
 const railBox=(key,title,source,body)=>'<section class="railpanel context-rail" style="--tone:'+({outlook:'#82c9de',coastal:'#81cbe4',traffic:'#e7ba76'}[key])+'"><h2><span class="context-icon">'+(key==='outlook'?'☀':key==='coastal'?'≈':'↔')+'</span><span class="panel-title">'+esc(title)+'</span><small>'+esc(source)+'</small></h2>'+body+'</section>';
 const states=(items)=>'<div class="context-states">'+items.map(([label,key])=>'<div><span>'+esc(label)+'</span><b class="'+(key===null?'not-connected':active(key)?'reporting':'not-reporting')+'">'+(key===null?'Not connected':active(key)?'Reporting':'Unavailable')+'</b></div>').join('')+'</div>';
 const rankedBars=(r,key,unit,n=4)=>{const a=r.filter(x=>Number.isFinite(x[key])).slice().sort((a,b)=>b[key]-a[key]).slice(0,n);const peak=Math.max(0.01,...a.map(x=>Math.abs(x[key])));return a.length?'<div class="context-bars">'+a.map(x=>'<div><span>'+esc(x.name)+'</span><b>'+esc(fmt(x[key],1))+' '+esc(unit)+'</b><i style="--share:'+Math.max(0,Math.min(100,Math.abs(x[key])/peak*100))+'%"></i></div>').join('')+'</div>':'<p class="railnote">No verified readings available.</p>';};
 function rail(k,phase){
  if(k==='outlook'){
   const r=forecast(phase),today=forecast(0),tomorrow=forecast(1),wet=r.filter(x=>Number.isFinite(x.rain)),wind=r.filter(x=>Number.isFinite(x.wind));
   return railBox(k,'DAILY OUTLOOK','Open-Meteo','<div class="context-stat-grid">'+mini('Low / high',range(r.flatMap(x=>[x.min,x.max]).filter(Number.isFinite)),'°C')+mini('Forecast sites',r.length?fmt(r.length):'—','','Model locations')+'</div><div class="context-compare">'+mini(dateKey(0)||'First forecast',range(today.flatMap(x=>[x.min,x.max]).filter(Number.isFinite)),'°C')+(dateKey(1)!==dateKey(0)?mini(dateKey(1),range(tomorrow.flatMap(x=>[x.min,x.max]).filter(Number.isFinite)),'°C'):'')+'</div>')+
   railBox(k,'RAINFALL','Daily totals','<div class="context-stat-grid">'+mini('Wet sites',wet.length?fmt(wet.filter(x=>x.rain>0).length)+' / '+fmt(wet.length):'—')+mini('Highest total',fmt(max(wet,'rain'),1),'mm')+'</div>'+rankedBars(wet,'rain','mm',3))+
   railBox(k,'WIND OUTLOOK','Daily maximum','<div class="context-stat-grid">'+mini('Highest wind',fmt(max(wind,'wind')),'mph')+mini('Sample coverage',r.length?fmt(wind.length):'—','sites')+'</div>'+rankedBars(wind,'wind','mph',3)+'<p class="railnote">Model forecast, not a severe weather warning.</p>');
  }
  if(k==='coastal'){
   const g=get('coastal'),m=get('marine'),peak=m.slice().sort((a,b)=>b.value-a.value)[0];
   return railBox(k,'COASTAL GAUGES','Observed mAOD','<div class="context-stat-grid">'+mini('Reporting gauges',active('coastal')?fmt(g.length):'—')+mini('Highest reading',fmt(max(g,'value'),2),'mAOD')+mini('Lowest reading',fmt(min(g,'value'),2),'mAOD')+mini('Latest observation',latest(g)?when(latest(g)):'—')+'</div><p class="railnote">Signed water level relative to Ordnance Datum.</p>')+
   railBox(k,'OFFSHORE WAVES','Model samples','<div class="context-stat-grid">'+mini('Highest height',fmt(peak?.value,1),'m')+mini('Samples',active('marine')?fmt(m.length)+' / 10':'—')+'</div>'+rankedBars(m,'value','m',3))+
   railBox(k,'MARINE COVERAGE','Feed status',states([['Tide gauges','coastal'],['Wave model','marine']])+'<div class="context-note">Gauge heights are not wave heights. Modelled waves are not buoy observations. Not for navigation.</div>');
  }
  const key=trafficMode(phase),r=get(key),mapped=r.filter(x=>Number.isFinite(x.lat)&&Number.isFinite(x.lon));
  return railBox(k,'REGIONAL NOTICES','Published reports','<div class="context-stat-grid">'+mini(roadLabel(key),active(key)?fmt(r.length):'—',key==='traffic_scotland_works'?'phases':'notices')+mini('Reporting feeds',roadRegions().filter(([,id])=>active(id)).length+' / '+roadRegions().length)+'</div>'+states(roadRegions()))+
   railBox(k,'MAP COVERAGE',roadLabel(key),'<div class="context-stat-grid">'+mini('Mapped',active(trafficMode(phase))?fmt(mapped.length):'—')+mini('Unmapped',active(trafficMode(phase))?fmt(r.length-mapped.length):'—')+'</div><p class="railnote">Only provider-supplied locations are plotted. Missing coordinates do not mean a road is clear.</p>')+
   railBox(k,'NETWORK SCOPE','Partial UK',states([['England outside London (official)',null],['Scotland live incidents',null],...(trafficKeys().includes('traffic_waze')?[]:[['Waze partner access',null]])])+'<div class="context-note">Selected regional road feeds only. Not an all-UK road or rail status.</div>');
 }
const londonDate=v=>{const t=Date.parse(v);return Number.isFinite(t)?new Date(t).toLocaleDateString('en-CA',{timeZone:'Europe/London'}):null;};
 function warningPanel(day){const f=typeof feed==='function'?feed('weather_warnings'):{};const credit='Met Office Weather Warnings · © Crown copyright '+new Date().getFullYear()+', Met Office · delays possible; latest at metoffice.gov.uk';
  if(!f||f.status==='pending')return '';
  if(!active('weather_warnings'))return panel('Met Office warnings','<p>Warning service unavailable · not an all-clear</p>',credit);
  const w=get('weather_warnings').filter(x=>!day||((londonDate(x.validFrom)||londonDate(x.validTo))<=day&&day<=londonDate(x.validTo)));
  if(!w.length)return panel('Met Office warnings','<p>No warnings valid on this day</p>',credit);
  const top=w[0];return panel('Met Office warnings','<p><b>'+esc(w.length+' valid · '+['Red','Amber','Yellow'].map(l=>w.filter(x=>x.level===l).length+' '+l.toLowerCase()).filter(t=>!t.startsWith('0 ')).join(', '))+'</b> · '+esc(top.level+' '+top.hazard.toLowerCase()+(top.nations?.length?' · '+top.nations.join(', '):''))+'</p>',credit);}
 function hasForecastSite(n,phase){return forecast(phase).some(x=>x.name===n);}
 function view(k,phase){
  if(k==='outlook'){
   const r=forecast(phase),day=dateKey(phase),temps=r.flatMap(x=>[x.min,x.max]).filter(Number.isFinite),rain=r.filter(x=>Number.isFinite(x.rain)),wind=r.map(x=>x.wind).filter(Number.isFinite);
   const title=day?new Date(day+'T12:00:00Z').toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'short',timeZone:'Europe/London'}):'Weather outlook';
   return {title,note:'Daily model forecast · not observed conditions',summary:big(range(temps),'°C','Temperature range at '+r.length+' sampled locations'),detail:r.length?panel('Forecast across the nations',table(['Capital','Low / high','Rain'],['London','Cardiff','Edinburgh','Belfast'].map(n=>{const a=r.find(x=>x.name===n);return [n,a?fmt(a.min,1)+' / '+fmt(a.max,1)+'°':'—',a&&Number.isFinite(a.rain)?fmt(a.rain,1)+' mm':'—'];})))+panel('Forecast indicators',factStrip([fact('Wet locations',rain.length?rain.filter(x=>x.rain>0).length+' / '+rain.length:'—','','Daily rainfall'),fact('Maximum wind',wind.length?fmt(Math.max(...wind)):'—','mph','Model samples')]),'Model indicators are not severe-weather warnings.')+warningPanel(day):empty()};
  }
  if(k==='coastal'&&coastalMode(phase)==='marine'){
   const r=get('marine'),ranked=r.slice().sort((a,b)=>b.value-a.value),peak=ranked[0];
   return {title:'Offshore wave conditions',note:'Modelled significant wave height · offshore samples',summary:big(peak?fmt(peak.value,1):'—','m',peak?'Highest sampled wave height · '+peak.name:'Marine model unavailable'),detail:r.length?panel('Selected offshore locations',table(['Area','Wave period','Height'],ranked.slice(0,6).map(x=>[x.name,Number.isFinite(x.period)?fmt(x.period,1)+' s':'—',fmt(x.value,1)+' m'])),'Significant wave height is a statistical measure; individual waves can be higher.')+panel('Marine coverage','<p>UK surrounding waters · '+r.length+' of 10 samples. Model estimates, not buoy observations or navigational advice.</p>','Tide gauges: '+(active('coastal')?'reporting':'unavailable')):empty()};
  }
  if(k==='coastal'){
   const r=get(k),ranked=r.slice().sort((a,b)=>Math.abs(b.value)-Math.abs(a.value)),subset=phase?ranked.slice(6,12):ranked.slice(0,6);
   return {title:'Coastal water levels',note:'Measured water level above Ordnance Datum',summary:big(active(k)?fmt(r.length):'—','gauges','Fresh readings · sampled tide stations'),detail:r.length?panel(phase?'Further gauge readings':'Selected tide gauges',table(['Station','Observed','mAOD'],(subset.length?subset:ranked.slice(0,6)).map(x=>[x.name,when(x.time),fmt(x.value,2)])),'Signed height relative to national datum, not tidal range or flood risk.')+panel('Readings are observations','<p>Not a tide prediction, wave forecast or navigational aid.</p>','Use official coastal warnings and local advice.'):empty()};
  }
  const key=trafficMode(phase),r=get(key),mapped=r.filter(x=>Number.isFinite(x.lat)&&Number.isFinite(x.lon)),ordered=r.slice().sort((a,b)=>(Date.parse(b.time)||0)-(Date.parse(a.time)||0)),offset=roadRegions().filter(([,id])=>active(id)).length===1&&phase&&ordered.length>3?3:0,subset=ordered.slice(offset,offset+3),label=roadLabel(key);
  if(key==='traffic_scotland_works'){const archive=r[0]?.archiveAt;return {title:'Scottish registered roadworks',note:'Daily register · not live traffic incidents',summary:big(active(key)?fmt(r.length):'—','phases','Registered as In Progress or Commenced · within planned dates'),detail:panel('Daily source coverage','<p>'+esc(archive?'Export '+when(archive):'Archive checked '+when(feed(key).fetchedAt))+' · selected Scottish road activities, not proof of live congestion.</p>')+panel('Selected registered phases',table(['Location','Impact','Status'],r.slice(0,5).map(x=>[x.name,x.impact||'Unspecified',x.status])),mapped.length+' mapped · map shows up to 150 representative points. Official live incidents remain unconnected.')};}
  const scope=roadRegions().map(([name,id])=>name+' '+(active(id)?'reporting':'unavailable')).join(' · ')+' · No dedicated official England-wide or Scotland incident feed';
  return {title:label+(key==='traffic_waze'?' traffic reports':' road disruption'),note:label+' · '+(key==='traffic_london'?'published TfL road disruptions':key==='traffic_waze'?'crowdsourced alerts · approved area only · not confirmed':'published motorway and trunk-road notices'),summary:big(active(key)?fmt(r.length):'—',r.length===1?'notice':'notices','Reports in selected feed · not UK total'),detail:panel('Coverage','<p>'+esc(scope)+'</p>')+(active(key)?panel(key==='traffic_waze'?'Crowdsourced reports':'Current published notices',subset.map(x=>'<article class="traffic-notice"><b>'+(x.url?'<a href="'+esc(x.url)+'" target="_blank" rel="noopener noreferrer">'+esc(x.name)+'</a>':esc(x.name))+'</b><small>'+esc(when(x.time))+'</small><p>'+esc(x.detail)+'</p></article>').join('')||'<div class="empty">No notices in the reporting feed.</div>',mapped.length+' mapped · '+(r.length-mapped.length)+' without coordinates.'):empty())};
 }
 function map(k,phase){
  const mode=k==='coastal'?coastalMode(phase):k==='traffic'?trafficMode(phase):k;
  const r=k==='outlook'?forecast(phase):mode==='traffic_scotland_works'?get(mode).filter(x=>Number.isFinite(x.lat)&&Number.isFinite(x.lon)).slice(0,150):get(mode);
  for(const x of r){if(!Number.isFinite(x.lat)||!Number.isFinite(x.lon))continue;const [a,b]=project(x.lon,x.lat);
   if(mode==='traffic_scotland_works'){mapMarker('warning',a,b,14,'#e6ba70');if(r.indexOf(x)<3)city(x.name,'',a,b,false,4,17);continue;}
   if(k==='traffic'){mapMarker('warning',a,b,24,'#e6ba70');city(x.name,'',a,b,false,5,21);}
   else if(mode==='marine'){mapMarker('marker-overflow',a,b,Math.min(33,18+x.value*3),'#82d0ec');city(x.name,fmt(x.value,1)+' m',a,b,false,4,19);}
   else if(k==='coastal'){mapMarker('marker-overflow',a,b,21,'#82d0ec');city(x.name,fmt(x.value,2)+' m',a,b,false,4,17);}
   else {const v=x.max,c=!Number.isFinite(v)?'#93a9b4':v<5?'#86b8ea':v<15?'#83cbd3':v<25?'#e4c17e':'#ed9879';mapMarker('marker-city',a,b,21,c);city(x.name,Number.isFinite(v)?fmt(v,0)+'°':'—',a,b,false,4,17);}
  }
 }
 function legend(k,phase){if(k==='outlook')return '<div class="legend-head">Daily forecast maximum</div><div class="energy-legend-keys"><div><i style="background:#86b8ea"></i><span>Below 5°C</span></div><div><i style="background:#83cbd3"></i><span>5 to below 15°C</span></div><div><i style="background:#e4c17e"></i><span>15 to below 25°C</span></div><div><i style="background:#ed9879"></i><span>25°C and above</span></div><div><i style="background:#93a9b4"></i><span>Unavailable</span></div></div><div class="legend-note">Model forecast, not observed</div>';return '<div class="legend-head">'+(k==='traffic'?(trafficMode(phase)==='traffic_scotland_works'?'Daily registered phases':'Published road notices'):coastalMode(phase)==='marine'?'Modelled wave heights':'Observed gauge readings')+'</div>'+legendSymbol(k==='traffic'?'warning':k==='coastal'?'marker-overflow':'marker-city',k==='outlook'?'Daily maximum °C':k==='coastal'?(coastalMode(phase)==='marine'?'Wave height · m':'Water level · mAOD'):'Mapped road notice',k==='traffic'?'#e6ba70':'#82d0ec')+'<div class="legend-note">'+(k==='traffic'?'Selected regional feed · not all roads':k==='coastal'?(coastalMode(phase)==='marine'?'Model estimates, not observations':'Gauge heights, not risk'):'Modelled, not observed')+'</div>';}
 function source(k,phase){if(k==='coastal'&&coastalMode(phase)==='marine')return feed('marine').source||'Open-Meteo Marine API · model estimates';if(k==='traffic'){const key=trafficMode(phase);return feed(key).source||({traffic:'Traffic Wales © Crown copyright',traffic_ni:'DfI Traffic Information and Control Centre',traffic_london:'Powered by TfL Open Data',traffic_scotland_works:'Scottish Road Works Register · OGL v3.0 · daily extract',traffic_waze:'Waze · crowdsourced reports'}[key]);}return k==='outlook'?'Open-Meteo · daily model forecast · '+(feed('weather').fetchedAt?'Checked '+when(feed('weather').fetchedAt):'Awaiting data'):feed(k).source|| (k==='coastal'?'Environment Agency tide gauge data · OGL v3.0':'Traffic Wales © Crown copyright');}
 return {view,map,legend,source,rail,hasForecastSite,trafficKeys,trafficPhaseCount};
})();