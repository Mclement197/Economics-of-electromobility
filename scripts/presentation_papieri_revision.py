"""Authorized Zug/Papieri content revision, 3 December 2026.

Run after the historical 19-page design pipeline, then remove obsolete case.
Slides 4 and 8–10 intentionally await the referenced PowerPoint/Robin material.
"""
import json, subprocess
from pathlib import Path
from pptx.util import Inches
from pptx.enum.text import PP_ALIGN
from presentation_design_refresh import style, panel, rule, INK, GREEN, MUTED, WHITE, TINT
from presentation_structure import LEGACY_PAGES, PAGES
ROOT=Path(__file__).resolve().parents[1]
SOURCES=[
 ('Zug: 11.9 % reine E-Autos', 'Bluewin / Energie Reporter · im bereitgestellten Rechner zitiert (April 2026).', 'https://www.bluewin.ch/de/news/wirtschaft/11-9-prozent-e-autos-in-zug-li.3194842'),
 ('Papieri: 270 Wohnungen', 'Cham Properties · Roland Regli, 25.11.2025 · erste Etappe.', 'https://cdn.zg.ch/dam/jcr:af1f3d00-c3f6-485e-b509-725d1b934bbc/20251125_Referat%20Roland%20Regli,%20Leiter%20Realisation%20Cham%20Properties.pdf'),
 ('Stromeinkauf: 21.15 Rp./kWh', 'WWZ · Tarif 2027, exkl. MwSt. · konstanter Modellpreis.', 'https://www.wwz.ch/-/media/privatpersonen/energie/strom/tarife/2027/mitteilung-zu-tarifnderung-im-jahr-2027.pdf'),
 ('Abrechnung Ladeinfrastruktur', 'SVIT · Branchenempfehlung 2024 zur Abrechnung.', 'https://www.svit.ch/sites/default/files/2024-05/svit_branchenempfehlung_abrechnung-ladeinfrastruktur_de_1.0_2405_0.pdf'),
]

def txt(s,value,x,y,w,h,size=18,color=INK,bold=False,align=PP_ALIGN.LEFT,url=None):
 sh=s.shapes.add_textbox(*map(Inches,(x,y,w,h)));sh.text=value;style(sh,size,color,bold,align)
 if url:
  for p in sh.text_frame.paragraphs:
   for r in p.runs:r.hyperlink.address=url
 return sh

def reset(s,title,subtitle):
 # Keep the deck's exact header/footer furniture, replace only authorized content.
 for sh in list(s.shapes):
  if sh.name=='Presentation title':sh.text=title;style(sh,35,INK,True,wrap=False)
  elif sh.name=='Presentation subtitle':sh.text=subtitle;style(sh,14,MUTED)
  elif sh.top>=Inches(1.75) and sh.top<Inches(6.95):sh.element.getparent().remove(sh.element)
 s.notes_slide.notes_text_frame.text=title+'\n'+subtitle

def sources(s,indices,extra=''):
 line='Quellen: '+' · '.join(f'[{i+1}] {SOURCES[i][0]}' for i in indices)
 if extra:line+=' · '+extra
 txt(s,line,.65,6.62,12.03,.29,10,MUTED)
 s.notes_slide.notes_text_frame.text+='\n'+ '\n'.join(f'[{i+1}] {SOURCES[i][0]}: {SOURCES[i][2]}' for i in indices)

def metric(s,x,value,label,green=False,w=3.83):
 panel(s,x,2.0,w,1.65,GREEN if green else WHITE,True)
 txt(s,value,x+.22,2.19,w-.44,.64,36,WHITE if green else GREEN,True)
 txt(s,label,x+.22,2.99,w-.44,.47,16,WHITE if green else MUTED)

def chf(n):return f'{n:,.0f}'.replace(',','’')

