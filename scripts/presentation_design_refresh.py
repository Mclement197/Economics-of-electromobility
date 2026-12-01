"""Cosmetic-only presentation-design pass; no content/notes/data mutations.

Requested 2026-12-01: aaronvanston/skills-presentations presentation-design.
Dark-first, scale-led hierarchy adapted to the supplied VoltoShare identity.
Runs last on the existing editable objects, after the canonical content/grid.
"""
from pathlib import Path
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.xmlchemy import OxmlElement

BG='23262B'; PANEL='30363A'; WHITE='FFFFFF'; MUTED='BDC6C0'; ACCENT='C1E3CC'; LINE='505B55'; GREEN='28563B'

def box(sh,x,y,w,h):
    sh.left,sh.top,sh.width,sh.height=map(Inches,(x,y,w,h))

def style(sh,size=None,color=None,bold=None,align=None):
    if not sh.has_text_frame:return
    for p in sh.text_frame.paragraphs:
        if align is not None:p.alignment=align
        for f in [p.font,*[r.font for r in p.runs]]:
            if size is not None:f.size=Pt(size)
            if color:f.color.rgb=RGBColor.from_string(color)
            if bold is not None:f.bold=bold
    # Literal paragraphs/runs are never replaced or split.

def rect(s,x,y,w,h,color=BG,name='Design surface'):
    sh=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,*map(Inches,(x,y,w,h)))
    sh.name=name;sh.fill.solid();sh.fill.fore_color.rgb=RGBColor.from_string(color);sh.line.fill.background()
    return sh

def front(s,sh):
    s.shapes._spTree.remove(sh.element);s.shapes._spTree.append(sh.element)

def walk(shapes):
    for s in shapes:
        yield s
        if s.shape_type==6:yield from walk(s.shapes)

def recolor(root):
    for el in root.xpath('.//a:srgbClr'):
        old=el.get('val','').upper()
        is_text=any(n.tag.rsplit('}',1)[-1] in ('rPr','defRPr','endParaRPr') for n in el.iterancestors())
        if is_text:
            mapping={'1E2023':WHITE,'23262B':WHITE,'000000':WHITE,'28563B':ACCENT,'58615C':MUTED,'748178':MUTED,'D6E5D6':ACCENT,'1959A6':ACCENT}
        else:
            mapping={'FFFFFF':BG,'F8F5F0':BG,'EAF0EB':PANEL,'D9DFD9':LINE,'D6E5D6':'698775','748178':'698775','58615C':'788C80','1E2023':'151A18','000000':'151A18'}
        el.set('val',mapping.get(old,old))

def dark_chart(chart):
    recolor(chart._chartSpace)
    # Explicit background and axis styling avoids the Office theme's default
    # black labels/white chart fill on a dark slide; all series/data stay native.
    sp=chart._chartSpace.find('{http://schemas.openxmlformats.org/drawingml/2006/chart}spPr')
    if sp is None:
        sp=OxmlElement('c:spPr');chart._chartSpace.append(sp)
    for old in list(sp):
        if old.tag.rsplit('}',1)[-1] in ('solidFill','noFill','gradFill'):sp.remove(old)
    solid=OxmlElement('a:solidFill');c=OxmlElement('a:srgbClr');c.set('val',BG);solid.append(c);sp.insert(0,solid)
    for axis_name in ('category_axis','value_axis'):
        try:axis=getattr(chart,axis_name)
        except ValueError:continue
        axis.tick_labels.font.color.rgb=RGBColor.from_string(MUTED)
        axis.tick_labels.font.name='Liberation Sans'
        if axis.has_major_gridlines:
            axis.major_gridlines.format.line.color.rgb=RGBColor.from_string(LINE)
            axis.major_gridlines.format.line.width=Pt(.5)
    for plot in chart.plots:
        if plot.has_data_labels:
            plot.data_labels.font.color.rgb=RGBColor.from_string(WHITE)
        for idx,series in enumerate(plot.series):
            c=ACCENT if idx==0 else '829B8D'
            series.format.fill.solid();series.format.fill.fore_color.rgb=RGBColor.from_string(c)
            series.format.line.color.rgb=RGBColor.from_string(c)
            for point in series.points:
                point.format.fill.solid();point.format.fill.fore_color.rgb=RGBColor.from_string(c)
                point.format.line.fill.background()


