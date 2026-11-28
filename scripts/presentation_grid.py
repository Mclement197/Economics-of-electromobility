"""Final shared slide grid, applied after every individual design pass."""
from pathlib import Path
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor


def standardize(prs, pages, kit):
    def color(value): return RGBColor.from_string(value)
    def box(shape, x, y, w, h):
        shape.left,shape.top,shape.width,shape.height=map(Inches,(x,y,w,h))
    def typography(shape, size, foreground, bold=False, alignment=PP_ALIGN.LEFT):
        tf=shape.text_frame;tf.word_wrap=False;tf.vertical_anchor=MSO_ANCHOR.TOP
        tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
        for p in tf.paragraphs:
            p.alignment=alignment;p.line_spacing=1.0;p.space_before=p.space_after=Pt(0)
            for font in [p.font,*[r.font for r in p.runs]]:
                font.name='Liberation Sans';font.size=Pt(size);font.bold=bold;font.color.rgb=color(foreground)
    def rectangle(slide, name, x, y, w, h, foreground):
        sh=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,*map(Inches,(x,y,w,h)))
        sh.name=name;sh.fill.solid();sh.fill.fore_color.rgb=color(foreground);sh.line.fill.background()
        return sh
    def front(slide,shape):
        slide.shapes._spTree.remove(shape.element);slide.shapes._spTree.append(shape.element)

    for slide,page in zip(prs.slides,pages):
        source=page['sourceNumber'];dark=source in (1,16)
        fg='FFFFFF' if dark else '58615C'
        texts=[sh for sh in slide.shapes if sh.has_text_frame and sh.text.strip()]
        numbers=[sh for sh in texts if sh.top>=Inches(6.9) and sh.text.strip().isdigit()]
        labels=[sh for sh in texts if sh.top>=Inches(6.95) and not sh.text.strip().isdigit()]
        # The white/green band covers obsolete master rules and inconsistent old
        # footer graphics; source objects remain intact underneath it.
        rectangle(slide,'Presentation footer background',0,6.96,13.333333,.54,'28563B' if dark else 'FFFFFF')
        rectangle(slide,'Presentation footer rule',.65,6.99,12.03,.009,'748178' if dark else 'D9DFD9')
        for sh in labels:
            box(sh,.65,7.05,8.8,.20);typography(sh,10,fg);front(slide,sh)
        if page['number'] is not None:
            if numbers: number=numbers[0]
            else:
                number=slide.shapes.add_textbox(Inches(12.13),Inches(7.05),Inches(.55),Inches(.20))
                number.text=str(page['number'])
            number.name='Presentation page number'
            box(number,12.13,7.05,.55,.20);typography(number,10,fg,alignment=PP_ALIGN.RIGHT);front(slide,number)
        else:
            assert not numbers,'Finance supplements must remain unnumbered'
        logo=slide.shapes.add_picture(str(kit.parent/'presentation-assets/footer-logo-navigation-white.png' if dark else kit/'02_Logos/voltoshare-logo-navigation.png'),Inches(10.15),Inches(7.01),width=Inches(1.55))
        logo.name='Presentation footer logo'
        if dark: continue  # Cover and Q&A retain their intentional display titles.
        if source is not None:
            title=next(sh for sh in slide.shapes if sh.shape_id==2)
            subtitle=next((sh for sh in slide.shapes if sh.shape_id==32 and sh.has_text_frame and sh.text.strip()),None) if source!=2 else None
        else:
            title=next(sh for sh in texts if sh.top<Inches(1.0))
            subtitle=next((sh for sh in texts if Inches(1.0)<sh.top<Inches(1.8)),None)
        title.name='Presentation title'
        box(title,.65,.55,12.03,.82);typography(title,35,'FFFFFF' if source in (2,5) else '1E2023',True)
        if subtitle is not None:
            subtitle.name='Presentation subtitle'
            box(subtitle,.65,1.43,12.03,.30);typography(subtitle,14,'D6E5D6' if source==5 else '58615C')
        # Remove visibility of preceding cosmetic accent rules only, not content.
        for sh in slide.shapes:
            if sh.shape_type==MSO_SHAPE.RECTANGLE and sh.top<Inches(.5) and sh.height<Inches(.08) and not(sh.has_text_frame and sh.text.strip()):
                sh.fill.background();sh.line.fill.background()
        rectangle(slide,'Presentation title rule',.65,.28,.70,.025,'D6E5D6' if source in (2,5) else '28563B')
