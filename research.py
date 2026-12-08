"""Collect public Agent Reach search leads into the private atlas review queue."""
import argparse, json, re, sqlite3, subprocess, pathlib, datetime, urllib.parse, hashlib
ROOT=pathlib.Path(__file__).resolve().parent
PRIVATE=ROOT/'private'
TOWNS=['Bacong','Dumaguete','Sibulan','San Jose Negros Oriental','Amlan','Tanjay','Bais','Manjuyod','Bindoy','Ayungon','Tayasan','Jimalalud','La Libertad Negros Oriental','Guihulngan','Vallehermoso Negros Oriental','Dauin','Zamboanguita','Siaton','Santa Catalina Negros Oriental','Bayawan','Basay Negros Oriental','Apo Island','Siquijor San Juan','Siquijor Larena','Siquijor Maria','Siquijor Lazi','Enrique Villanueva Siquijor','Sipalay','Hinoba-an','Cauayan Negros Occidental']
PLATFORMS={'youtube':None,'facebook':'facebook.com','tiktok':'tiktok.com','instagram':'instagram.com','reddit':'reddit.com','web':None}
def save(platform,items,query):
    db=sqlite3.connect(PRIVATE/'reefs.sqlite3')
    db.execute("CREATE TABLE IF NOT EXISTS discovery_runs (id INTEGER PRIMARY KEY, platform TEXT, query TEXT, run_at TEXT, result_count INTEGER, error TEXT)")
    db.execute("CREATE UNIQUE INDEX IF NOT EXISTS obs_url_unlinked ON observations(platform,url) WHERE reef_id IS NULL")
    added=0
    for item in items:
        url=item.get('url')
        if not isinstance(url,str) or urllib.parse.urlsplit(url).scheme not in ('http','https'): continue
        title=str(item.get('title') or '').strip()
        body=str(item.get('text') or item.get('description') or '')[:8000]
        # Search hits are unverified leads, not reef descriptions or proof of location.
        combined=title+' '+body[:2000]
        if not re.search(r'coral|reef|snorkel|freediv|scuba|diving|sanctuary|bahura|pier|jetty|underwater',combined,re.I):continue
        summary=title or body[:180]
        if not summary: continue
        raw=json.dumps({'query':query,'title':title,'text':body,'url':url,'published_at':item.get('published_at')},ensure_ascii=False)
        c=db.execute('INSERT OR IGNORE INTO observations(reef_id,platform,url,observed_at,summary,raw) VALUES(NULL,?,?,?,?,?)',(platform,url,item.get('published_at'),summary,raw))
        added+=c.rowcount
    db.execute('INSERT INTO discovery_runs(platform,query,run_at,result_count,error) VALUES(?,?,?,?,NULL)',(platform,query,datetime.datetime.now(datetime.timezone.utc).isoformat(),len(items)))
    db.commit(); db.close()
    return added
def search(platform,query,limit):
    channel='youtube' if platform=='youtube' else 'web'
    q=('site:'+PLATFORMS[platform]+' ' if PLATFORMS[platform] else '')+query
    try:
        p=subprocess.run(['agent-reach',channel,'search',q,'--limit',str(limit)],capture_output=True,text=True,timeout=35)
        d=json.loads(p.stdout)
        if not d.get('ok'):raise RuntimeError(str(d.get('error')))
        return save(platform,d.get('items',[]),q)
    except Exception as e:
        print(platform,query,'FAILED',str(e)[:250]); return 0
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--town',action='append',choices=TOWNS)
    p.add_argument('--platform',action='append',choices=list(PLATFORMS))
    p.add_argument('--limit',type=int,default=5)
    p.add_argument('--max-queries',type=int,default=6)
    p.add_argument('--import-pilot',action='store_true')
    a=p.parse_args()
    if a.import_pilot:
        n=0
        for f in PRIVATE.glob('reach-*.json'):
            d=json.loads(f.read_text())
            if d.get('ok'): n+=save(f.stem.removeprefix('reach-'),d.get('items',[]),'initial pilot')
        print('New pending leads:',n); return
    n=0
    terms=['coral reef snorkeling freediving','marine sanctuary house reef underwater','pier jetty scuba diving bahura']
    jobs=((platform,town+' '+term) for term in terms for town in (a.town or TOWNS) for platform in (a.platform or ['youtube','facebook','web']))
    for i,(platform,query) in enumerate(jobs):
        if i>=a.max_queries:break
        k=search(platform,query,a.limit);n+=k;print(platform,query,'new leads:',k,flush=True)
    print('Total new pending leads:',n)
if __name__=='__main__': main()
