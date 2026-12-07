#!/usr/bin/env python3
"""Render one editable deck into PDF, stable browser art and accessible text.

The shared structure defines the numbered website steps and native pages;
the Cham finance step has two deliberately unnumbered export supplements.
"""
import argparse, hashlib, json, os, shutil, subprocess, tempfile
from pathlib import Path
from pptx import Presentation
from presentation_structure import PAGES, SLIDES, SOURCE_ORDER, SOURCE_PDF_PAGES, artwork_names, validate_manifest
from presentation_market_update import CONTENT_UPDATE
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--source',type=Path,default=Path.home()/'.local/state/voltoshare/source-2026-12-01/Voltoshare_Slides_Final.pdf',help='Supplied content-source PDF (kept private; only its SHA-256 is published)')
p.add_argument('--office',default=os.environ.get('LIBREOFFICE','libreoffice'))
p.add_argument('--pdf',type=Path,help='Use an already-rendered PDF of the active visible deck')
a=p.parse_args()
pptx=ROOT/'website-src/downloads/VoltoShare-Praesentation.pptx';pdf=pptx.with_suffix('.pdf')
prs=Presentation(pptx)
if len(prs.slides)!=len(PAGES):raise SystemExit('Editable output does not match the revised presentation structure')
if any(s._element.get('show')=='0' for s in prs.slides):raise SystemExit('Hidden slides are forbidden in the published deck')
if a.source.suffix.lower()!='.pdf' or not a.source.read_bytes().startswith(b'%PDF-'):raise SystemExit('Content source must be the supplied PDF')
if a.pdf:
 shutil.copy2(a.pdf,pdf)
else:
 with tempfile.TemporaryDirectory(prefix='volto-export-') as tmp:
  subprocess.run([a.office,'-env:UserInstallation='+Path(tmp,'profile').as_uri(),'--headless','--convert-to','pdf:impress_pdf_Export:{"ExportHiddenSlides":{"type":"boolean","value":"false"}}','--outdir',tmp,str(pptx)],check=True,timeout=240)
  rendered=Path(tmp)/pdf.name
  if not rendered.exists():raise SystemExit('Impress did not produce a fresh PDF')
  shutil.copy2(rendered,pdf)
info=subprocess.check_output(['pdfinfo',str(pdf)],text=True)
if next((line.split(':',1)[1].strip() for line in info.splitlines() if line.startswith('Pages:')),None)!=str(len(PAGES)):raise SystemExit(f'Expected {len(PAGES)} PDF pages: {len(SLIDES)} numbered slides and {len(PAGES)-len(SLIDES)} finance supplements')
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
 # Keep the revenue diagram navigation label stable across layout revisions.
 if page['number']==10:title='Produkt: Leistungsversprechen und Ertragsmodell'
 if page['kind']=='finance':title='Wirtschaftlichkeit im Case Papieri'
 i=page['number'];native=page['pdfPage']
 filename=f'slide-{i:02d}' if i is not None else page['kind']
 image=assets/f'{filename}.svg';raster=assets/f'{filename}.png'
 subprocess.run(['pdftocairo','-svg','-f',str(native),'-l',str(native),str(pdf),str(image)],check=True,timeout=60)
 subprocess.run(['pdftocairo','-png','-singlefile','-scale-to','2560','-f',str(native),'-l',str(native),str(pdf),str(raster.with_suffix(''))],check=True,timeout=60)
 item={**page,'title':title,'hidden':s._element.get('show')=='0','image':f'/assets/slides/{raster.name}?v={revision}','text':texts,'charts':charts,'notes':s.notes_slide.notes_text_frame.text if s.has_notes_slide else ''}
 (slides if i is not None else supplements).append(item)
expected=artwork_names()
for stale in [*assets.glob('*.svg'), *assets.glob('*.png')]:
 if stale.name not in expected:stale.unlink()
manifest={'title':'VoltoShare','revision':revision,'includedSourceSlides':SOURCE_ORDER,'templateSourceSlides':SOURCE_ORDER,'sourceType':'pdf','includedSourcePdfPages':SOURCE_PDF_PAGES,'sourceSha256':hashlib.sha256(a.source.read_bytes()).hexdigest(),'pdfPageCount':len(PAGES),'supplementPages':supplements,'slides':slides}
validate_manifest(manifest)
manifest['contentUpdates']=[CONTENT_UPDATE]
(ROOT/'website-src/presentation-data.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(f'Exported {len(slides)} numbered slides, {len(supplements)} unnumbered finance sheets, native PDF and accessible transcript ({revision})')
