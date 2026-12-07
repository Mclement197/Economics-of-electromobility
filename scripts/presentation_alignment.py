"""Final cosmetic alignment pass. Text, media, notes and data are immutable.

Runs after all source-indexed and editorial passes. Shared grid is enforced last
so old styling cannot reintroduce conflicting padding, bullets or baselines.
"""
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.dml.color import RGBColor
from pptx.oxml.xmlchemy import OxmlElement
from presentation_design_refresh import box, style, INK, MUTED, GREEN, WHITE, TINT
from presentation_structure import PAGES

def tx(d,sid,x,y,w,h,size=None,color=None,bold=None,align=PP_ALIGN.LEFT,middle=False):
 sh=d[sid];box(sh,x,y,w,h)
 tf=sh.text_frame;tf.auto_size=MSO_AUTO_SIZE.NONE;tf.word_wrap=True
 tf.vertical_anchor=MSO_ANCHOR.MIDDLE if middle else MSO_ANCHOR.TOP
 tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
 for p in tf.paragraphs:
  p.alignment=align;p.space_before=p.space_after=Pt(0);p.line_spacing=1.06
  for f in [p.font,*[r.font for r in p.runs]]:
   if size is not None:f.size=Pt(size)
   if color is not None:f.color.rgb=RGBColor.from_string(color)
   if bold is not None:f.bold=bold
 return sh

def no_bullets(sh):
 for p in sh.text_frame.paragraphs:
  pr=p._p.get_or_add_pPr();pr.set('marL','0');pr.set('indent','0')
  for child in list(pr):
   if child.tag.rsplit('}',1)[-1].startswith('bu'):pr.remove(child)
  pr.append(OxmlElement('a:buNone'))

def align_roadmap_quarters(prs):
 """Keep quarter descenders clear of the timeline without moving milestones."""
 index=next(i for i,page in enumerate(PAGES) if page['sourceNumber']==8)
 d={sh.shape_id:sh for sh in prs.slides[index].shapes}
 for j,sid in enumerate([40,44,48,52,56]):
  sh=tx(d,sid,.65+j*2.45,2.48,2.2,.30,14,GREEN,True,middle=True)
  sh.text_frame.word_wrap=False
  for p in sh.text_frame.paragraphs:
   p.line_spacing=1.0
   for f in [p.font,*[r.font for r in p.runs]]:f.name='Liberation Sans'

def align_roadmap_phase_two(prs):
 """7 Dec follow-up: center Phase2, align caption column, add 'private'."""
 index=next(i for i,page in enumerate(PAGES) if page['sourceNumber']==8)
 d={sh.shape_id:sh for sh in prs.slides[index].shapes}
 header,caption=d[37],d[38]
 if header.text=='Phase 2  |Weiterentwicklung des Produktes':
  header.text_frame.paragraphs[0].runs[0].text='Phase 2  |  '
 if caption.text=='Das «Airbnb» für Ladestationen und Parkplätze':
  for run in caption.text_frame.paragraphs[0].runs:
   if run.text=='Ladestationen':run.text='private Ladestationen'
 assert header.text=='Phase 2  |  Weiterentwicklung des Produktes'
 assert caption.text=='Das «Airbnb» für private Ladestationen und Parkplätze'
 for sid,x,w,size in [(37,.84,5.73,14),(38,7.54,4.92,12.5)]:
  sh=tx(d,sid,x,4.635,w,.29,size,middle=True)
  sh.text_frame.word_wrap=False
  for paragraph in sh.text_frame.paragraphs:
   paragraph.line_spacing=1.0
   for end in paragraph._p.xpath('./a:endParaRPr'):end.set('sz',str(int(size*100)))

def correct_roadmap_pilot(prs):
 """User's 7 December grammar correction; preserve every other object."""
 index=next(i for i,page in enumerate(PAGES) if page['sourceNumber']==8)
 shape=next(sh for sh in prs.slides[index].shapes if sh.shape_id==55)
 for paragraph in shape.text_frame.paragraphs:
  for run in paragraph.runs:
   if 'funktionieren' in run.text:run.text=run.text.replace('funktionieren','funktioniert')
 assert shape.text=='1 Gebäude in der Stadt Zug funktioniert als Pilotprojekt zur Produktoptimierung'

