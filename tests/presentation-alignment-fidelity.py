"""Independent content + geometry gate for the cosmetic alignment release."""
from collections import Counter
from pathlib import Path
import argparse, hashlib, json,sys
from pptx import Presentation
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--baseline',type=Path,default=Path.home()/'.local/state/voltoshare/alignment-baseline-2026-12-03/VoltoShare-Praesentation.pptx');a=p.parse_args()
sys.path.insert(0,str(ROOT/'scripts'))
from presentation_structure import PAGES
before=Presentation(a.baseline);after=Presentation(ROOT/'website-src/downloads/VoltoShare-Praesentation.pptx')
checks=0
def eq(a,b,label):
 global checks
 assert a==b,(label,a,b)
 checks+=1
def walk(shapes):
 for s in shapes:
  yield s
  if s.shape_type==6:yield from walk(s.shapes)
def inventory(slide):
 text=Counter();pictures=Counter();tables=[];charts=[]
 for sh in walk(slide.shapes):
  if sh.has_text_frame:text[sh.text]+=1
  if sh.shape_type==13:pictures[hashlib.sha256(sh.image.blob).hexdigest()]+=1
  if sh.has_table:tables.append([[cell.text for cell in row.cells] for row in sh.table.rows])
  if sh.has_chart:
   charts.append(([str(c.label) for c in sh.chart.plots[0].categories],[(s.name,list(s.values)) for s in sh.chart.series]))
 notes=slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else None
 links=Counter((rel.reltype,rel.target_ref) for rel in slide.part.rels.values() if rel.is_external)
 return text,pictures,tables,charts,notes,slide.element.get('show'),links

eq(len(before.slides),18,'baseline pages');eq(len(after.slides),18,'output pages')
for i,(old,new,page) in enumerate(zip(before.slides,after.slides,PAGES),1):
 old_inventory,new_inventory=inventory(old),inventory(new)
 if page['number']==1:
  asset=(ROOT/'design/presentation-assets/qr/website.png').read_bytes()
  qr=[sh for sh in new.shapes if sh.name=='Cover website QR code']
  eq(len(qr),1,'one authorized cover QR picture')
  eq(qr[0].image.blob,asset,'exact cover QR asset')
  eq((qr[0].left,qr[0].top,qr[0].width,qr[0].height),tuple(map(Inches,(.9,4.2,2.1,2.1))),'cover QR bounds')
  new_inventory[1].subtract({hashlib.sha256(asset).hexdigest():1})
 # Authorized 6 December illustration: preserve existing text and account for
 # exactly the added editable callouts/empty decorative shapes on slide 11.
 if page['number']==11:
  added=[sh for sh in new.shapes if sh.name.startswith('Papieri house · ')]
  eq(Counter(sh.text for sh in added if sh.has_text_frame and sh.text),
     Counter(['270','Wohnungen','70 %','mit Parkplatz','12 %','mit E-Auto','Tiefgarage · 6 Ladepunkte']),
     'authorized house illustration labels')
  new_inventory[0].subtract(Counter(sh.text for sh in added if sh.has_text_frame))
 # Explicit 3 December follow-up: one website QR picture on Q&A only.
 if page['sourceNumber']==16:
  asset=(ROOT/'design/presentation-assets/qr/website.png').read_bytes()
  qr=[sh for sh in new.shapes if sh.name=='Q&A website QR code']
  eq(len(qr),1,'one authorized Q&A QR picture')
  eq(qr[0].image.blob,asset,'exact QR asset')
  eq((qr[0].left,qr[0].top,qr[0].width,qr[0].height),tuple(map(Inches,(.65,4.5,2.1,2.1))),'QR bounds')
  new_inventory[1].subtract({hashlib.sha256(asset).hexdigest():1})
 for label,x,y in zip(['all text frames','picture bytes and occurrence counts','table cells','all chart data','notes','visibility','external links'],old_inventory,new_inventory):eq(x,y,f'{i}: {label}')
 for sh in new.shapes:
  if sh.name=='Presentation title':eq((sh.left,sh.top,sh.width,sh.height),tuple(map(Inches,(.65,.55,12.03,.82))),f'{i} title grid')
  if sh.name=='Presentation subtitle':eq((sh.left,sh.top),tuple(map(Inches,(.65,1.43))),f'{i} subtitle grid')
  if sh.name=='Presentation page number':
   eq(sh.text,str(page['number']),f'{i} number');eq((sh.left,sh.top,sh.width,sh.height),tuple(map(Inches,(12.13,7.05,.55,.20))),f'{i} number bounds')
   eq(sh.text_frame.paragraphs[0].alignment,PP_ALIGN.RIGHT,f'{i} number alignment')
original=ROOT/'design/presentation-assets/december-2026/revenue-model.jpg'
image=next(sh for sh in after.slides[9].shapes if sh.shape_type==13 and sh.image.blob==original.read_bytes())
eq((image.crop_left,image.crop_right,image.crop_top,image.crop_bottom),(0,0,0,0),'original diagram uncropped')
# Equal table row pitch across both finance assumption columns.
tables=[sh.table for sh in after.slides[12].shapes if sh.has_table]
eq(set(row.height for t in tables for row in t.rows),{Inches(.258)},'supplement identical row heights')
# Roadmap quarter labels must not touch the timeline nodes (4 December fix).
roadmap={sh.shape_id:sh for sh in after.slides[15].shapes}
for date,heading,node in [(40,42,100),(44,46,101),(48,50,102),(52,54,103),(56,58,104)]:
 sh=roadmap[date]
 eq(sh.left,roadmap[heading].left,'quarter aligned with milestone')
 eq((sh.top,sh.height),tuple(map(Inches,(2.48,.30))),'quarter common row')
 eq(sh.text_frame.word_wrap,False,'single-line quarter label')
 eq(sh.top+sh.height<roadmap[node].top,True,'quarter box clear of marker')
# No missing/different content in the browser transcript after final export.
manifest=json.loads((ROOT/'website-src/presentation-data.json').read_text())
eq(manifest['revision'],hashlib.sha256((ROOT/'website-src/downloads/VoltoShare-Praesentation.pptx').read_bytes()).hexdigest()[:12],'export revision matches final PowerPoint')
for item in [*manifest['slides'],*manifest['supplementPages']]:
 slide=after.slides[item['pdfPage']-1]
 expected=[]
 for sh in walk(slide.shapes):
  if sh.has_text_frame and sh.text.strip():expected.append(sh.text)
  if sh.has_table:expected.extend(' · '.join(c.text for c in row.cells) for row in sh.table.rows)
 eq(item['text'],expected,f"transcript {item['pdfPage']}")
print(f'PASS {checks} alignment content/geometry checks; authorized Q&A QR and Papieri illustration accounted for')
