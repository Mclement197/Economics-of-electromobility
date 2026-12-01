"""December 1 PDF content update on the established editable presentation design.

Template source indices remain stable; excluded pages are dropped by structure.
The received PDF is preserved privately. Team personalization remains in place.
"""
import json
from copy import deepcopy
from pathlib import Path
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from presentation_modern_main import at, text, panel, rect

CHANGES=json.loads(Path(__file__).with_name('presentation-content-2026-12-01.json').read_text())

def replace(shape,value):
    """Replace content while preserving the existing paragraph/run styling."""
    tf=shape.text_frame
    originals=[deepcopy(p._p) for p in tf.paragraphs]
    for p in list(tf._txBody):
        if p.tag.endswith('}p'):tf._txBody.remove(p)
    from pptx.text.text import _Paragraph
    for i,line in enumerate(value.split('\n')):
        node=deepcopy(originals[min(i,len(originals)-1)])
        paragraph=_Paragraph(node,tf)
        runs=list(paragraph.runs)
        prop=deepcopy(runs[0]._r.rPr) if runs and runs[0]._r.rPr is not None else None
        for item in list(node):
            if item.tag.rsplit('}',1)[-1] in ('r','br','fld'):node.remove(item)
        tf._txBody.append(node)
        run=paragraph.add_run();run.text=line
        if prop is not None:run._r.insert(0,prop)

def apply(prs,kit):
    for number,changes in CHANGES.items():
        d={s.shape_id:s for s in prs.slides[int(number)-1].shapes}
        for sid,value in changes.items():replace(d[int(sid)],value)
    s=prs.slides[5];d={x.shape_id:x for x in s.shapes}
    subtitle=s.shapes.add_textbox(Inches(.65),Inches(1.43),Inches(12.03),Inches(.30))
    subtitle._element.nvSpPr.cNvPr.set('id','32')
    subtitle.text='Der Kanton Zug ist der Schweiz voraus'
    text(subtitle,.65,1.43,12.03,.30,14,False,'muted')
    text(d[34],.65,1.98,7.1,.4,24,True)
    for j,(label,track,bar,value) in enumerate([(35,36,37,38),(39,40,41,42),(43,44,45,46)]):
        y=2.65+j*.88
        text(d[label],.65,y,4.7,.33,16,False)
        panel(d[track],.65,y+.47,6.53,.08,'tint')
        panel(d[bar],.65,y+.47,6.53*[5.5,12,23][j]/40,.08,'green')
        text(d[value],5.60,y,1.59,.40,24,True,'green',PP_ALIGN.RIGHT)
    label=s.shapes.add_textbox(Inches(.65),Inches(5.29),Inches(4.9),Inches(.53))
    label.text='Steckerfahrzeuge an Neuzulassungen 2025, Schweiz'
    text(label,.65,5.29,4.9,.53,16,False)
    value=s.shapes.add_textbox(Inches(5.60),Inches(5.29),Inches(1.59),Inches(.4));value.text='33.9 %'
    text(value,5.60,5.29,1.59,.40,24,True,'green',PP_ALIGN.RIGHT)
    rect(s,.65,5.96,6.53,.08,'tint');rect(s,.65,5.96,6.53*33.9/40,.08,'green')
    text(d[47],.65,6.30,7.1,.24,11,False,'muted')
    text(d[49],8.18,1.98,4.47,.88,53,True,'green')
    text(d[50],8.20,3.03,4.42,1.32,22,False)
    text(d[52],8.19,4.99,4.46,.55,36,True)
    text(d[53],8.20,5.66,4.42,.91,16,False,'muted')
