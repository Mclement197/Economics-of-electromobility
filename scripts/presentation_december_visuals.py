"""Native layouts for changed content in the supplied 1 December 2026 PDF.

Run after the historical styling passes and content mapping, before ordering and
shared footer/title grid. Source slide numbers still refer to the original PPTX.
The original private PPTX and received PDF are never modified.
"""
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from presentation_modern_main import at, fill, text, rect, bg, ids, rgb, front

REMOVED_SOURCE_IDS = {
    4: [13],
    9: list(range(33, 73)) + [73, 74, 77, 78, 81, 82],
    10: [33, 34, 38, 39, 43, 44],
    11: [33, 41, 43, 44, 45, 46, 47, 48, 49, 50, 53],
    12: list(range(33, 75)) + [78, 82, 85, 88, 91, 94, 97],
}
# Source9 shape34 remains as the revised schema caption.
REMOVED_SOURCE_IDS[9].remove(34)

REVENUE_TRANSCRIPT = (
    'Vermieter — Infrastruktur & Mieteinnahmen. VoltoShare — Betreiber & Plattform. '
    'Bewohner — Laden & Nutzung. Abo / Monatliche Grundgebühr: Infrastruktur & Plattform, '
    'pro Wohnung. Zahlung Strombezug: Dynamischer Tarif + kleiner Aufschlag. '
    'Zusätzliche Mieteinnahmen: Wertschöpfung, (0/geringe Investition). '
    'Zugang zu Ladeinfrastruktur: Laden ohne eigene Wallbox, kein Kauf. '
    'Hardware & Software. Wartung & Support.'
)


def clean(slide, keep):
    """Replace outdated diagram objects; retain named native text objects."""
    for sh in list(slide.shapes):
        if sh.shape_id not in keep:
            sh.element.getparent().remove(sh.element)
    bg(slide, 'white')


def t(sh, x, y, w, h, size=18, bold=False, color='ink', align=PP_ALIGN.LEFT, center=False):
    text(sh, x, y, w, h, size, bold, color, align, center)
    front(sh)
    for p in sh.text_frame.paragraphs:
        p.space_before = p.space_after = Pt(0)
        p.line_spacing = 1.05
    return sh


def label(s, value, x, y, w, h, size=18, bold=False, color='ink', align=PP_ALIGN.LEFT, center=False):
    sh = s.shapes.add_textbox(*map(Inches, (x, y, w, h)))
    sh.text = value
    sh.name = 'December content — ' + value.split('\n')[0]
    return t(sh, x, y, w, h, size, bold, color, align, center)


def photo(s, path, x, y, w, h, description):
    sh = s.shapes.add_picture(str(path), *map(Inches, (x, y, w, h)))
    sh._element.nvPicPr.cNvPr.set('descr', description)
    return sh


def bay(s, x, y, occupied, charging=False):
    rect(s,x,y,.78,.74,'tint' if charging else 'paper')
    if charging:
        rect(s,x+.28,y-.21,.22,.16,'green' if occupied else 'muted')
    if occupied:
        car=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,*map(Inches,(x+.25,y+.10,.28,.34)))
        fill(car,'ink' if charging else 'muted')
        rect(s,x+.29,y+.14,.20,.065,'white')
    else:
        label(s,'Laden' if charging else 'Parken',x+.03,y+.16,.72,.23,11,False,'green' if charging else 'muted',PP_ALIGN.CENTER)
    label(s,'Besetzt' if occupied else 'Frei',x+.02,y+.48,.74,.20,10.5,True,'green' if charging else 'muted',PP_ALIGN.CENTER)


