import gzip, json, re, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from collections import defaultdict
BASE=Path(__file__).parent
FEEDS={'BA':'https://www.free-epg.de/api/epg/ba.xml.gz','HR':'https://www.free-epg.de/api/epg/hr.xml.gz','RS':'https://www.free-epg.de/api/epg/rs.xml.gz'}

def norm(s):
    return re.sub(r'[^a-z0-9]','',s.casefold())

def idbase(s):
    return norm(re.sub(r'\.(ba|hr|rs)$','',s,flags=re.I))

def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 personal-epg'})
    with urllib.request.urlopen(req,timeout=120) as resp: data=resp.read()
    if data[:2]==b'\x1f\x8b':data=gzip.decompress(data)
    root=ET.fromstring(data)
    if root.tag!='tv':raise ValueError('Invalid XMLTV feed')
    return root

def main():
    selected_file=BASE/'channels.json'
    selected=json.loads(selected_file.read_text(encoding='utf-8')) if selected_file.exists() else None
    sources={region:get(url) for region,url in FEEDS.items()}
    out=ET.Element('tv',{'generator-info-name':'FreeEPG personal selection'})
    mapping=[];links=defaultdict(list)
    if selected is None:
        # Usable fallback: publish the three country feeds, preserving their IDs.
        # Prefix IDs to prevent collisions between country sources.
        for region,root in sources.items():
            for ch in root.findall('channel'):
                srcid=ch.get('id')
                if not srcid:continue
                destid=region+'.'+srcid
                new=ET.fromstring(ET.tostring(ch));new.set('id',destid);out.append(new)
                links[(region,srcid)].append(destid)
        mapping.append({'note':'channels.json not present; full country feeds included. Add channels.json to filter to your playlist.'})
    else:
        for i,ch in enumerate(selected,1):
            name=ch['name'];region=ch.get('region','').upper()
            if region=='BH':region='BA'
            old=ch.get('old_tvg_id','');explicit=ch.get('freeepg_id','')
            candidates=[]
            regions=[region] if region in sources else list(sources)
            for reg in regions:
                for source in sources[reg].findall('channel'):
                    sid=source.get('id','')
                    display=[e.text or '' for e in source.findall('display-name')]
                    if explicit and sid==explicit: candidates=[(reg,sid,source)];break
                    if not explicit and old and sid==old: candidates.append((reg,sid,source))
                    elif not explicit and (norm(name) in {norm(n) for n in display} or idbase(sid)==norm(name)):
                        candidates.append((reg,sid,source))
                if explicit and candidates:break
            unique={(r,s):e for r,s,e in candidates}
            # No guessing on ambiguous IDs or regional variants.
            if len(unique)!=1:
                mapping.append({'name':name,'group':ch.get('group',''),'status':'unmatched' if not unique else 'ambiguous','candidates':[r+':'+s for r,s in unique]})
                continue
            (reg,sid),source=next(iter(unique.items()))
            destid=f'custom.{i:03d}'
            target=ET.SubElement(out,'channel',id=destid)
            ET.SubElement(target,'display-name').text=name
            for icon in source.findall('icon'):target.append(ET.fromstring(ET.tostring(icon)))
            links[(reg,sid)].append(destid)
            mapping.append({'name':name,'group':ch.get('group',''),'status':'matched','source':reg,'source_id':sid,'epg_id':destid})
    for region,root in sources.items():
        for programme in root.findall('programme'):
            for destid in links.get((region,programme.get('channel','')),[]):
                new=ET.fromstring(ET.tostring(programme));new.set('channel',destid);out.append(new)
    if not links:raise RuntimeError('No channels matched; refusing to publish empty EPG')
    site=BASE/'site';site.mkdir(exist_ok=True)
    ET.ElementTree(out).write(site/'moj_epg.xml',encoding='utf-8',xml_declaration=True)
    (site/'mapping_report.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Published channels:',sum(len(v) for v in links.values()),'programmes:',len(out.findall('programme')))
if __name__=='__main__':main()
