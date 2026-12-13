/* Additional editorial scenes. Never invent positions for unmapped reports. */
const Extras=(()=>{
 const get=k=>active(k)?rows(k):[];
 const panel=(title,content,note='')=>'<section class="extra-panel"><h2>'+esc(title)+'</h2>'+content+(note?'<p>'+esc(note)+'</p>':'')+'</section>';
 const empty=()=>'<div class="empty">No verified data currently available.</div>';
 const range=(a)=>a.length?fmt(Math.min(...a),1)+' to '+fmt(Math.max(...a),1):'—';
 function dateKey(phase){const dates=[...new Set(get('weather').flatMap(r=>(r.daily||[]).map(d=>d.date)))].filter(d=>d>=new Date().toISOString().slice(0,10)).sort();return dates[Math.min(dates.length-1,phase?1:0)];}
 function forecast(phase){const day=dateKey(phase);return get('weather').flatMap(r=>{const d=(r.daily||[]).find(x=>x.date===day);return d?[{...r,...d}]:[];});}
 function view(k,phase){
  if(k==='outlook'){
   const r=forecast(phase),day=dateKey(phase),temps=r.flatMap(x=>[x.min,x.max]).filter(Number.isFinite),rain=r.filter(x=>Number.isFinite(x.rain)),wind=r.map(x=>x.wind).filter(Number.isFinite);
   const title=day?new Date(day+'T12:00:00Z').toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'short',timeZone:'Europe/London'}):'Weather outlook';
   return {title,note:'Daily model forecast · not observed conditions',summary:big(range(temps),'°C','Temperature range at '+r.length+' sampled locations'),detail:r.length?panel('Forecast across the nations',table(['Capital','Low / high','Rain'],['London','Cardiff','Edinburgh','Belfast'].map(n=>{const a=r.find(x=>x.name===n);return [n,a?fmt(a.min,1)+' / '+fmt(a.max,1)+'°':'—',a&&Number.isFinite(a.rain)?fmt(a.rain,1)+' mm':'—'];})))+panel('Forecast indicators',factStrip([fact('Wet locations',rain.length?rain.filter(x=>x.rain>0).length+' / '+rain.length:'—','','Daily rainfall'),fact('Maximum wind',wind.length?fmt(Math.max(...wind)):'—','mph','Model samples')]),'Not a severe-weather warning.'):empty()};
  }
  if(k==='coastal'){
   const r=get(k),ranked=r.slice().sort((a,b)=>Math.abs(b.value)-Math.abs(a.value)),subset=phase?ranked.slice(6,12):ranked.slice(0,6);
   return {title:'Coastal water levels',note:'Measured water level above Ordnance Datum',summary:big(active(k)?fmt(r.length):'—','gauges','Fresh readings · sampled tide stations'),detail:r.length?panel(phase?'Further gauge readings':'Selected tide gauges',table(['Station','Observed','mAOD'],(subset.length?subset:ranked.slice(0,6)).map(x=>[x.name,when(x.time),fmt(x.value,2)])),'Signed height relative to national datum, not tidal range or flood risk.')+panel('Readings are observations','<p>Not a tide prediction, wave forecast or navigational aid.</p>','Use official coastal warnings and local advice.'):empty()};
  }
  const r=get('traffic'),mapped=r.filter(x=>Number.isFinite(x.lat)&&Number.isFinite(x.lon)),ordered=r.slice().sort((a,b)=>(Date.parse(b.time)||0)-(Date.parse(a.time)||0)),subset=ordered.slice(phase?4:0,phase?8:4);
  return {title:'Welsh road disruption',note:'Traffic Wales · motorway and trunk-road notices',summary:big(active(k)?fmt(r.length):'—','notices','Reported events · not UK-wide'),detail:active(k)?panel('Current published notices',(subset.length?subset:ordered.slice(0,4)).map(x=>'<article class="traffic-notice"><b>'+esc(x.name)+'</b><small>'+esc(when(x.time))+'</small><p>'+esc(x.detail)+'</p></article>').join('')||'<div class="empty">No notices in the reporting feed.</div>',mapped.length+' mapped · '+(r.length-mapped.length)+' without coordinates.'):empty()};
 }
 function map(k,phase){
  const r=k==='outlook'?forecast(phase):get(k);
  for(const x of r){if(!Number.isFinite(x.lat)||!Number.isFinite(x.lon))continue;const [a,b]=project(x.lon,x.lat);
   if(k==='traffic'){mapMarker('warning',a,b,24,'#e6ba70');city(x.name,'',a,b,false,5,21);}
   else if(k==='coastal'){mapMarker('marker-overflow',a,b,21,'#82d0ec');city(x.name,fmt(x.value,2)+' m',a,b,false,4,17);}
   else {mapMarker('marker-city',a,b,21,'#89c9e2');city(x.name,Number.isFinite(x.max)?fmt(x.max,0)+'°':'—',a,b,false,3,17);}
  }
 }
 function legend(k){return '<div class="legend-head">'+(k==='outlook'?'Forecast maximum':'Reported observations')+'</div>'+legendSymbol(k==='traffic'?'warning':k==='coastal'?'marker-overflow':'marker-city',k==='outlook'?'Daily maximum °C':k==='coastal'?'Water level · mAOD':'Mapped road notice',k==='traffic'?'#e6ba70':'#82d0ec')+'<div class="legend-note">'+(k==='traffic'?'Wales only · not all roads':k==='coastal'?'Gauge heights, not risk':'Modelled, not observed')+'</div>';}
 function source(k){return k==='outlook'?'Open-Meteo · daily model forecast · '+(feed('weather').fetchedAt?'Checked '+when(feed('weather').fetchedAt):'Awaiting data'):feed(k).source|| (k==='coastal'?'Environment Agency tide gauge data · OGL v3.0':'Traffic Wales © Crown copyright');}
 return {view,map,legend,source};
})();