import gzip,json,urllib.request,xml.etree.ElementTree as ET
from pathlib import Path
BASE=Path(__file__).resolve().parent
URL='https://iptv-epg.org/files/epg-jtklokzhfs.xml.gz'
def main():
 req=urllib.request.Request(URL,headers={'User-Agent':'Mozilla/5.0'})
 with urllib.request.urlopen(req,timeout=120) as r:data=r.read()
 if data[:2]==b'\x1f\x8b':data=gzip.decompress(data)
 root=ET.fromstring(data)
 if root.tag!='tv':raise ValueError('Not XMLTV')
 source={c.get('id'):c for c in root.findall('channel')}
 selected=json.loads((BASE/'channels.json').read_text(encoding='utf-8'))
 out=ET.Element('tv',{'generator-info-name':'Personal IPTV-EPG.org filter'})
 mapping=[];links={}
 for i,ch in enumerate(selected,1):
  cid=ch.get('epg_id','');name=ch['name']
  if cid not in source:
   mapping.append({'name':name,'group':ch['group'],'status':'unmatched','source_id':cid});continue
  dest=f'custom.{i:03d}'
  target=ET.SubElement(out,'channel',id=dest)
  ET.SubElement(target,'display-name').text=name
  for icon in source[cid].findall('icon'):target.append(ET.fromstring(ET.tostring(icon)))
  links.setdefault(cid,[]).append(dest)
  mapping.append({'name':name,'group':ch['group'],'status':'matched','source_id':cid,'epg_id':dest})
 for p in root.findall('programme'):
  for dest in links.get(p.get('channel'),[]):
   q=ET.fromstring(ET.tostring(p));q.set('channel',dest);out.append(q)
 if not links:raise RuntimeError('No matching channels; old site stays published')
 site=BASE/'site';site.mkdir(exist_ok=True)
 ET.ElementTree(out).write(site/'moj_epg.xml',encoding='utf-8',xml_declaration=True)
 (site/'mapping_report.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf-8')
 print('Mapped',len(links),'programmes',len(out.findall('programme')))
if __name__=='__main__':main()
