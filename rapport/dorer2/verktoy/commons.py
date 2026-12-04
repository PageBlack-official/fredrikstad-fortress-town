import json,sys,urllib.request,urllib.parse
UA={'User-Agent':'sot-studio/1.0 (kartforskning; python-urllib)'}
import time
def api(**k):
    time.sleep(1.5); k.update(format='json'); u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(k)
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
def kat(c,dybde=2,sett=None):
    sett=sett if sett is not None else set(); ut=[]
    cont={}
    while True:
        d=api(action='query',list='categorymembers',cmtitle=c,cmlimit=500,**cont)
        for m in d['query']['categorymembers']:
            if m['ns']==6: ut.append(m['title'])
            elif m['ns']==14 and dybde>0 and m['title'] not in sett:
                sett.add(m['title']); ut+=kat(m['title'],dybde-1,sett)
        if 'continue' in d: cont={'cmcontinue':d['continue']['cmcontinue']}
        else: break
    return ut
def info(titler):
    ut={}
    for i in range(0,len(titler),40):
        d=api(action='query',titles='|'.join(titler[i:i+40]),prop='imageinfo|coordinates',iiprop='url|extmetadata|size',iiurlwidth=1600)
        for p in d['query']['pages'].values():
            ii=(p.get('imageinfo') or [{}])[0]; em=ii.get('extmetadata',{})
            ut[p['title']]=dict(url=ii.get('thumburl'),dato=em.get('DateTimeOriginal',{}).get('value'),beskr=(em.get('ImageDescription',{}).get('value') or '')[:200],koord=p.get('coordinates'),lisens=em.get('LicenseShortName',{}).get('value'),kunstner=(em.get('Artist',{}).get('value') or '')[:80])
    return ut
if __name__=='__main__':
    titler=[]
    for c in sys.argv[2:]: titler+=kat(c, int(sys.argv[1]))
    titler=sorted(set(titler)); print(len(titler),file=sys.stderr)
    json.dump(info(titler),sys.stdout,ensure_ascii=False,indent=1)
