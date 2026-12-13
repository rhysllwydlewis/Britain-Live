"""Audit the editable vector masters and render a genuine, standalone asset contact sheet.
Run: python checks/asset_audit.py [output.png]. Requires Playwright + Chromium.
This checks fixed artwork only; it is not evidence of external data availability.
"""
import base64
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'public'
ASSETS = PUBLIC / 'assets'
NS = '{http://www.w3.org/2000/svg}'
GROUPS = {
    'Section and information icons': ['weather', 'flood', 'quake', 'air', 'sewage', 'info', 'wind', 'water'],
    'Forecast icons': ['fc-sun', 'fc-partly', 'fc-cloud', 'fc-drizzle', 'fc-rain', 'fc-freezing', 'fc-snow', 'fc-fog', 'fc-storm', 'fc-unknown'],
    'Map and warning symbols': ['warning', 'marker-quake', 'marker-overflow', 'marker-air', 'marker-city'],
}
EXPECTED = {'bl-' + k for group in GROUPS.values() for k in group}
master = (ASSETS / 'broadcast-icons.svg').read_text().strip()
root = ET.fromstring(master)
symbols = {el.attrib['id']: el.attrib['viewBox'] for el in root.findall(NS + 'symbol')}
assert set(symbols) == EXPECTED, (set(symbols) - EXPECTED, EXPECTED - set(symbols))
assert len(root.findall(NS + 'symbol')) == len(EXPECTED), 'Duplicate symbol IDs'
ids = [el.attrib['id'] for el in root.iter() if 'id' in el.attrib]
assert len(ids) == len(set(ids)), 'Duplicate SVG IDs'
for target in re.findall(r'url\(#([^)]*)\)', master):
    assert target in ids, target
inline = master.replace('viewBox="0 0 54 42"', 'aria-hidden="true" width="0" height="0" style="position:absolute;overflow:hidden"', 1)
assert re.search(r'<body>(<svg\b.*?</svg>)<div id="screen">', (PUBLIC / 'index.html').read_text(), re.S).group(1) == inline, 'Inline sprite is out of sync'
for path in ASSETS.glob('*.svg'):
    ET.parse(path)
METEO = ['clear-day','clear-night','partly-cloudy-day','partly-cloudy-night','overcast','fog','drizzle','sleet','rain','snow','thunderstorms','not-available']
for name in METEO:
    root = ET.parse(ASSETS / 'meteocons' / (name + '.svg')).getroot()
    assert root.tag == NS + 'svg' and root.attrib.get('viewBox'), name
assert (ASSETS/'meteocons/LICENSE.txt').is_file()
css = (ASSETS / 'broadcast.css').read_text()
for path in re.findall(r"url\(['\"]?(/assets/[^)'\"]+)['\"]?\)", css):
    assert (PUBLIC / path[1:]).is_file(), path

def data(name):
    return 'data:image/svg+xml;base64,' + base64.b64encode((ASSETS / name).read_bytes()).decode()

def tile(key, label=None, color='#c0e1ff'):
    name = 'bl-' + key
    return f'<div class="tile" style="--ink:{color}"><svg viewBox="{symbols[name]}" aria-hidden="true"><use href="#{name}"/></svg><span>{label or key.removeprefix("fc-").removeprefix("marker-").replace("-", " ").title()}</span></div>'

colors = {'marker-quake': '#ff777d', 'marker-overflow': '#d5a5df', 'marker-air': '#8bc6a8', 'marker-city': '#f0f5ef'}
body = ''
for title, keys in GROUPS.items():
    body += f'<h2>{title}</h2><div class="grid">'
    for k in keys:
        if k == 'warning':
            for name, color in [('Severe warning', '#f56e76'), ('Flood warning', '#ffb74f'), ('Flood alert', '#e8d66c')]:
                body += tile(k, name, color)
        else:
            body += tile(k, color=colors.get(k, '#c0e1ff'))
    body += '</div>'
body += '<h2>Production animated forecast icons · Meteocons (MIT)</h2><div class="grid">'
for name in METEO:
    body += f'<div class="meteo-tile"><img src="{data("meteocons/" + name + ".svg")}" alt=""><span>{name.replace("-", " ").title()}</span></div>'
body += '</div>'
html = '''<!doctype html><html lang="en-GB"><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;padding:35px 46px;background:#071522;color:#edf4fb;font:18px Arial,sans-serif}h1{font-size:38px;margin:0 0 9px;letter-spacing:-.8px}p{color:#a8bed0;margin:0 0 20px}h2{font-size:24px;margin:26px 0 12px}.grid{display:grid;grid-template-columns:repeat(10,1fr);gap:11px}.tile{height:125px;border:1px solid #456078;background:#101f2c;border-radius:9px;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:9px}.tile svg{width:69px;height:57px;color:var(--ink)}.tile span,.meteo-tile span{font-size:16px;color:#d5e2ee;text-align:center}.meteo-tile{height:125px;border:1px solid #456078;background:#101f2c;border-radius:9px;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:5px}.meteo-tile img{width:86px;height:78px;object-fit:contain}.bands{display:grid;grid-template-columns:1fr 1fr;gap:16px}.band{border-radius:13px;border:1px solid #587088;overflow:hidden;height:136px;background:url(''' + data('panel-shell.svg') + ''') center/100% 100%}.band h3{background:url(''' + data('panel-header.svg') + ''') center/100% 100%;margin:0;padding:16px 20px;font-size:23px}.band.green h3{background-image:url(''' + data('panel-header-air.svg') + ''')}.band p{margin:20px}.footer{margin-top:22px;font-size:15px;color:#9eb4c7}
</style><body>''' + inline + '<h1>Britain Live · Vector asset catalogue</h1><p>23 original scalable symbols · 12 animated Meteocons · three reusable panel artworks</p>' + body + '<h2>Panel artwork</h2><div class="bands"><div class="band"><h3>Blue title band</h3><p>Shared navy body shell</p></div><div class="band green"><h3>Air-quality title band</h3><p>Shared navy body shell</p></div></div><div class="footer">Actual production SVGs, rendered in Chromium. No live data is shown.</div></body></html>'
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'asset-catalogue.png'
out.parent.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    executable=os.environ.get('CHROMIUM_PATH')
    browser = p.chromium.launch(**({'executable_path':executable} if executable else {}), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 1920, 'height': 900})
    page.set_content(html)
    assert page.locator('.tile').count() == len(EXPECTED) + 2
    assert page.locator('.meteo-tile').count() == len(METEO)
    page.wait_for_function("[...document.querySelectorAll('.meteo-tile img')].every(im=>im.complete&&im.naturalWidth>0)")
    geometry = page.locator('.tile svg use').evaluate_all('els=>els.map(e=>{const b=e.getBBox(),v=e.ownerSVGElement.viewBox.baseVal;return {id:e.getAttribute("href"),w:b.width,h:b.height,inside:b.x>=v.x-.5&&b.y>=v.y-.5&&b.x+b.width<=v.x+v.width+.5&&b.y+b.height<=v.y+v.height+.5}})')
    assert all(g['w'] > 0 and g['h'] > 0 and g['inside'] for g in geometry), geometry
    page.screenshot(path=str(out), full_page=True)
    browser.close()
print(f'{len(EXPECTED)} symbols, {len(METEO)} animated Meteocons, 3 panel SVGs, all references, sprite synchronisation and glyph bounds passed; {out}')