def apply(prs, kit):
    assets=kit.parent/'presentation-assets/december-2026'
    # Complete business-model taxonomy: selections are explicit in the new PDF.
    s=prs.slides[3]; d=ids(s)
    keep={2,3,4,14,15,17,18,19,20,21,22,23,25,26,27,28,29,30}
    clean(s,keep)
    rect(s,.65,1.60,12.03,1.03,'green')
    t(d[14],.89,1.79,11.55,.70,18.5,False,'white')
    rows=[(15,[(22,'Make'),(23,'Buy')],{1}),
          (17,[(25,'@ home'),(26,'@ work'),(27,'on the road')],{0}),
          (18,[(28,'instant'),(29,'smart unidirectional'),(30,'smart bidirectional')],{0}),
          (19,[(None,'Car'),(None,'Charging Point'),(None,'Home'),(None,'Grid')],{1}),
          (20,[(None,'Pay per use'),(None,'monthly\nsubscription'),(None,'Dynamic tariff'),(None,'other')],{0,1}),
          (21,[(None,'Privately owned'),(None,'Third-party owned')],{0})]
    for row,(category,options,selected) in enumerate(rows):
        y=2.88+row*.57
        rect(s,.65,y,3.20,.49,'tint')
        t(d[category],.79,y+.04,2.94,.41,15,True,'green',center=True)
        gap=.08; width=(8.64-gap*(len(options)-1))/len(options)
        for j,(sid,word) in enumerate(options):
            x=4.04+j*(width+gap); chosen=j in selected
            rect(s,x,y,width,.49,'green' if chosen else 'paper')
            sh=d[sid] if sid is not None else label(s,word,x,y,width,.49)
            t(sh,x+.05,y+.025,width-.10,.44,14,chosen,'white' if chosen else 'ink',PP_ALIGN.CENTER,True)

    # Physical component: new photo, five shared bays + five ordinary bays.
    s=prs.slides[8]; d=ids(s)
    clean(s,{2,30,31,32,34,75,76,79,80,83,84})
    photo(s,assets/'garage.jpg',.65,1.99,6.83,1.805,'Mitgelieferte Konzeptgrafik: geteilte Ladepunkte in einer Garage')
    t(d[34],.65,3.95,6.83,.52,14,True,'green')
    label(s,'Mit VoltoShare',.65,4.78,1.67,.28,13,True,'green')
    label(s,'5 Ladeplätze',.65,5.11,1.67,.25,11,False,'muted')
    label(s,'Ohne VoltoShare',.65,5.74,1.67,.28,13,True)
    label(s,'normale Parkplätze',.65,6.08,1.67,.25,10.5,False,'muted')
    for j,occupied in enumerate([False,True,True,True,False]):bay(s,2.57+j*.97,4.69,occupied,True)
    for j,occupied in enumerate([True,True,False,True,True]):bay(s,2.57+j*.97,5.67,occupied)
    rect(s,2.58,6.61,.10,.10,'green');label(s,'Wallbox lädt',2.75,6.57,1.75,.24,10.5,False,'muted')
    rect(s,4.76,6.61,.10,.10,'muted');label(s,'Wallbox frei',4.93,6.57,1.75,.24,10.5,False,'muted')
    for head,body,y,hh in [(75,76,2.03,1.18),(79,80,3.87,.97),(83,84,5.46,.81)]:
        t(d[head],7.99,y,4.69,.54,20,True,'green')
        t(d[body],7.99,y+.61,4.69,hh,16.5)
        if y<5:rect(s,7.99,y+hh+.72,4.69,.01,'line')

    # Platform: retain editable copy and restore the three newly supplied images.
    s=prs.slides[9]; d=ids(s)
    clean(s,{2,30,31,32,35,36,37,40,41,42,45,46,47})
    for j,(num,head,body,filename,tagline) in enumerate([
        (35,36,37,'resident.jpg','Ladeplatz statt eigener Wallbox'),
        (40,41,42,'manager.jpg','Ein Vertragspartner, volle Kontrolle'),
        (45,46,47,'operator.jpg','Alles aus einer Hand')]):
        x=.65+j*4.08; fg='ink'; accent='green'
        im=photo(s,assets/filename,x,2.02,3.87,1.26,'Mitgelieferte Konzeptgrafik: '+d[head].text)
        im.crop_top=im.crop_bottom=.086
        t(d[num],x,3.49,.42,.38,24,True,accent)
        t(d[head],x+.57,3.49,3.30,.65,20,True,fg)
        label(s,tagline,x,4.23,3.87,.45,14,False,'muted')
        t(d[body],x,4.86,3.87,1.88,15)
        for p in d[body].text_frame.paragraphs:p.space_after=Pt(7)
        if j<2:rect(s,x+3.995,3.49,.01,3.20,'line')

    # Supplied revenue infographic: original image with complete text transcript
    # in alt text and notes; promises and both payment blocks remain native text.
    s=prs.slides[10]; d=ids(s)
    keep={2,30,31,32,34,35,36,37,38,39,40,42,51,52,54}
    clean(s,keep)
    t(d[34],.65,2.02,4.18,.39,23,True)
    for head,body,y,h in [(35,36,2.69,1.07),(37,38,4.12,.91),(39,40,5.42,.91)]:
        t(d[head],.65,y,4.18,.31,17,True,'green')
        t(d[body],.65,y+.38,4.18,h,16)
    t(d[42],5.17,2.02,7.51,.39,23,True)
    photo(s,assets/'revenue-model.jpg',5.17,2.63,7.51,2.725,REVENUE_TRANSCRIPT)
    for sid,x in [(51,5.17),(52,9.03)]:
        t(d[sid],x,5.61,3.65,.91,15.5)
        p=d[sid].text_frame.paragraphs[0];p.font.bold=True;p.font.color.rgb=rgb('green');p.space_after=Pt(7)
        for r in p.runs:r.font.bold=True;r.font.color.rgb=rgb('green')
    t(d[54],5.17,6.61,7.51,.25,11.5,False,'muted')
    notes=s.notes_slide.notes_text_frame
    if REVENUE_TRANSCRIPT not in notes.text:notes.text=notes.text+'\n\n'+REVENUE_TRANSCRIPT

    # Papieri case: updated 270-unit building, six chargers and 70%/12% filters.
    s=prs.slides[11]; d=ids(s)
    keep={2,30,31,32,75,76,77,79,80,81,83,84,86,87,89,90,92,93,95,96,98,99,100}
    clean(s,keep)
    rect(s,.65,2.02,4.65,4.55,'tint')
    rect(s,.94,2.39,2.44,3.26,'dark')
    for row in range(6):
        for col in range(5):rect(s,1.13+col*.43,2.60+row*.47,.29,.29,'pale' if (row+col)%3 else 'white')
    rect(s,.83,5.65,2.69,.55,'line')
    for j in range(6):rect(s,.97+j*.40,5.78,.29,.36,'green' if j<3 else 'sage')
    t(d[75],.83,6.30,2.69,.24,10.5,False,'muted',PP_ALIGN.CENTER)
    t(d[76],3.55,2.46,1.65,.70,17,True,'green')
    label(s,'Davon\n70 %\nmit Parkplatz',3.65,3.45,1.45,.94,16,True,'green')
    label(s,'Davon\n12 %\nmit Elektroauto',3.65,4.58,1.45,.94,16,True,'green')
    t(d[77],3.55,5.73,1.65,.66,17,True,'green')
    t(d[79],5.84,2.05,6.84,.44,24,True)
    for j,(label_id,value_id) in enumerate([(80,81),(83,84),(86,87),(89,90),(92,93),(95,96),(98,99)]):
        y=2.82+j*.53
        t(d[label_id],5.84,y,4.73,.41,15)
        t(d[value_id],10.67,y,2.01,.41,20,True,'green',PP_ALIGN.RIGHT)
        if j<6:rect(s,5.84,y+.45,6.84,.008,'line')
    t(d[100],.65,6.72,12.03,.22,10.5,False,'muted')
    return prs
