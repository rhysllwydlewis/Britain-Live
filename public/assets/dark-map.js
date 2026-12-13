/* Original broadcast basemap: cached vector paths, no raster tiles or map API. */
const darkMap = (() => {
  const colours = {sea:'#151e30', seaLight:'#202b3c', land:'#3d423c', landNorth:'#353d3b', coast:'#68706a', county:'#1b2528', nation:'#87938c'};
  let coastRef, land, lakes, county, nation, status='loading', metadata=null,loading=false;
  const mercY=lat=>-Math.log(Math.tan(Math.PI/4+lat*Math.PI/360))*180/Math.PI;
  function paths(geometry) {
    const path=new Path2D();
    const polys=geometry.type==='Polygon'?[geometry.coordinates]:geometry.type==='MultiPolygon'?geometry.coordinates:[];
    for(const polygon of polys) for(const ring of polygon) {
      for(let i=0;i<ring.length;i++) {const [x,y]=ring[i]; if(!Number.isFinite(x)||!Number.isFinite(y)||Math.abs(y)>=90)throw Error('Invalid coastline coordinate'); if(i)path.lineTo(x,mercY(y));else path.moveTo(x,mercY(y));}path.closePath();
    } return path;
  }
  function cacheCoast(geo) {
    if(coastRef===geo)return;const nextLand=new Path2D(),nextLakes=new Path2D();
    for(const f of geo||[]) (f.properties?.name==='lake'?nextLakes:nextLand).addPath(paths(f.geometry));
    coastRef=geo;land=nextLand;lakes=nextLakes;
  }
  function decodeTopology(topology) {
    if(topology.type!=='Topology'||!topology.objects?.UTLA||!topology.objects?.CTRY||!topology.transform)throw Error('Unsupported boundary topology');
    const {scale,translate}=topology.transform;
    const counts={};
    function owners(collection) {
      const result=new Map();
      function walk(a,code){if(typeof a==='number'){let i=a<0?~a:a;if(!result.has(i))result.set(i,new Set());result.get(i).add(code);}else for(const child of a)walk(child,code);}
      for(const g of collection.geometries){const code=g.properties.AREACD;walk(g.arcs,code);}return result;
    }
    for(const g of topology.objects.UTLA.geometries){const n=g.properties.AREACD[0];counts[n]=(counts[n]||0)+1;}
    const u=owners(topology.objects.UTLA),c=owners(topology.objects.CTRY),minor=new Path2D(),major=new Path2D();let minorCount=0,majorCount=0;
    function line(path,i){const a=topology.arcs[i];if(!a?.length)return;let x=0,y=0;for(let k=0;k<a.length;k++){x+=a[k][0];y+=a[k][1];const lon=x*scale[0]+translate[0],lat=y*scale[1]+translate[1];if(k)path.lineTo(lon,mercY(lat));else path.moveTo(lon,mercY(lat));}}
    // Only shared upper-tier arcs: avoid double strokes, and don't redraw the coast.
    for(const [i,o] of u) if(o.size>1&&!(c.get(i)?.size>1)){line(minor,i);minorCount++;}
    // Country boundaries shared within Great Britain; the NI national outline also
    // includes the land border with Ireland (Ireland is not in the ONS topology).
    for(const [i,o] of c) if(o.size>1||(o.size===1&&[...o][0].startsWith('N'))){line(major,i);majorCount++;}
    if(!minorCount||!majorCount)throw Error('Boundary topology contains no internal lines');
    return {minor,major,counts,minorCount,majorCount};
  }
  function credit(){const e=document.querySelector('.mapcredit');if(!e)return;const label=status==='ready'?'GSHHG coastline · Source: ONS, OGL v3.0 · OS data © Crown copyright and database right 2022':status==='error'?'GSHHG coastline · Administrative boundaries unavailable':'GSHHG coastline · Loading administrative boundaries';if(e.textContent!==label)e.textContent=label;}
  async function load(){if(loading)return;loading=true;try{status='loading';const r=await fetch('/assets/uk-boundaries-2022.json',{signal:AbortSignal.timeout(10000)});if(!r.ok)throw Error('Boundary file unavailable');const d=decodeTopology(await r.json());county=d.minor;nation=d.major;metadata={counts:d.counts,countyArcs:d.minorCount,nationArcs:d.majorCount};status='ready';}catch(e){status='error';console.warn('Dark basemap:',e.message);}finally{loading=false;credit();}}
  function paintWorld(ctx,k,labels=true){
    if(!land)return;
    const shade=ctx.createLinearGradient(-10,mercY(60),4,mercY(50));shade.addColorStop(0,colours.landNorth);shade.addColorStop(1,colours.land);
    ctx.fillStyle=shade;ctx.fill(land,'evenodd');ctx.strokeStyle=colours.coast;ctx.globalAlpha=.74;ctx.lineWidth=1/k;ctx.stroke(land);ctx.globalAlpha=1;
    ctx.fillStyle=colours.sea;ctx.fill(lakes,'evenodd');
    if(labels&&status==='ready'){
      ctx.lineJoin='round';ctx.lineCap='round';ctx.strokeStyle=colours.county;ctx.globalAlpha=.95;ctx.lineWidth=1.25/k;ctx.stroke(county);
      ctx.strokeStyle=colours.nation;ctx.globalAlpha=.76;ctx.lineWidth=1.55/k;ctx.stroke(nation);ctx.globalAlpha=1;
    }
  }
  function draw(ctx,canvas,cam,geo,merc){cacheCoast(geo);const w=canvas.width,h=canvas.height;ctx.save();let sea=ctx.createRadialGradient(w*.48,h*.53,0,w*.48,h*.53,Math.max(w,h)*.73);sea.addColorStop(0,colours.seaLight);sea.addColorStop(1,colours.sea);ctx.fillStyle=sea;ctx.fillRect(0,0,w,h);let k=49*cam.z;ctx.translate(w/2-cam.lon*k,h/2+merc(cam.lat)*k);ctx.scale(k,k);paintWorld(ctx,k);ctx.restore();credit();}
  function inset(ctx,x,y,w,h,merc){const top=merc(61),bottom=merc(49),k=h/(top-bottom),lon=-3.5;ctx.save();ctx.beginPath();ctx.rect(x,y,w,h);ctx.clip();ctx.fillStyle=colours.sea;ctx.fillRect(x,y,w,h);ctx.translate(x+w/2-lon*k,y+top*k);ctx.scale(k,k);paintWorld(ctx,k,false);ctx.restore();return {k,top,lon};}
  return {load,draw,inset,decodeTopology,prepareCoast:cacheCoast,get status(){return status;},get metadata(){return metadata;}};
})();
