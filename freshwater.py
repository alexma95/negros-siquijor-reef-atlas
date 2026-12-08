"""Export reviewed freshwater records from the VPS SQLite master."""
import pathlib,sqlite3,json,os
ROOT=pathlib.Path(__file__).resolve().parent
def export():
    with sqlite3.connect(ROOT/'private'/'reefs.sqlite3') as db:
        rows=[json.loads(r[0]) for r in db.execute('SELECT record FROM freshwater ORDER BY id')]
    fields=set('id name town area kind focus swim note source access caveat lat lon coord_source evidence'.split())
    rows=[{k:v for k,v in r.items() if k in fields} for r in rows]
    p=ROOT/'freshwater.json'; tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n');os.replace(tmp,p)
    print('Exported',len(rows),'freshwater records')
if __name__=='__main__':export()
