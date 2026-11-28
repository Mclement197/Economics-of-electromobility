#!/usr/bin/env python3
"""Render one editable deck into PDF, stable browser art and accessible text.

The 17 numbered website steps map to 19 native pages: the Cham finance step
has two supplementary, deliberately unnumbered pages in PDF and PowerPoint.
"""
import argparse, hashlib, json, os, shutil, subprocess, tempfile
from pathlib import Path
from pptx import Presentation
from presentation_structure import PAGES, SLIDES, SOURCE_ORDER
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--source',type=Path,default=Path.home()/'.local/state/voltoshare/source-2026-11-24/Voltoshare_Slides_Final.pptx')
p.add_argument('--office',default=os.environ.get('LIBREOFFICE','libreoffice'))
p.add_argument('--pdf',type=Path,help='Use an already-rendered PDF including hidden pages')
a=p.parse_args()
pptx=ROOT/'website-src/downloads/VoltoShare-Praesentation.pptx';pdf=pptx.with_suffix('.pdf')
prs=Presentation(pptx)
if len(prs.slides)!=len(PAGES):raise SystemExit('Editable output does not match the revised presentation structure')
if a.pdf:
 shutil.copy2(a.pdf,pdf)
else:
 with tempfile.TemporaryDirectory(prefix='volto-export-') as tmp:
  subprocess.run([a.office,'-env:UserInstallation='+Path(tmp,'profile').as_uri(),'--headless','--convert-to','pdf:impress_pdf_Export:{"ExportHiddenSlides":{"type":"boolean","value":"true"}}','--outdir',tmp,str(pptx)],check=True,timeout=240)
  rendered=Path(tmp)/pdf.name
  if not rendered.exists():raise SystemExit('Impress did not produce a fresh PDF')
  shutil.copy2(rendered,pdf)
info=subprocess.check_output(['pdfinfo',str(pdf)],text=True)
if next((line.split(':',1)[1].strip() for line in info.splitlines() if line.startswith('Pages:')),None)!=str(len(PAGES)):raise SystemExit('Expected 19 PDF pages: 17 numbered slides and 2 unnumbered finance sheets')
revision=hashlib.sha256(pptx.read_bytes()).hexdigest()[:12]
assets=ROOT/'website-src/assets/slides';assets.mkdir(exist_ok=True)
def walk(shapes):
 for s in shapes:
  if s.shape_type==6:yield from walk(s.shapes)
  else:yield s
slides=[];supplements=[]
for page,s in zip(PAGES,prs.slides):
 texts=[];charts=[]
 for shape in walk(s.shapes):
  if shape.has_text_frame and shape.text.strip():texts.append(shape.text)
  if shape.has_table:
   for row in shape.table.rows:texts.append(' · '.join(c.text for c in row.cells))
  if shape.has_chart:
   chart=shape.chart
   charts.append({'title':chart.chart_title.text_frame.text if chart.has_title and chart.chart_title.has_text_frame else '', 'categories':[str(c.label) for c in chart.plots[0].categories], 'series':[{'name':x.name,'values':list(x.values)} for x in chart.series]})
 title=s.shapes.title.text if s.shapes.title and s.shapes.title.text.strip() else next((t for t in texts if t.strip() and t!='VoltoShare' and not t.strip().isdigit()),'VoltoShare')
 if page['number']==1:title='VoltoShare'
 if page['kind']=='finance':title='Finanzen: Cham'
 i=page['number'];native=page['pdfPage']
 filename=f'slide-{i:02d}' if i is not None else page['kind']
 image=assets/f'{filename}.svg';raster=assets/f'{filename}.png'
 subprocess.run(['pdftocairo','-svg','-f',str(native),'-l',str(native),str(pdf),str(image)],check=True,timeout=60)
 subprocess.run(['pdftocairo','-png','-singlefile','-scale-to','2560','-f',str(native),'-l',str(native),str(pdf),str(raster.with_suffix(''))],check=True,timeout=60)
 item={**page,'title':title,'hidden':s._element.get('show')=='0','image':f'/assets/slides/{raster.name}?v={revision}','text':texts,'charts':charts,'notes':s.notes_slide.notes_text_frame.text if s.has_notes_slide else ''}
 (slides if i is not None else supplements).append(item)
expected={f'slide-{i:02d}.{ext}' for i in range(1,len(SLIDES)+1) for ext in ['svg','png']}
for stale in [*assets.glob('slide-*.svg'), *assets.glob('slide-*.png')]:
 if stale.name not in expected:stale.unlink()
manifest={'title':'VoltoShare','revision':revision,'includedSourceSlides':SOURCE_ORDER,'sourceSha256':hashlib.sha256(a.source.read_bytes()).hexdigest(),'pdfPageCount':len(PAGES),'supplementPages':supplements,'slides':slides}
(ROOT/'website-src/presentation-data.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(f'Exported {len(slides)} numbered slides, {len(supplements)} unnumbered finance sheets, native PDF and accessible transcript ({revision})')