def apply(prs,kit):
    for page,s in enumerate(prs.slides,1):
        s.background.fill.solid();s.background.fill.fore_color.rgb=RGBColor.from_string(BG)
        s.element.set('showMasterSp','0')
        for sh in walk(s.shapes):
            recolor(sh.element)
            if sh.has_chart:dark_chart(sh.chart)
            if sh.has_text_frame:
                # Relax large headers without reducing any body copy.
                if sh.name=='Presentation title':style(sh,35,WHITE,False)
                elif sh.name=='Presentation subtitle':style(sh,14,MUTED,False)
                else:
                    for p in sh.text_frame.paragraphs:
                        for f in [p.font,*[r.font for r in p.runs]]:
                            if f.size and f.size.pt>=24:f.bold=False
        # Hide obsolete layered bottom decoration and green-on-dark logos,
        # keeping every original source picture in the editable package.
        rect(s,0,6.96,13.333333,.54,BG,'Design footer surface')
        rect(s,.65,6.99,12.03,.009,LINE,'Design footer rule')
        for sh in list(s.shapes):
            if sh.has_text_frame and sh.text.strip() and sh.top>=Inches(6.95):
                style(sh,10,MUTED,False);front(s,sh)
        logo=s.shapes.add_picture(str(kit.parent/'presentation-assets/footer-logo-navigation-white.png'),Inches(10.15),Inches(7.01),width=Inches(1.55))
        logo.name='Design footer logo — white'
        # Thin section-progress element: geometry, not new content.
        rect(s,.65,7.43,12.03*page/19,.025,ACCENT,'Design progress')
        for sh in s.shapes:
            if sh.name=='Presentation title rule':
                sh.fill.solid();sh.fill.fore_color.rgb=RGBColor.from_string(ACCENT)

    # Cover: a full-height photo/statement split, no new headline or imagery.
    s=prs.slides[0];d={x.shape_id:x for x in s.shapes}
    box(d[2],6.60,0,6.7333,6.96)
    d[2].crop_left=.40;d[2].crop_right=.05;d[2].crop_top=0;d[2].crop_bottom=0
    for sid in (33,35,36,37):d[sid].fill.background();d[sid].line.fill.background()
    rect(s,0,0,6.60,6.96,BG)
    box(d[34],.68,.61,.69,.67);front(s,d[34])
    box(d[27],.65,2.15,5.8,1.15);style(d[27],58,WHITE,False);front(s,d[27])
    box(d[32],.72,4.53,5.10,1.33);style(d[32],19,MUTED,False);front(s,d[32])
    rect(s,.72,3.65,1.10,.04,ACCENT)

    # Agenda: retain the split and source wording; amplify its hierarchy.
    s=prs.slides[1];d={x.shape_id:x for x in s.shapes}
    box(d[2],.65,1.0,3.2,1.0);style(d[2],46,WHITE,False)
    for j,(num,head,sub) in enumerate([(34,35,36),(39,40,41),(44,45,46),(49,50,51),(54,55,56),(59,60,61)]):
        style(d[num],26,ACCENT,False);style(d[head],27,WHITE,False);style(d[sub],15,MUTED,False)
    style(d[62],16,MUTED,False);box(d[62],.68,5.70,2.9,.95)

    # Team: aligned existing portraits and calm, regular-weight names.
    s=prs.slides[2];d={x.shape_id:x for x in s.shapes}
    for sh in s.shapes:
        if sh.shape_type==13 and sh.top<Inches(5) and sh.width<Inches(2.4):
            sh.top=Inches(2.30)
        if sh.shape_id in (36,43,50,57,64):style(sh,21,WHITE,False);sh.top=Inches(4.77)
        if sh.shape_id in (39,46,53,60,67):style(sh,13,MUTED,False)

    # Zug hero: a dominant statistic, supporting numbers aligned in a ledger.
    s=prs.slides[4];d={x.shape_id:x for x in s.shapes}
    style(d[40],91,WHITE,False);box(d[40],.65,2.02,4.8,1.42)
    style(d[41],22,MUTED,False)
    for sid in (34,37,43):style(d[sid],33,WHITE,False)
    for sid in (35,38,44):style(d[sid],16,MUTED,False)
    for sid in (47,48):style(d[sid],14,WHITE,False)
    # Normalize supporting emphasis on the dark-slide canvas.
    style(d[46],20,ACCENT,False)

    # EV data: proportional bars emphasize the existing four percentages.
    s=prs.slides[5];d={x.shape_id:x for x in s.shapes}
    for sid in (36,37,40,41,44,45,66,67):
        d[sid].fill.background();d[sid].line.fill.background()
    for j,(sid,value) in enumerate([(38,5.5),(42,12),(46,23),(65,33.9)]):
        style(d[sid],27,ACCENT,False)
        bar_y=3.16+j*.88+(.26 if j==3 else 0)
        rect(s,.65,bar_y,6.54,.025,LINE)
        rect(s,.65,bar_y,6.54*value/33.9,.025,ACCENT)
    style(d[49],55,ACCENT,False);box(d[49],8.18,1.98,4.47,.95)
    style(d[52],30,WHITE,False)

    # Market funnel: stacked typographic emphasis, no cards around everything.
    s=prs.slides[6];d={x.shape_id:x for x in s.shapes}
    for sid in (35,43,51):style(d[sid],26,WHITE,False);d[sid].height=Inches(1.18)
    for sid in (39,47,55):style(d[sid],24,ACCENT,False)
    for sid in (34,42,50,58):style(d[sid],17,ACCENT,False)

    # Technical diagram: preserve occupied/available labels with visible cars.
    s=prs.slides[7]
    for sh in s.shapes:
        if not(sh.has_text_frame and sh.text.strip()) and sh.shape_type!=13:
            if sh.left>Inches(7.9) and Inches(2)<sh.top<Inches(6.8) and sh.height<Inches(.02):
                sh.fill.background();sh.line.fill.background()
            if abs(sh.width-Inches(.28))<100 and abs(sh.height-Inches(.34))<100:
                sh.fill.solid();sh.fill.fore_color.rgb=RGBColor.from_string('829B8D')

    # Financial hero metrics get breathing room and scale, not bold weight.
    s=prs.slides[11];d={x.shape_id:x for x in s.shapes}
    for sid in (34,37,40):style(d[sid],33,WHITE,False)
    s=prs.slides[12];d={x.shape_id:x for x in s.shapes}
    for sid in (12,15,18):style(d[sid],31,WHITE,False)
    box(d[21],.70,3.48,11.95,1.98)
    front(s,d[19]);front(s,d[20])

    # Q&A: one very large statement, anchored supporting line and branding.
    s=prs.slides[17];d={x.shape_id:x for x in s.shapes}
    d[2].fill.solid();d[2].fill.fore_color.rgb=RGBColor.from_string(BG)
    box(d[5],.65,2.05,9,1.9);style(d[5],110,WHITE,False)
    box(d[6],.72,4.62,11.2,.65);style(d[6],28,MUTED,False)
    box(d[7],.74,5.68,10.95,.38);style(d[7],16,ACCENT,False)
    return prs

if __name__=='__main__':
    import argparse
    from pptx import Presentation
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    prs=Presentation(a.source);apply(prs,root/'design/brand-kit');prs.save(a.out)
    print('Restyled existing editable objects:',a.out)
