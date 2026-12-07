"""Independent frozen-baseline fidelity acceptance for Dec 7 text cleanup."""
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
BASE=Path.home()/'.local/state/voltoshare/text-cleanup-2026-12-07'
ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
changes={5:(73,lambda t:t.replace(', provisorisch','')),7:(95,lambda t:''),12:(27,lambda t:''),15:(82,lambda t:t.split(' · Rechnerbasis')[0]),16:(73,lambda t:''),18:(94,lambda t:'')}
pptx=ROOT/'website-src/downloads/VoltoShare-Praesentation.pptx'
with ZipFile(BASE/pptx.name) as a,ZipFile(pptx) as b:
 assert a.namelist()==b.namelist()
 allowed={f'ppt/slides/slide{i}.xml' for i in changes}
 for name in a.namelist():
  if name not in allowed:assert a.read(name)==b.read(name),name
 for page,(sid,transform) in changes.items():
  name=f'ppt/slides/slide{page}.xml';old=E.fromstring(a.read(name));new=E.fromstring(b.read(name))
  xp=f'.//p:sp[p:nvSpPr/p:cNvPr[@id="{sid}"]]'
  x=old.xpath(xp,namespaces=ns)[0];y=new.xpath(xp,namespaces=ns)[0]
  tx=lambda el:''.join(el.xpath('.//a:t/text()',namespaces=ns))
  assert tx(y)==transform(tx(x)),(page,tx(y))
  for node in [x,y]:
   for t in node.xpath('.//a:t',namespaces=ns):t.text=''
  assert E.tostring(old)==E.tostring(new),page
m=json.loads((ROOT/'website-src/presentation-data.json').read_text());assert m['revision']==hashlib.sha256(pptx.read_bytes()).hexdigest()[:12]
assert len(m['slides'])==16 and m['pdfPageCount']==18
for slide in m['slides']+m['supplementPages']:
 name=slide['image'].split('/')[-1].split('?')[0]
 if slide['pdfPage'] not in changes:assert (BASE/'slides'/name).read_bytes()==(ROOT/'website-src/assets/slides'/name).read_bytes(),name
print('PASS: only six allowed text objects changed; all other payloads, formatting and 12 unedited page renders unchanged; revision and counts match.')
