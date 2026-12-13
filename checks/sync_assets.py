"""Synchronise the inline symbol library from the editable SVG asset."""
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]/'public'
sprite=(root/'assets/broadcast-icons.svg').read_text().strip().replace('viewBox="0 0 54 42"','aria-hidden="true" width="0" height="0" style="position:absolute;overflow:hidden"',1)
path=root/'index.html';html=path.read_text()
updated,n=re.subn(r'(?<=<body>)<svg\b.*?</svg>(?=<div id="screen">)',lambda _:sprite,html,count=1,flags=re.S)
if n!=1:raise SystemExit('Inline icon slot not found')
path.write_text(updated)
