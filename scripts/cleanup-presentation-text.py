#!/usr/bin/env python3
"""Apply Dec 7 authorized text removals to the latest verified deck, not old design passes.
Displayed/source/PDF mapping: 5/5/5, 7/7/7, 12/finance/12,
13/15/15, 14/8/16, 16/17/18. Preserve all non-target ZIP payloads.
"""
import argparse,re,zipfile
from xml.sax.saxutils import unescape
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
# Physical page, native shape ID, expected prefix, replacement mode.
changes=[(5,73,'Einwohner','word'),(7,95,'Abo-Umsatz =','blank'),
 (12,27,'Papieri-Planungsfall:','blank'),(15,82,'Quellen: [3]','suffix'),
 (16,73,'Generelle Vision:','blank'),(18,94,'Teamannahmen','blank')]
with zipfile.ZipFile(a.source) as z: infos=z.infolist();data={i.filename:z.read(i) for i in infos}
for page,sid,prefix,mode in changes:
 name=f'ppt/slides/slide{page}.xml';xml=data[name].decode();matches=[]
 for m in re.finditer(r'<p:sp>.*?</p:sp>',xml):
  if re.search(fr'<p:cNvPr id="{sid}" ',m[0]):matches.append(m)
 assert len(matches)==1,(page,sid)
 m=matches[0];old=m[0];text=''.join(unescape(t) for t in re.findall(r'<a:t>(.*?)</a:t>',old))
 assert text.startswith(prefix),(page,text)
 if mode=='word':
  assert old.count(', provisorisch')==1;new=old.replace(', provisorisch','')
 elif mode=='suffix':
  assert ' · Rechnerbasis' in old
  new=re.sub(r' · Rechnerbasis[^<]*','',old)
 else:new=re.sub(r'(<a:t>).*?(</a:t>)',r'\1\2',old)
 assert new!=old
 data[name]=(xml[:m.start()]+new+xml[m.end():]).encode()
with zipfile.ZipFile(a.output,'w') as z:
 for i in infos:z.writestr(i,data[i.filename])
print('Removed six requested items; all other package bytes preserved.')
