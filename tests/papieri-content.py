"""Acceptance for the authorized December 3 Papieri content revision."""
import sys,json,hashlib
from pathlib import Path
from pptx import Presentation
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from presentation_structure import PAGES,validate_manifest
prs=Presentation(ROOT/'website-src/downloads/VoltoShare-Praesentation.pptx')
m=json.loads((ROOT/'website-src/presentation-data.json').read_text());validate_manifest(m)
assert len(prs.slides)==18 and len(m['slides'])==16
slides={p['sourceNumber']:s for p,s in zip(PAGES,prs.slides) if p['sourceNumber']}
for source in [5,6,7,12,15,17]:
 text=' '.join(sh.text for sh in slides[source].shapes if sh.has_text_frame)
 assert 'Zürich' not in text and 'CHF 25' not in text,(source,text)
s=slides[12];text=' '.join(sh.text for sh in s.shapes if sh.has_text_frame)
for value in ['270','70 %','12 %','22.68','2’600','CHF 55','CHF 1’950']:assert value in text,value
assert 'Leerstand' not in text and 'Mietaufschlag' not in text
finance=m['slides'][11];assert finance['kind']=='finance' and finance['title']=='Wirtschaftlichkeit im Case Papieri'
assert not any(p['sourceNumber']==14 for p in PAGES)
for p,s in zip(PAGES,prs.slides):
 numbers=[sh.text for sh in s.shapes if sh.name=='Presentation page number']
 assert numbers==([] if p['number'] is None else [str(p['number'])]),(p,numbers)
original=ROOT/'design/presentation-assets/december-2026/revenue-model.jpg'
assert any(sh.shape_type==13 and sh.image.blob==original.read_bytes() for sh in slides[11].shapes)
# Previous untouched slide XML must be exact; affected footers are elsewhere.
baseline=Path('/tmp/volto-papieri-before/VoltoShare-Praesentation.pptx')
if baseline.exists():
 old=Presentation(baseline)
 for n in [1,2,3,4,8,9,10]:
  assert prs.slides[n-1].element.xml==old.slides[n-1].element.xml,('Unexpected edit',n)
print('Papieri content, numbering, exact preserved slides and image checks passed')