def apply(prs,kit):
 by_source={p['sourceNumber']:s for p,s in zip(LEGACY_PAGES,prs.slides) if p['sourceNumber']}
 s=by_source[5];reset(s,'Markt: Testgebiet Zug','Warum Zug? Hohe E-Auto-Dichte und ein konkreter Pilotfall in Cham')
 metric(s,.65,'11.9 %','Reine E-Autos im Fahrzeugbestand\nHöchster Anteil der Schweiz [1]',True,4.15)
 metric(s,5.14,'270','Wohnungen in der ersten\nPapieri-Etappe [2]',w=3.60)
 metric(s,9.08,'Cham','Pilotfall im Kanton Zug',w=3.60)
 txt(s,'Vom regionalen Bedarf zum konkreten Standort',.65,4.12,12,.42,25,INK,True)
 txt(s,'Zug führt beim Anteil reiner Elektroautos. Das spricht für einen frühen Test gemeinschaftlicher Ladeinfrastruktur in Wohnanlagen.',.65,4.91,5.65,1.15,21)
 txt(s,'Papieri macht den Test greifbar: 270 Wohnungen als Case-Basis. Parkplatzanteil und Nutzung werden vor Ort validiert; kein zugesagter Kundenauftrag.',6.88,4.91,5.80,1.22,20)
 sources(s,[0,1])

 s=by_source[6];reset(s,'Zug → Papieri: Vom Bedarf zum Ladezugang','Regionaler E-Auto-Anteil als Näherung; Standortwerte bleiben zu validieren')
 metric(s,.65,'270 × 70 %','189 Haushalte mit Parkplatz\n70 %: Teamannahme')
 metric(s,4.75,'× 12 %','22.68 erwartete E-Auto-Haushalte\n12 %: gerundet aus Zug 11.9 %')
 metric(s,8.85,'24 → 6','Planfall: 24 Haushalte\n6 geteilte Ladepunkte à 4 Nutzer',True)
 txt(s,'Die Kapazität wird auf eine volle Vierergruppe gerundet',.65,4.15,12.03,.48,25,INK,True)
 txt(s,'≈ 23 erwartete Haushalte → 24 Planplätze. Die sechs Wallboxen sind eine Planungsannahme, kein Nachweis der tatsächlichen Auslastung.',.65,4.91,5.73,1.22,20)
 txt(s,'Vor dem Pilot: Nachfrage, Anschlussleistung und Nutzungszeiten in Papieri prüfen. Reservierung und Lastmanagement koordinieren den geteilten Zugang.',6.89,4.91,5.79,1.22,20)
 sources(s,[0,1],'70 % Parkplatzanteil und 4 : 1: Teamannahmen')

 s=by_source[7];reset(s,'Markt: Pilot und Skalierung im Kanton Zug','Bottom-up-Planung aus Papieri statt Abo-Umsatz über alle Wohnungen')
 for j,(head,value,detail,money) in enumerate([
  ('Pilot Papieri','24 Haushalte','6 Wallboxen · nur Haushalte mit Ladezugang','CHF 15’840'),
  ('Skalierung in Zug','3 Anlagen','72 Haushalte · 18 Wallboxen · Teamannahme','CHF 47’520'),
  ('Illustratives Ausbauziel','6 Anlagen','144 Haushalte · 36 Wallboxen · Teamannahme','CHF 95’040')]):
  y=2+j*1.43;dark=j==0
  panel(s,.65,y,12.03,1.23,GREEN if dark else WHITE,True)
  c=WHITE if dark else INK;m=WHITE if dark else MUTED
  txt(s,head,.88,y+.14,3.12,.31,17,c,True)
  txt(s,value,.88,y+.59,3.12,.44,22,c,True)
  txt(s,detail,4.31,y+.32,4.20,.65,18,m)
  txt(s,'Abo-Umsatz / Jahr',9.11,y+.15,3.25,.26,13,m)
  txt(s,money,9.11,y+.58,3.25,.45,25,c,True)
 sources(s,[1],'Haushalte mit Zugang × CHF 55 × 12; keine Marktstatistik oder Gewinnprognose')
 s.notes_slide.notes_text_frame.text+='\n3 / 6 Standorte sind illustrative Teamziele, keine gesicherten Kunden. Keine Stromumsätze in den angegebenen Abo-Umsätzen.'

 s=by_source[12];reset(s,'Annahmen: Case Papieri, Cham','270 Wohnungen · 70 % mit Parkplatz · 12 % mit E-Auto · Planfall für sechs Ladepunkte')
 rows=[('Haushalte im Komplex mit E-Auto¹','≈ 24'),('Geteilte Ladepunkte (4 : 1)','6'),('E-Autos im Planfall','24'),('Strombedarf pro E-Auto und Jahr²','2’600 kWh'),('Abo pro Wohnung mit Ladezugang / Monat','CHF 55'),('Installationskosten pro Wallbox³','CHF 1’950')]
 for j,(label,value) in enumerate(rows):
  y=1.98+j*.61;panel(s,.65,y,12.03,.54,WHITE if j%2==0 else TINT,True)
  txt(s,label,.88,y+.10,9.20,.35,20,MUTED)
  txt(s,value,10.12,y+.08,2.30,.39,22,GREEN,True,PP_ALIGN.RIGHT)
 txt(s,'¹ 270 × 0.7 × 0.12 = 22.68 (≈ 23); Planfall auf 24 aufgerundet, passend zu 6 × 4.\n² 13’000 km × 20 / 100 = 2’600 kWh; Basisfall: 100 % über VoltoShare geladen.\n³ Teamannahme: inklusive Hardware und einmaliger Kabelinstallation, ohne Förderung.',.65,5.84,12.03,.72,12,MUTED)
 sources(s,[0,1],'Parkplatzanteil, Fahrleistung, Verbrauch, Abo und Kosten: Teamannahmen')

 # Derive beneficiaries from the same live model; never maintain parallel totals.
 model=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import {calculateFinance} from './website-src/finance-model.mjs';console.log(JSON.stringify(calculateFinance({preset:'cham'})));"],cwd=ROOT,text=True))
 p=model['state']['values'];evs=model['evs'];energy=model['energyPerUser'];sell=(p['buyPrice']+p['markup'])/100
 rent=p['rent']*evs*12;subscription=model['subscription'];annual_energy=energy*sell;external=energy*p['publicPrice']/100;total=annual_energy+p['rent']*12
 s=by_source[15];reset(s,'Case Papieri: Wer profitiert?','Nur Haushalte mit Ladezugang zahlen Mehrmiete · transparenter Vergleich der Gesamtkosten')
 panel(s,.65,1.98,4.22,4.42,GREEN,True)
 txt(s,'Vermieter / Jahr',.92,2.19,3.68,.43,24,WHITE,True)
 for y,label,value in [(3.0,f'Mehrmiete: {evs} × CHF {p["rent"]:g} × 12',rent),(3.86,f'Abo: {evs} × CHF {p["subscription"]:g} × 12',-subscription)]:
  txt(s,label,.92,y,3.68,.30,15,WHITE)
  txt(s,('– ' if value<0 else '+ ')+'CHF '+chf(abs(value)),.92,y+.35,3.68,.46,26,WHITE,True)
 txt(s,'Netto: CHF '+chf(rent-subscription),.92,5.10,3.68,.54,29,WHITE,True)
 txt(s,'Vor weiteren Vermieterkosten;\nkein Installations- oder Abrechnungsbetrieb.',.92,5.87,3.68,.42,12,WHITE)
 txt(s,'Bewohner: Preisvergleich pro Jahr',5.22,2.17,7.46,.43,25,INK,True)
 for j,(label,value) in enumerate([(f'VoltoShare-Strom: {energy:,.0f} kWh × {sell*100:.2f} Rp.'.replace(',','’'),annual_energy),(f'Externes Laden: {p["publicPrice"]:g} Rp./kWh (Annahme)',external),(f'VoltoShare inkl. CHF {p["rent"]:g}/Monat Ladezugang',total)]):
  y=2.94+j*.75;panel(s,5.18,y,7.50,.61,TINT if j==2 else WHITE,True)
  txt(s,label,5.40,y+.13,5.24,.37,16,MUTED)
  txt(s,'CHF '+chf(value),10.70,y+.12,1.73,.38,19,GREEN,True,PP_ALIGN.RIGHT)
 txt(s,f'Nur Energie: CHF {chf(external-annual_energy)} günstiger.\nMit Ladezugang: CHF {chf(total-external)} teurer als extern.',5.40,5.35,7.0,.68,21,GREEN,True)
 sources(s,[2],'Rechnerbasis exkl. MwSt.; 50 Rp. extern und CHF 60 Mehrmiete: Teamannahmen')
 s.notes_slide.notes_text_frame.text+='\nVergleich gleicher Energiemengen, ohne Zeit-/Fahrtkosten. Keine garantierte Ersparnis. Die 50 Rp./kWh sind kein recherchiertes lokales Tarifangebot.'

 s=by_source[17];reset(s,'Anhang: Quellen und Annahmen','Zug / Papieri · Quellen aus dem bereitgestellten HTML-Rechner; keine neuen Tarifangebote')
 for j,(head,body,url) in enumerate(SOURCES):
  y=1.98+j*.84;panel(s,.65,y,12.03,.74,WHITE,True)
  txt(s,f'[{j+1}] '+head,.85,y+.12,4.05,.50,17,GREEN,True,url=url)
  txt(s,body,5.04,y+.13,7.36,.48,15,MUTED,url=url)
 txt(s,'Teamannahmen — keine statistischen Werte',.65,5.53,12.03,.36,21,GREEN,True)
 txt(s,'70 % Parkplatzanteil · 12 % E-Autos (Zug gerundet) · 24 Planhaushalte / 6 Wallboxen · 13’000 km/Jahr · 20 kWh/100 km · 100 % Heimladen · CHF 55 Abo / CHF 60 Mehrmiete nur für Ladezugang · CHF 1’950 pro Wallbox all-in · 50 Rp./kWh extern. Betriebskosten und Laufzeit: Annahmen des Rechners.',.65,6.00,12.03,.65,14,MUTED)
 s.notes_slide.notes_text_frame.text+='\n'+'\n'.join(f'[{i+1}] {head}\n{url}' for i,(head,body,url) in enumerate(SOURCES))

 # Delete former website slide 12, not the new Papieri calculation.
 ids=list(prs.slides._sldIdLst);old=ids[11];prs.part.drop_rel(old.rId);prs.slides._sldIdLst.remove(old)
 for page,slide in zip(PAGES,prs.slides):
  for sh in slide.shapes:
   if sh.name=='Presentation page number' and page['number'] is not None and sh.text != str(page['number']):sh.text=str(page['number']);style(sh,10,MUTED,False,PP_ALIGN.RIGHT,False)
 return prs
