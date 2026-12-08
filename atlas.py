"""Local master database; export only approved public reef records."""
import argparse,json,sqlite3,pathlib,os
ROOT=pathlib.Path(__file__).resolve().parent
DB=ROOT/'private'/'reefs.sqlite3'
PUBLIC_FIELDS=set('id name area town note source access depth lat lon coral coral_year focus kind coord_source caveat new priority field region score updated additional update_source extraSource evidence'.split())
def connect():
    db=sqlite3.connect(DB)
    db.execute('PRAGMA foreign_keys=ON')
    return db
def main():
    p=argparse.ArgumentParser()
    sp=p.add_subparsers(dest='cmd',required=True)
    sp.add_parser('status')
    sp.add_parser('export')
    ing=sp.add_parser('ingest'); ing.add_argument('file')
    ap=sp.add_parser('upsert'); ap.add_argument('file')
    args=p.parse_args()
    with connect() as db:
        if args.cmd=='status':
            print('Reefs:',db.execute('SELECT count(*) FROM reefs').fetchone()[0])
            print('Observations:',db.execute('SELECT status,count(*) FROM observations GROUP BY status').fetchall())
        elif args.cmd=='ingest':
            rows=json.loads(pathlib.Path(args.file).read_text())
            for r in rows:
                assert r['url'].startswith(('https://','http://'))
                db.execute('INSERT OR IGNORE INTO observations(reef_id,platform,url,observed_at,summary,raw) VALUES(?,?,?,?,?,?)',(r.get('reef_id'),r['platform'],r['url'],r.get('observed_at'),r['summary'],json.dumps(r,ensure_ascii=False)))
            print('Imported evidence; pending review.')
        elif args.cmd=='upsert':
            rows=json.loads(pathlib.Path(args.file).read_text())
            for r in rows:
                assert all(r.get(k) for k in ('id','name','town','area','source','note'))
                assert r['source'].startswith(('https://','http://'))
                a,b=r.get('lat'),r.get('lon')
                assert (a is None and b is None) or (isinstance(a,(float,int)) and isinstance(b,(float,int)) and 8<=a<=12 and 121<=b<=126)
                db.execute('INSERT INTO reefs VALUES(?,?) ON CONFLICT(id) DO UPDATE SET record=excluded.record',(r['id'],json.dumps(r,ensure_ascii=False)))
            print('Reviewed records saved.')
        elif args.cmd=='export':
            rows=[{k:v for k,v in json.loads(r[0]).items() if k in PUBLIC_FIELDS} for r in db.execute('SELECT record FROM reefs ORDER BY rowid')]
            out=ROOT/'reefs.json'; tmp=out.with_suffix('.tmp')
            tmp.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
            os.replace(tmp,out)
            print('Exported',len(rows),'public reef records')
if __name__=='__main__': main()
