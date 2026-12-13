"""Build bundled Web Mercator imagery from basemap-data's NASA Blue Marble raster.
Run with Pillow, NumPy and basemap-data installed. No runtime dependency.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, json
from importlib.util import find_spec
ROOT=Path(__file__).resolve().parents[1]
source=Path(find_spec('mpl_toolkits.basemap_data').submodule_search_locations[0])/'bmng.jpg'
im=Image.open(source).convert('RGB'); w,h=im.size
west,east,south,north=-19,13,44,65
merc=lambda lat:np.degrees(np.log(np.tan(np.pi/4+np.radians(lat)/2)))
W=1600; H=round(W*(merc(north)-merc(south))/(east-west))
xs=np.linspace(west,east,W); ys=np.linspace(merc(north),merc(south),H); lats=np.degrees(2*np.arctan(np.exp(np.radians(ys)))-np.pi/2)
# Bilinear reprojection using Pillow's per-row box resampling.
out=Image.new('RGB',(W,H)); x0=(west+180)*w/360; x1=(east+180)*w/360
for i,lat in enumerate(lats):
 y=(90-lat)*h/180
 out.paste(im.transform((W,1),Image.Transform.AFFINE,((x1-x0)/W,0,x0,0,1,y),Image.Resampling.BILINEAR),(0,i))
# The bundled shaded relief raster has twice the angular sampling of Blue Marble.
# Blend its local luminance detail, not its colours, into the true satellite base.
relief=Image.open(source.with_name('shadedrelief.jpg')).convert('RGB'); rw,rh=relief.size
shade=Image.new('RGB',(W,H)); x0=(west+180)*rw/360; x1=(east+180)*rw/360
for i,lat in enumerate(lats):
 y=(90-lat)*rh/180
 shade.paste(relief.transform((W,1),Image.Transform.AFFINE,((x1-x0)/W,0,x0,0,1,y),Image.Resampling.BILINEAR),(0,i))
sharp=np.asarray(shade.convert('L')).astype(float); smooth=np.asarray(shade.convert('L').filter(ImageFilter.GaussianBlur(7))).astype(float)
local=np.clip((sharp-smooth)*1.35,-45,45)[...,None]
# Coastline-derived land mask keeps the water dark and the shore sharp.
mask=Image.new('L',(W,H)); draw=ImageDraw.Draw(mask)
def xy(lon,lat):return ((lon-west)/(east-west)*(W-1),(merc(north)-merc(lat))/(merc(north)-merc(south))*(H-1))
for f in json.loads((ROOT/'public/map.json').read_text())['features']:
 g=f['geometry']; polys=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
 for poly in polys:
  draw.polygon([xy(*p) for p in poly[0]],fill=0 if f['properties']['name']=='lake' else 255)
  for ring in poly[1:]:draw.polygon([xy(*p) for p in ring],fill=0)
a=np.asarray(out).astype(float); m=np.asarray(mask)/255.; m=m[...,None]; lum=a.mean(axis=2,keepdims=True)
land=np.clip(a*1.35+np.array([11,21,10])+lum*.07+local,0,255); sea=np.clip(a*.26+np.array([7,20,31]),0,255)
Image.fromarray((land*m+sea*(1-m)).astype('uint8')).save(ROOT/'public/terrain.jpg',quality=92,optimize=True)
