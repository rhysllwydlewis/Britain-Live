"""Rebuild clipped GSHHG coastline GeoJSON from Basemap's intermediate dataset.
Requires basemap==2.0.0, shapely. Original dataset provided separately by Basemap data.
"""
from pathlib import Path
import json
from mpl_toolkits.basemap import Basemap
from shapely.geometry import Polygon, mapping
m=Basemap(projection='cyl',llcrnrlon=-15,llcrnrlat=47,urcrnrlon=10,urcrnrlat=63,resolution='i')
features=[]
for kind,polys in [('land',m.landpolygons),('lake',m.lakepolygons)]:
 for p in polys:
  shape=Polygon(p.get_coords()).simplify(.012,preserve_topology=True)
  if shape.is_empty:continue
  coords=mapping(shape)
  features.append({'type':'Feature','properties':{'name':kind},'geometry':coords})
Path(__file__).resolve().parents[1].joinpath('public/map.json').write_text(json.dumps({'type':'FeatureCollection','features':features},separators=(',',':')))