def table(sh,widths,row_height,size=12.0,groups=False):
 t=sh.table
 for c,w in zip(t.columns,widths):c.width=Inches(w)
 for i,row in enumerate(t.rows):
  row.height=Inches(row_height)
  group=groups and i>0 and not row.cells[1].text.strip()
  for j,c in enumerate(row.cells):
   c.margin_left=c.margin_right=Inches(.10);c.margin_top=c.margin_bottom=Inches(.025)
   c.vertical_anchor=MSO_ANCHOR.MIDDLE
   c.fill.solid();c.fill.fore_color.rgb=RGBColor.from_string(GREEN if i==0 else TINT if group or i%2==0 else WHITE)
   for p in c.text_frame.paragraphs:
    p.space_before=p.space_after=Pt(0);p.line_spacing=1.0;p.alignment=PP_ALIGN.LEFT if j==0 else PP_ALIGN.RIGHT
    for f in [p.font,*[r.font for r in p.runs]]:
     f.name='Liberation Sans';f.size=Pt(size);f.bold=i==0 or group
     f.color.rgb=RGBColor.from_string(WHITE if i==0 else GREEN if group else INK)


def apply(prs):
 # The common running furniture gets identical baseline treatment on all pages.
 for page,s in zip(PAGES,prs.slides):
  d={sh.shape_id:sh for sh in s.shapes}
  for sh in s.shapes:
   if sh.name=='Presentation title':
    tx(d,sh.shape_id,.65,.55,12.03,.82,35,INK,True);sh.text_frame.word_wrap=False
   elif sh.name=='Presentation subtitle':
    tx(d,sh.shape_id,.65,1.43,12.03,.30,14,MUTED,False);sh.text_frame.word_wrap=False
   elif sh.name=='Presentation page number':
    tx(d,sh.shape_id,12.13,7.05,.55,.20,10,MUTED,False,PP_ALIGN.RIGHT)
   elif sh.has_text_frame and sh.text.strip() and sh.top>=Inches(6.95):
    tx(d,sh.shape_id,.65,7.05,8.8,.20,10,MUTED,False)
  # No paragraph after-space in footer labels, no accidental wrap/auto-fit.
  for sh in s.shapes:
   if sh.has_text_frame and sh.text.strip() and sh.top>=Inches(6.95):
    sh.text_frame.word_wrap=False
    for p in sh.text_frame.paragraphs:p.line_spacing=1.0

 # 1: align the cover masthead and place the inherited decorative group below
 # the original photograph. No pictures or original vector objects are removed.
 s=prs.slides[0];d={sh.shape_id:sh for sh in s.shapes}
 tx(d,32,7.55,.72,5.05,1.18,16,MUTED,False,middle=True)
 d[5].top-=Inches(.06)
 tree=s.shapes._spTree;tree.remove(d[5].element);tree.insert(list(tree).index(d[2].element),d[5].element)

 # 3: each name block gets the same allocated two-line region and metadata gap.
 s=prs.slides[2];d={sh.shape_id:sh for sh in s.shapes}
 for j,(name,label,number) in enumerate([(36,38,39),(43,45,46),(50,52,53),(57,59,60),(64,66,67)]):
  x=.65+j*4.10 if j<3 else 2.70+(j-3)*4.10;y=2 if j<3 else 4.35
  tx(d,name,x+1.68,y+.27,1.97,.68,17,INK,True,middle=True)
  tx(d,label,x+1.68,y+1.16,1.97,.22,11,MUTED,False)
  tx(d,number,x+1.68,y+1.47,1.97,.30,14,GREEN,True)

 # 4: every matrix option and row label shares the same vertical centre.
 s=prs.slides[3];d={sh.shape_id:sh for sh in s.shapes}
 rows=[(15,[22,23]),(17,[25,26,27]),(18,[28,29,30]),(19,[45,47,49,51]),(20,[54,56,58,60]),(21,[63,65])]
 for r,(label,options) in enumerate(rows):
  y=2.87+r*.59
  tx(d,label,.65,y,3.3,.49,15.5,MUTED,True,middle=True)
  for sid in options:
   sh=d[sid];tx(d,sid,sh.left/Inches(1),y,sh.width/Inches(1),.49,12 if sid==56 else 14,align=PP_ALIGN.CENTER,middle=True)

 # 5/6: shared card padding; move two-line captions away from card bottoms.
 for index,values,labels,headline,bodies in [(4,[72,75,78],[73,76,79],80,[81,82]),(5,[78,81,84],[79,82,85],86,[87,88])]:
  s=prs.slides[index];d={sh.shape_id:sh for sh in s.shapes}
  for sid in values:
   sh=d[sid];tx(d,sid,sh.left/Inches(1),2.18,sh.width/Inches(1),.63,36,bold=True)
  for sid in labels:
   sh=d[sid];tx(d,sid,sh.left/Inches(1),2.91,sh.width/Inches(1),.54,15,middle=True)
  tx(d,headline,.65,4.12,12.03,.44,24,INK,True)
  for j,sid in enumerate(bodies):tx(d,sid,.65+j*6.18,4.88,5.85,1.35,20,INK,False)

 # 7: tabular amounts right-aligned to a shared edge, three equal row centres.
 s=prs.slides[6];d={sh.shape_id:sh for sh in s.shapes}
 for j,base in enumerate([82,88,94]):
  y=2+j*1.43
  tx(d,base,.88,y+.16,3.12,.30,17,bold=True)
  tx(d,base+1,.88,y+.59,3.12,.43,22,bold=True)
  tx(d,base+2,4.31,y+.28,4.20,.68,18,middle=True)
  tx(d,base+3,9.11,y+.16,3.25,.28,13,align=PP_ALIGN.RIGHT)
  tx(d,base+4,9.11,y+.59,3.25,.43,25,bold=True,align=PP_ALIGN.RIGHT)

 # 8: same inner padding as other cards; decouple long heading/body baselines.
 s=prs.slides[7];d={sh.shape_id:sh for sh in s.shapes}
 box(d[147],.65,1.98,7.03,4.74)
 box(d[85],.83,2.16,6.67,1.76)
 tx(d,34,.83,4.02,6.67,.38,12,MUTED)
 for sid in range(86,136):
  if sid in d:d[sid].left+=Inches(.12)
 for sid in [86,88]:
  sh=d[sid];tx(d,sid,.83,sh.top/Inches(1),1.7,.30,12.5,INK,True)
 for sid in [87,89]:
  sh=d[sid];tx(d,sid,.83,sh.top/Inches(1),1.7,.27,10.5,MUTED)
 for sid in [132,133,134,135]:d[sid].top-=Inches(.12)
 for sid,y,h in [(148,2.05,1.70),(149,4.0,1.60),(150,5.72,1.06)]:box(d[sid],7.99,y,.045,h)
 tx(d,75,8.20,2.05,4.48,.38,18,INK,True)
 tx(d,76,8.20,2.60,4.48,1.16,15,MUTED)
 tx(d,79,8.20,4.00,4.48,.61,18,INK,True)
 tx(d,80,8.20,4.78,4.48,.77,15,MUTED)
 tx(d,83,8.20,5.72,4.48,.37,18,INK,True)
 tx(d,84,8.20,6.21,4.48,.48,15,MUTED)

 # 9: one semantic text column and consistent bullet/paragraph indentation.
 s=prs.slides[8];d={sh.shape_id:sh for sh in s.shapes}
 for j,(num,head,tag,body) in enumerate([(35,36,49,37),(40,41,52,42),(45,46,55,47)]):
  y=1.98+j*1.56
  tx(d,num,3.77,y+.17,.42,.39,19,GREEN,True)
  tx(d,head,4.31,y+.17,3.10,.65,19,INK,True)
  tx(d,tag,4.31,y+.99,3.13,.29,11.5,MUTED)
  tx(d,body,7.77,y+.17,4.65,1.07,13.5,INK);no_bullets(d[body])
  for p in d[body].text_frame.paragraphs:p.space_after=Pt(3)

 # 11: equal visual baselines in labels and values, matching row inner padding.
 s=prs.slides[10];d={sh.shape_id:sh for sh in s.shapes}
 for j,(label,value) in enumerate([(158,159),(161,162),(164,165),(167,168),(170,171),(173,174)]):
  y=1.98+j*.61
  tx(d,label,.88,y+.06,9.20,.42,20,MUTED,middle=True)
  tx(d,value,10.12,y+.06,2.30,.42,20,GREEN,True,PP_ALIGN.RIGHT,True)

 # 12: quick assumption tables have equal left-aligned labels and values.
 s=prs.slides[11];d={sh.shape_id:sh for sh in s.shapes}
 for sid in [23,24,25,26]:
  t=d[sid].table
  for i,row in enumerate(t.rows):
   row.height=Inches(.34)
   for c in row.cells:
    c.margin_left=c.margin_right=Inches(.14);c.margin_top=c.margin_bottom=Inches(.025);c.vertical_anchor=MSO_ANCHOR.MIDDLE
    for p in c.text_frame.paragraphs:
     p.alignment=PP_ALIGN.LEFT;p.space_after=Pt(0);p.line_spacing=1
     for f in [p.font,*[r.font for r in p.runs]]:f.size=Pt(10.5 if i==0 else 17);f.bold=i==1
 tx(d,19,.85,3.19,6.0,.25,14,INK,True)
 tx(d,20,7.05,3.19,5.42,.25,14,GREEN,True,PP_ALIGN.RIGHT)
 box(d[40],.65,3.11,12.03,2.64)
 tx(d,22,8.60,5.50,3.87,.20,10,MUTED,align=PP_ALIGN.RIGHT)

 # Supplement A: identical row pitch, padding and semantic section headings.
 s=prs.slides[12];d={sh.shape_id:sh for sh in s.shapes}
 for sid,x,panelid in [(9,.65,21),(10,6.83,22)]:
  box(d[panelid],x,1.98,5.85,4.65)
  d[sid].left=Inches(x+.13);d[sid].top=Inches(2.11)
  table(d[sid],[3.55,2.04],.258,11.3,groups=True)

 # Supplement B: align outer cards to page grid and equalize internal gutters.
 s=prs.slides[13];d={sh.shape_id:sh for sh in s.shapes}
 for sid,coords in [(32,(.65,1.98,5.02,4.69)),(33,(5.85,1.98,3.10,4.69)),(34,(9.13,1.98,3.55,4.69))]:box(d[sid],*coords)
 for sid,x,w in [(9,.83,4.66),(12,6.03,2.74),(15,9.31,3.19)]:tx(d,sid,x,2.14,w,.31,17,GREEN,True)
 d[10].left=Inches(.83);d[10].top=Inches(2.60);table(d[10],[3.41,1.25],.27,11.7)
 d[13].left=Inches(6.03);d[13].top=Inches(2.60);table(d[13],[.57,2.17],.27,11.7)
 d[16].left=Inches(9.31);d[16].top=Inches(2.60);table(d[16],[1.08,1.27,.84],.27,10.5)
 tx(d,11,.83,6.22,4.66,.37,10.4,MUTED)
 tx(d,14,6.03,6.00,2.74,.54,10.2,MUTED)
 tx(d,17,9.31,3.74,3.19,.21,9.0,MUTED)
 tx(d,18,9.31,4.05,3.19,.28,16,GREEN,True)
 d[19].left=Inches(9.31);d[19].top=Inches(4.42);table(d[19],[2.09,1.10],.25,10.4)
 tx(d,20,9.31,5.49,3.19,.28,15,GREEN,True)
 d[21].left=Inches(9.31);d[21].top=Inches(5.86);table(d[21],[2.18,1.01],.23,10.3)
 tx(d,22,.65,6.76,12.03,.20,9.2,MUTED)

 # 13: compare amounts on consistent row baselines and align section headers.
 s=prs.slides[14];d={sh.shape_id:sh for sh in s.shapes}
 tx(d,64,.92,2.19,3.68,.43,24,WHITE,True)
 tx(d,71,5.40,2.19,7.03,.43,24,INK,True)
 for j,(label,value) in enumerate([(73,74),(76,77),(79,80)]):
  y=2.94+j*.75
  tx(d,label,5.40,y+.09,5.18,.43,16,MUTED,middle=True)
  tx(d,value,10.70,y+.09,1.73,.43,18,GREEN,True,PP_ALIGN.RIGHT,True)
 tx(d,81,5.40,5.35,7.03,.74,20,GREEN,True)
 tx(d,70,.92,5.85,3.68,.46,11.5,WHITE)

 # 14: consistent milestone title baselines, body heights and phase-band padding.
 s=prs.slides[15];d={sh.shape_id:sh for sh in s.shapes}
 for sid in [35,36,37,38]:
  sh=d[sid];tx(d,sid,sh.left/Inches(1),sh.top/Inches(1)-.01,sh.width/Inches(1),.29,14 if sid in [35,37] else 12.5,middle=True)
 for j,(date,head,body) in enumerate([(40,42,43),(44,46,47),(48,50,51),(52,54,55),(56,58,59)]):
  x=.65+j*2.45
  tx(d,date,x,2.57,2.2,.24,14,GREEN,True)
  tx(d,head,x,3.08,2.2,.35,18,INK,True)
  tx(d,body,x,3.55,2.2,.88,12.5,MUTED)
 for j,(date,head,body) in enumerate([(60,62,63),(64,66,67),(68,70,71)]):
  x=.65+j*4.10
  tx(d,date,x,5.13,3.83,.25,13,GREEN,True)
  tx(d,head,x,5.49,3.83,.32,18,INK,True)
  tx(d,body,x,5.98,3.83,.50,13,MUTED)
 tx(d,73,.65,6.58,12.03,.25,10,MUTED)
 align_roadmap_quarters(prs)
 align_roadmap_phase_two(prs)
 correct_roadmap_pilot(prs)

 # 15: balance the unchanged thank-you wording without an orphaned short line.
 s=prs.slides[16];d={sh.shape_id:sh for sh in s.shapes}
 tx(d,6,7.88,2.55,4.80,1.82,30,INK,True)
 tx(d,7,7.88,5.49,4.80,.42,18,GREEN,True)

 # 16: source description and label glyphs share baselines, not mixed sizes.
 s=prs.slides[17];d={sh.shape_id:sh for sh in s.shapes}
 for j,(label,body) in enumerate([(83,84),(86,87),(89,90),(92,93)]):
  y=1.98+j*.84
  tx(d,label,.85,y+.10,4.05,.52,15,bold=True,middle=True)
  tx(d,body,5.04,y+.10,7.36,.52,15,middle=True)
 return prs
