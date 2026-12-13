/* Britain Live atmospheric renderer. Vector interpolation adapted from cambecc/earth (MIT); see THIRD-PARTY.md. Particle architecture inspired by Earth and Wind.js; grouping and label placement are original. */
const BritainAtmosphere=(()=>{
function bilinearInterpolateVector(x, y, g00, g10, g01, g11) {
    var rx = (1 - x);
    var ry = (1 - y);
    var a = rx * ry,  b = x * ry,  c = rx * y,  d = x * y;
    var u = g00[0] * a + g10[0] * b + g01[0] * c + g11[0] * d;
    var v = g00[1] * a + g10[1] * b + g01[1] * c + g11[1] * d;
    return [u, v, Math.sqrt(u * u + v * v)];
}

function buildField(rows) {
  const valid = rows.filter(r => [r.lat,r.lon,r.wind,r.direction].every(Number.isFinite) && r.wind>=0 && r.direction>=0 && r.direction<=360);
  const xs=[...new Set(rows.map(r=>r.lon).filter(Number.isFinite))].sort((a,b)=>a-b);
  const ys=[...new Set(rows.map(r=>r.lat).filter(Number.isFinite))].sort((a,b)=>a-b);
  const grid=xs.length>1&&ys.length>1&&xs.length*ys.length<=rows.length*1.8;
  const points=valid.map(r=>{const a=r.direction*Math.PI/180, speed=Math.min(100,r.wind);return {x:r.lon,y:r.lat,v:[-Math.sin(a)*speed,-Math.cos(a)*speed]};});
  const cells=new Map(points.map(p=>[p.x+','+p.y,p.v]));
  const bracket=(a,v)=>{let i=0;while(i<a.length-2&&a[i+1]<v)i++;return [a[i],a[i+1]];};
  function sample(lon,lat) {
    if(!Number.isFinite(lon)||!Number.isFinite(lat)||!points.length)return null;
    if(grid&&lon>=xs[0]&&lon<=xs.at(-1)&&lat>=ys[0]&&lat<=ys.at(-1)){
      const [x0,x1]=bracket(xs,lon),[y0,y1]=bracket(ys,lat);
      const a=cells.get(x0+','+y0),b=cells.get(x1+','+y0),c=cells.get(x0+','+y1),d=cells.get(x1+','+y1);
      if(a&&b&&c&&d)return bilinearInterpolateVector((lon-x0)/(x1-x0),(lat-y0)/(y1-y0),a,b,c,d);
    }
    // Missing corners or irregular city samples: limited, local inverse-distance fallback.
    const neighbours=[];const cos=Math.cos(lat*Math.PI/180);
    for(const p of points){const d=(p.x-lon)**2*cos*cos+(p.y-lat)**2;if(d<1e-10)return [p.v[0],p.v[1],Math.hypot(...p.v)];if(d<1.25**2)neighbours.push({p,d});}
    if(neighbours.length<2||grid&&(lon<xs[0]||lon>xs.at(-1)||lat<ys[0]||lat>ys.at(-1)))return null;
    neighbours.sort((a,b)=>a.d-b.d);let u=0,v=0,w=0;
    for(const {p,d} of neighbours.slice(0,4)){const k=1/d;u+=p.v[0]*k;v+=p.v[1]*k;w+=k;}
    return [u/w,v/w,Math.hypot(u/w,v/w)];
  }
  return {sample,count:points.length};
}

function createTrails(random=Math.random) {
  let field=buildField([]),key='',particles=[],acc=0;
  const count=620,step=1/30;
  function clear(){particles=[];key='';field=buildField([]);acc=0;}
  function setRows(rows){const signature=rows.map(r=>[r.lat,r.lon,r.wind,r.direction].join(',')).join(';');if(signature===key)return;key=signature;field=buildField(rows);if(!field.count)particles=[];}
  function spawn(cam,w,h){
    const k=49*cam.z, merc=lat=>Math.log(Math.tan(Math.PI/4+lat*Math.PI/360))*180/Math.PI;
    const inverse=y=>Math.atan(Math.sinh(y*Math.PI/180))*180/Math.PI;
    for(let i=0;i<12;i++){const lon=cam.lon+(random()-.5)*w/k,lat=inverse(merc(cam.lat)+(random()-.5)*h/k);const v=field.sample(lon,lat);if(v&&v[2]>.35)return {lon,lat,age:random()*1.6,max:2+random()*2.4,trail:[[lon,lat]],tick:0};}
    return null;
  }
  function draw(ctx,rows,project,cam,dt,w,h){
    setRows(rows);if(!field.count)return;
    acc=Math.min(.13,acc+Math.max(0,dt));
    while(acc>=step){
      acc-=step;
      if(particles.length<count){for(let i=0;i<Math.min(count-particles.length,60);i++){const p=spawn(cam,w,h);if(p)particles.push(p);}}
      for(let i=particles.length-1;i>=0;i--){
        let p=particles[i];const a=field.sample(p.lon,p.lat);
        const [sx,sy]=project(p.lon,p.lat);
        if(!a||a[2]<.35||p.age>p.max||sx<-40||sx>w+40||sy<-40||sy>h+40){
          const q=spawn(cam,w,h);if(q)particles[i]=q;else particles.splice(i,1);continue;
        }
        const k=.011*step,cos=Math.max(.35,Math.cos(p.lat*Math.PI/180));
        const mid=field.sample(p.lon+a[0]*k/(2*cos),p.lat+a[1]*k/2)||a;
        p.lon+=mid[0]*k/cos;p.lat+=mid[1]*k;p.age+=step;p.tick++;
        if(p.tick%2===0){p.trail.push([p.lon,p.lat]);if(p.trail.length>11)p.trail.shift();}
      }
    }
    const bins=[[],[],[]];
    for(const p of particles){const line=p.trail.map(([x,y])=>project(x,y));line.push(project(p.lon,p.lat));for(let i=1;i<line.length;i++){const a=line[i-1],b=line[i];if(Math.hypot(a[0]-b[0],a[1]-b[1])<.08)continue;bins[Math.min(2,Math.floor(3*i/line.length))].push([a,b]);}}
    ctx.save();ctx.lineCap='round';ctx.lineJoin='round';
    const colours=['rgba(160,190,211,.12)','rgba(188,211,227,.23)','rgba(222,238,248,.43)'];
    for(let i=0;i<3;i++){ctx.beginPath();ctx.strokeStyle=colours[i];ctx.lineWidth=[.65,.85,1.1][i];for(const [a,b] of bins[i]){ctx.moveTo(...a);ctx.lineTo(...b);}ctx.stroke();}
    ctx.restore();
  }
  return {draw,clear,get size(){return particles.length;},get sampleCount(){return field.count;}};
}

function groupNearby(points,project,cell=28) {
  const bins=new Map();
  for(const p of points){if(!Number.isFinite(p.lat)||!Number.isFinite(p.lon))continue;const [x,y]=project(p.lon,p.lat);const id=Math.floor(x/cell)+','+Math.floor(y/cell);if(!bins.has(id))bins.set(id,[]);bins.get(id).push(p);}
  return [...bins.values()].map(a=>a.length===1?a[0]:{lat:a.reduce((s,p)=>s+p.lat,0)/a.length,lon:a.reduce((s,p)=>s+p.lon,0)/a.length,clusterCount:a.length});
}

function chooseLabel(x,y,w,h,viewW,viewH,occupied){
  const candidates=[[x+10,y-h/2],[x-w-10,y-h/2],[x-w/2,y-h-12],[x-w/2,y+12]];
  return candidates.map(([x,y])=>({x,y,w,h})).find(a=>a.x>=7&&a.y>=7&&a.x+a.w<=viewW-7&&a.y+a.h<=viewH-7&&!occupied.some(b=>a.x<b.x+b.w&&a.x+a.w>b.x&&a.y<b.y+b.h&&a.y+a.h>b.y))||null;
}
return {buildField,createTrails,groupNearby,chooseLabel};
})();
