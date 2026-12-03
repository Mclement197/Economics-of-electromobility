"""Brand-led editorial recomposition; exact approved content remains editable.

Second design direction, requested 1 December 2026: warm-white/forest-green
VoltoShare layouts with meaningful per-slide composition, not a recolour pass.
"""
from pathlib import Path
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.xmlchemy import OxmlElement

PAPER='F8F5F0'; WHITE='FFFFFF'; INK='1E2023'; MUTED='58615C'; GREEN='28563B'; TINT='EAF0EB'; LINE='D9DFD9'; ACCENT='D6E5D6'

def box(sh,x,y,w,h):
    sh.left,sh.top,sh.width,sh.height=map(Inches,(x,y,w,h));return sh

def style(sh,size=18,color=INK,bold=False,align=PP_ALIGN.LEFT,wrap=True):
    if not sh.has_text_frame:return sh
    tf=sh.text_frame;tf.word_wrap=wrap;tf.vertical_anchor=MSO_ANCHOR.TOP
    tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
    for p in tf.paragraphs:
        p.alignment=align;p.space_before=Pt(0);p.space_after=Pt(4);p.line_spacing=1.07
        for f in [p.font,*[r.font for r in p.runs]]:
            f.name='Liberation Sans';f.size=Pt(size);f.color.rgb=RGBColor.from_string(color);f.bold=bold
        for e in p._p.xpath('./a:endParaRPr | ./a:fld/a:rPr'):
            e.set('sz',str(int(size*100)))
    return sh

def text(d,sid,x,y,w,h,size=18,color=INK,bold=False,align=PP_ALIGN.LEFT):
    return style(box(d[sid],x,y,w,h),size,color,bold,align)

def fill(sh,color=None):
    if hasattr(sh,'fill'):
        if color:sh.fill.solid();sh.fill.fore_color.rgb=RGBColor.from_string(color)
        else:sh.fill.background()
    if hasattr(sh,'line'):sh.line.fill.background()

def front(s,sh):
    s.shapes._spTree.remove(sh.element);s.shapes._spTree.append(sh.element)

def panel(s,x,y,w,h,color=WHITE,radius=False):
    sh=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,*map(Inches,(x,y,w,h)))
    sh.name='Brand layout surface';fill(sh,color)
    if radius:
        try:sh.adjustments[0]=.055
        except (AttributeError,IndexError):pass
    # All panels are below source objects, so data or diagrams cannot be obscured.
    s.shapes._spTree.remove(sh.element)
    base=next((item for item in s.shapes if item.name=='Brand canvas base'),None)
    index=list(s.shapes._spTree).index(base.element)+1 if base is not None else 2
    s.shapes._spTree.insert(index,sh.element)
    return sh

def rule(s,x,y,w,color=LINE):return panel(s,x,y,w,.012,color)

def chart_style(chart):
    sp=chart._chartSpace.find('{http://schemas.openxmlformats.org/drawingml/2006/chart}spPr')
    if sp is None:sp=OxmlElement('c:spPr');chart._chartSpace.append(sp)
    for old in list(sp):
        if old.tag.rsplit('}',1)[-1] in ('solidFill','noFill','gradFill'):sp.remove(old)
    sp.insert(0,OxmlElement('a:noFill'))
    for axis_name in ('category_axis','value_axis'):
        try:axis=getattr(chart,axis_name)
        except ValueError:continue
        axis.tick_labels.font.name='Liberation Sans';axis.tick_labels.font.color.rgb=RGBColor.from_string(MUTED)
        if axis.has_major_gridlines:
            axis.major_gridlines.format.line.color.rgb=RGBColor.from_string(LINE);axis.major_gridlines.format.line.width=Pt(.5)
    for plot in chart.plots:
        if plot.has_data_labels:plot.data_labels.font.color.rgb=RGBColor.from_string(INK)
        for idx,series in enumerate(plot.series):
            color=GREEN if idx==0 else '748178'
            series.format.fill.solid();series.format.fill.fore_color.rgb=RGBColor.from_string(color)
            series.format.line.color.rgb=RGBColor.from_string(color)
            for point in series.points:
                point.format.fill.solid();point.format.fill.fore_color.rgb=RGBColor.from_string(color);point.format.line.fill.background()

def tables(sh,size=None):
    table=sh.table
    for r,row in enumerate(table.rows):
        for cell in row.cells:
            cell.fill.solid();cell.fill.fore_color.rgb=RGBColor.from_string(GREEN if r==0 else WHITE if r%2 else TINT)
            for p in cell.text_frame.paragraphs:
                p.space_after=Pt(0)
                for f in [p.font,*[run.font for run in p.runs]]:
                    f.name='Liberation Sans';f.bold=r==0;f.color.rgb=RGBColor.from_string(WHITE if r==0 else INK)
                    if size:f.size=Pt(size)

def apply(prs,kit):
    # Original literal objects and image relationships are never removed.
    for page,s in enumerate(prs.slides,1):
        s.background.fill.solid();s.background.fill.fore_color.rgb=RGBColor.from_string(PAPER)
        s.element.set('showMasterSp','0')
        for sh in list(s.shapes):
            semantic=(page==8 and 90<=sh.shape_id<=134) or (page==11 and 102<=sh.shape_id<=139)
            if sh.has_chart:chart_style(sh.chart)
            elif sh.has_table:tables(sh)
            elif sh.shape_type!=13 and not semantic:
                fill(sh)
                if sh.has_text_frame and sh.text.strip():
                    for p in sh.text_frame.paragraphs:
                        for f in [p.font,*[r.font for r in p.runs]]:f.color.rgb=RGBColor.from_string(INK)
            if sh.name=='Presentation title':style(sh,35,INK,True,wrap=False)
            if sh.name=='Presentation subtitle':style(sh,14,MUTED)
        # Opaque native base masks inherited template artwork (Impress ignores
        # showMasterSp for some inherited layouts). Insert below every source object.
        base=panel(s,0,0,13.333333,7.5,PAPER);base.name='Brand canvas base'
        # Restrained reusable running furniture; all footer positions are fixed.
        cover=panel(s,0,6.96,13.333333,.54,PAPER);front(s,cover)
        front(s,rule(s,.65,6.99,12.03))
        for sh in list(s.shapes):
            if sh.has_text_frame and sh.text.strip() and sh.top>=Inches(6.95):
                style(sh,10,MUTED,False,PP_ALIGN.RIGHT if sh.name=='Presentation page number' else PP_ALIGN.LEFT,False)
                for p in sh.text_frame.paragraphs:p.space_after=Pt(0);p.line_spacing=1.0
                front(s,sh)
        logo=s.shapes.add_picture(str(kit/'02_Logos/voltoshare-logo-navigation.png'),Inches(10.15),Inches(7.01),width=Inches(1.55));logo.name='Brand footer logo'
        rule(s,.65,.29,.70,GREEN)

    # 01 — White editorial masthead, broad panoramic concept image.
    s=prs.slides[0];d={sh.shape_id:sh for sh in s.shapes}
    box(d[2],.65,2.30,12.03,4.25);d[2].crop_left=0;d[2].crop_right=0;d[2].crop_top=.08;d[2].crop_bottom=1-.08-(2752/1536)/(12.03/4.25)
    text(d,27,1.91,.65,5.50,.95,48,GREEN,True)
    text(d,32,7.55,.71,5.05,1.22,17,MUTED)
    # Preserve source symbol under an intentionally sized supplied lockup.
    panel(s,.65,.60,1.00,1.00,GREEN,True)
    box(d[34],.78,.74,.74,.71)
    rule(s,.65,1.99,12.03,GREEN)

    # 02 — Six spacious editorial agenda modules in a 3 × 2 rhythm.
    s=prs.slides[1];d={sh.shape_id:sh for sh in s.shapes}
    for j,(num,head,sub) in enumerate([(34,35,36),(39,40,41),(44,45,46),(49,50,51),(54,55,56),(59,60,61)]):
        x=.65+(j%3)*4.10;y=2.00+(j//3)*2.05
        panel(s,x,y,3.83,1.76,WHITE,True)
        text(d,num,x+.20,y+.19,.70,.48,25,GREEN,True)
        text(d,head,x+.20,y+.75,3.40,.42,23,INK,True)
        text(d,sub,x+.20,y+1.27,3.40,.36,15,MUTED)
    text(d,62,.65,6.38,9,.30,14,MUTED)

    # 03 — Portrait/name pairings in a 3 + 2 gallery rather than five columns.
    s=prs.slides[2];d={sh.shape_id:sh for sh in s.shapes}
    teams=[(36,38,39,[75,77]),(43,45,46,[7,78]),(50,52,53,[4,79]),(57,59,60,[76,80]),(64,66,67,[3,81])]
    for j,(name,label,legi,pics) in enumerate(teams):
        x=.65+j*4.10 if j<3 else 2.70+(j-3)*4.10;y=2.00 if j<3 else 4.35
        panel(s,x,y,3.83,2.02,WHITE,True)
        for sid in pics:box(d[sid],x+.15,y+.31,1.36,1.36)
        text(d,name,x+1.68,y+.23,1.97,.85,18,INK,True)
        text(d,label,x+1.68,y+1.22,1.97,.20,11,MUTED)
        text(d,legi,x+1.68,y+1.52,1.97,.24,14,GREEN,True)

    # 04 — Concise proposition banner and clearly grouped decision matrix.
    s=prs.slides[3];d={sh.shape_id:sh for sh in s.shapes}
    panel(s,.65,1.58,12.03,1.15,TINT,True)
    text(d,14,.88,1.73,11.55,.85,17,INK)
    rows=[(15,[22,23],[23]),(17,[25,26,27],[25]),(18,[28,29,30],[28]),(19,[45,47,49,51],[47]),(20,[54,56,58,60],[54,56]),(21,[63,65],[63])]
    for r,(label,choices,selected) in enumerate(rows):
        y=2.91+r*.59
        text(d,label,.65,y,3.07,.45,16,MUTED,True)
        count=len(choices);w=(8.52-.12*(count-1))/count
        for k,sid in enumerate(choices):
            x=4.16+k*(w+.12);sel=sid in selected
            panel(s,x,y-.04,w,.49,GREEN if sel else WHITE,True)
            text(d,sid,x+.08,y+.015,w-.16,.43,12.5 if sid==56 else 14,WHITE if sel else MUTED,sel,PP_ALIGN.CENTER)
            for p in d[sid].text_frame.paragraphs:p.space_after=Pt(0)

    # 05 — A dominant brand-green metric paired with a 3-column census strip.
    s=prs.slides[4];d={sh.shape_id:sh for sh in s.shapes}
    panel(s,.65,1.99,4.15,2.63,GREEN,True)
    text(d,40,.94,2.19,3.57,1.06,78,WHITE,True)
    text(d,41,.95,3.48,3.56,.88,18,WHITE)
    for j,(value,label) in enumerate([(34,35),(37,38),(43,44)]):
        x=5.14+j*2.55
        text(d,value,x,2.31,2.40,.68,31,GREEN,True)
        text(d,label,x,3.23,2.40,1.15,17,MUTED)
        rule(s,x,4.57,2.25)
    text(d,46,.65,4.97,12.03,.39,24,INK,True)
    text(d,47,.65,5.48,5.77,1.10,15,MUTED)
    text(d,48,6.91,5.48,5.77,1.10,15,MUTED)

    # 06 — Four metric tiles plus a typographic regional highlight.
    s=prs.slides[5];d={sh.shape_id:sh for sh in s.shapes}
    text(d,34,.65,1.98,7.1,.40,23,INK,True)
    for j,(label,val,value) in enumerate([(35,38,5.5),(39,42,12),(43,46,23),(64,65,33.9)]):
        x=.65+(j%2)*3.55;y=2.63+(j//2)*1.61
        panel(s,x,y,3.27,1.39,WHITE,True)
        text(d,label,x+.18,y+.13,2.91,.60,13.5,MUTED)
        text(d,val,x+.18,y+.90,2.91,.38,25,GREEN,True)
        rule(s,x+.18,y+1.31,2.91*value/33.9,GREEN)
    panel(s,8.13,1.99,4.55,2.71,TINT,True)
    text(d,49,8.40,2.24,4.0,.84,48,GREEN,True)
    text(d,50,8.40,3.30,4.0,1.06,20,INK)
    text(d,52,8.13,5.02,4.55,.48,28,GREEN,True)
    text(d,53,8.13,5.66,4.55,.91,17,MUTED)
    text(d,47,.65,6.28,7.10,.26,11,MUTED)

    # 07 — Three narrowing stages as horizontal bands, with an assumptions rail.
    s=prs.slides[6];d={sh.shape_id:sh for sh in s.shapes}
    sets=[(34,35,36,38,39),(42,43,44,46,47),(50,51,52,54,55)]
    for j,(head,value,detail,unit,money) in enumerate(sets):
        y=2.00+j*1.51;highlight=j==2
        panel(s,.65,y,9.19,1.33,GREEN if highlight else WHITE,True)
        c=WHITE if highlight else INK;mut=ACCENT if highlight else MUTED
        text(d,head,.85,y+.14,2.95,.28,14,c,True)
        text(d,value,.85,y+.52,2.95,.69,23,c,True)
        text(d,detail,4.07,y+.20,2.46,.97,15,mut)
        text(d,unit,7.00,y+.22,2.58,.26,12,mut)
        text(d,money,7.00,y+.70,2.58,.43,22,c,True)
    text(d,58,10.35,2.23,2.33,.35,18,GREEN,True)
    text(d,59,10.35,2.93,2.33,3.51,16,MUTED)

    # 08 — Architecture drawing on the left, a clear three-part service rail.
    s=prs.slides[7];d={sh.shape_id:sh for sh in s.shapes}
    panel(s,.47,1.87,7.20,4.98,WHITE,True)
    box(d[85],.65,2.00,6.83,1.80)
    text(d,34,.65,3.98,6.83,.43,14,MUTED)
    for head,body,y,body_y,body_h in [(75,76,2.05,2.56,1.25),(79,80,4.00,4.67,.75),(83,84,5.69,6.17,.59)]:
        panel(s,7.99,y,.055,body_y+body_h-y,GREEN)
        text(d,head,8.20,y,4.40,.57,18,INK,True)
        text(d,body,8.20,body_y,4.40,body_h,15.5,MUTED)
        for p in d[body].text_frame.paragraphs:p.space_after=Pt(0)

    # 09 — Three audience rows, with large visual anchors and readable lists.
    s=prs.slides[8];d={sh.shape_id:sh for sh in s.shapes}
    for j,(pic,num,head,tag,body) in enumerate([(48,35,36,49,37),(51,40,41,52,42),(54,45,46,55,47)]):
        y=1.98+j*1.56
        panel(s,.65,y,12.03,1.37,WHITE,True)
        box(d[pic],.85,y+.14,2.66,.87)
        text(d,num,3.77,y+.16,.42,.38,21,GREEN,True)
        text(d,head,4.31,y+.15,3.10,.65,19,INK,True)
        text(d,tag,3.77,y+.98,3.64,.30,12.5,MUTED)
        text(d,body,7.77,y+.14,4.65,1.13,14,INK)
        for p in d[body].text_frame.paragraphs:p.space_after=Pt(0)

    # 10 — User-authorized image-only composition (3 December 2026).
    # Template source 11 = displayed slide 10 = native PDF page 10.
    # Remove all surrounding copy, running furniture and panels, retaining the
    # original infographic bytes and its accessibility transcript in the notes.
    s=prs.slides[9];d={sh.shape_id:sh for sh in s.shapes}
    picture=d[55]
    for sh in list(s.shapes):
        if sh is not picture and sh.element is not picture.element:
            sh.element.getparent().remove(sh.element)
    base=panel(s,0,0,13.333333,7.5,PAPER);base.name='Brand canvas base'
    picture.crop_left=picture.crop_right=picture.crop_top=picture.crop_bottom=0
    width=12.03
    image_width,image_height=picture.image.size
    height=width*image_height/image_width
    box(picture,.65,(7.5-height)/2,width,height)
    front(s,picture)

    # 11 — Building illustration becomes a compact left-hand evidence card.
    s=prs.slides[10];d={sh.shape_id:sh for sh in s.shapes}
    panel(s,.65,1.98,4.65,4.59,WHITE,True)
    for sh in s.shapes:
        if 102<=sh.shape_id<=139:
            sh.left=Inches(.78+(sh.left/Inches(1)-.83)*.81);sh.width=int(sh.width*.81)
    text(d,75,.78,6.28,2.26,.23,11,MUTED)
    for sid,y,h in [(76,2.42,.75),(140,3.42,.96),(141,4.53,.96),(77,5.73,.74)]:
        text(d,sid,3.28,y,1.80,h,16 if sid in (140,141) else 19,GREEN,True,PP_ALIGN.CENTER)
        for p in d[sid].text_frame.paragraphs:p.space_after=Pt(0)
    text(d,79,5.84,2.03,6.84,.40,24,INK,True)
    for j,(label,value) in enumerate([(80,81),(83,84),(86,87),(89,90),(92,93),(95,96),(98,99)]):
        y=2.73+j*.54
        panel(s,5.65,y-.07,7.03,.51,WHITE if j%2==0 else TINT,True)
        text(d,label,5.84,y,4.70,.35,16,MUTED)
        text(d,value,10.67,y,2.01,.35,18,GREEN,True,PP_ALIGN.RIGHT)

    # 12 — Investment/economic hero strip, ledger and expansive cashflow plot.
    s=prs.slides[11];d={sh.shape_id:sh for sh in s.shapes}
    for j,(value,label) in enumerate([(34,35),(37,38),(40,41)]):
        x=.65+j*4.10;c=GREEN if j==1 else WHITE
        panel(s,x,1.98,3.83,1.20,c,True)
        text(d,value,x+.20,2.17,3.43,.56,32,WHITE if j==1 else GREEN,True)
        text(d,label,x+.20,2.83,3.43,.25,14,WHITE if j==1 else MUTED)
    panel(s,6.30,3.42,6.38,3.11,WHITE,True)
    text(d,56,6.55,3.61,5.90,.40,21,INK,True)
    box(d[57],6.43,4.12,6.12,2.15)
    text(d,58,6.55,6.31,5.90,.19,11,MUTED)
    for sid in [43,48]:style(d[sid],20,GREEN,True)
    for sid in [44,46,49,51,53]:
        style(d[sid],15,MUTED)
        for p in d[sid].text_frame.paragraphs:p.space_after=Pt(0)
    for sid in [45,47,50,52,54]:style(d[sid],15,INK,True,PP_ALIGN.RIGHT)

    # 13 — Same logical interactive geometry, new brand-green primary result.
    s=prs.slides[12];d={sh.shape_id:sh for sh in s.shapes}
    for j,(label,value) in enumerate([(11,12),(14,15),(17,18)]):
        x=.65+j*4.08
        panel(s,x,1.98,3.87,1.01,GREEN if j==1 else WHITE,True)
        text(d,label,x+.20,2.12,3.47,.22,13,WHITE if j==1 else MUTED)
        text(d,value,x+.20,2.40,3.47,.44,30,WHITE if j==1 else GREEN,True)
    panel(s,.65,3.11,12.03,2.50,WHITE,True)
    box(d[21],.70,3.48,11.95,1.98)
    style(d[19],14,INK,True);style(d[20],14,GREEN,True,PP_ALIGN.RIGHT)
    front(s,d[19]);front(s,d[20])

    # 14 — Two controlled ledger surfaces with stronger editable header rows.
    s=prs.slides[13];d={sh.shape_id:sh for sh in s.shapes}
    for sid,x in [(9,.65),(10,6.83)]:
        panel(s,x-.12,1.87,6.09,4.73,WHITE,True);tables(d[sid])

    # 15 — Data room: a dominant annual ledger and two supporting columns.
    s=prs.slides[14];d={sh.shape_id:sh for sh in s.shapes}
    panel(s,.49,1.84,5.27,4.97,WHITE,True)
    panel(s,5.80,1.84,3.16,4.97,WHITE,True)
    panel(s,9.03,1.84,3.78,4.97,TINT,True)
    for sid in [9,12,15,18,20]:style(d[sid],17,GREEN,True)
    for sid in [10,13,16,19,21]:tables(d[sid])

    # 16 — Large landlord return, contrasted with the sensitivity chart.
    s=prs.slides[15];d={sh.shape_id:sh for sh in s.shapes}
    panel(s,.65,1.99,4.22,3.30,GREEN,True)
    text(d,34,.94,2.20,3.65,.38,22,WHITE,True)
    for sid in [35,37]:style(d[sid],13.5,WHITE)
    for sid in [36,38]:style(d[sid],14,WHITE,True,PP_ALIGN.RIGHT)
    text(d,41,.94,4.11,3.65,.62,35,WHITE,True)
    text(d,40,.94,4.88,3.65,.24,13,ACCENT)
    panel(s,5.18,1.99,7.50,3.30,WHITE,True)
    text(d,46,5.44,2.20,6.98,.40,23,INK,True)
    box(d[47],5.31,2.88,7.25,2.00)
    text(d,48,5.44,5.07,6.98,.40,12,MUTED)
    text(d,43,.65,5.69,2.12,.39,23,GREEN,True)
    text(d,44,3.12,5.65,9.56,.94,15,MUTED)
    for p in d[44].text_frame.paragraphs:p.space_after=Pt(2)

    # 17 — Actual timeline with lightweight milestones and two phase bands.
    s=prs.slides[16];d={sh.shape_id:sh for sh in s.shapes}
    panel(s,.65,1.93,12.03,.46,GREEN,True)
    style(d[35],15,WHITE,True);style(d[36],13,WHITE)
    rule(s,.65,2.86,12.03,GREEN)
    for j,(date,head,body) in enumerate([(40,42,43),(44,46,47),(48,50,51),(52,54,55),(56,58,59)]):
        x=.65+j*2.45
        text(d,date,x,2.56,2.20,.22,14,GREEN,True)
        panel(s,x,2.81,.12,.12,GREEN,True)
        text(d,head,x,3.08,2.20,.35,19,INK,True)
        text(d,body,x,3.53,2.20,.96,13.5,MUTED)
        for p in d[body].text_frame.paragraphs:p.space_after=Pt(0)
    panel(s,.65,4.55,12.03,.46,TINT,True)
    style(d[37],14,GREEN,True);style(d[38],14,MUTED)
    for j,(date,head,body) in enumerate([(60,62,63),(64,66,67),(68,70,71)]):
        x=.65+j*4.10
        text(d,date,x,5.22,.95,.25,14,GREEN,True)
        text(d,head,x+1.10,5.18,2.73,.36,18,INK,True)
        text(d,body,x,5.82,3.83,.55,15,MUTED)
    text(d,73,.65,6.55,12.03,.36,11,MUTED)

    # 18 — Closing: asymmetric green field and oversized editorial Q&A.
    s=prs.slides[17];d={sh.shape_id:sh for sh in s.shapes}
    panel(s,0,0,7.28,6.96,GREEN)
    box(d[8],.72,.68,2.75,.62)
    text(d,5,.65,2.38,6.0,1.62,104,WHITE,True)
    text(d,6,8.10,2.55,4.46,1.82,35,INK,True)
    text(d,7,8.14,5.49,4.40,.42,18,GREEN,True)

    # 19 — Paired source ledgers; compact, systematic labels and body treatment.
    s=prs.slides[18];d={sh.shape_id:sh for sh in s.shapes}
    for col,pairs in enumerate([[(33,34),(35,36),(37,38),(39,40),(41,42),(43,44)],[(45,46),(47,48),(49,50),(51,52),(53,54),(55,56)]]):
        x=.65+col*6.18
        panel(s,x-.14,1.91,6.10,4.52,WHITE,True)
        for j,(head,body) in enumerate(pairs):
            y=2.05+j*.70
            text(d,head,x,y,1.70,.50,12,GREEN,True)
            text(d,body,x+1.84,y,3.99,.59,11,MUTED)
            if j<5:rule(s,x,y+.62,5.82)
    text(d,58,.65,6.57,12.03,.29,11,MUTED)
    return prs

if __name__=='__main__':
    import argparse
    from pptx import Presentation
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    root=Path(__file__).resolve().parents[1];prs=Presentation(a.source);apply(prs,root/'design/brand-kit');prs.save(a.out)
    print('Recomposed existing editable objects:',a.out)
