"""Export reviewed media records for the public atlas."""
import json,pathlib,sqlite3,os
ROOT=pathlib.Path(__file__).resolve().parent
def export():
 with sqlite3.connect(ROOT/'private'/'reefs.sqlite3') as db:
  rows={rid:json.loads(raw) for rid,raw in db.execute('SELECT site_id,record FROM media ORDER BY site_id')}
 p=ROOT/'media.json'; tmp=p.with_suffix('.tmp')
 tmp.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n');os.replace(tmp,p)
 print('Exported media for',len(rows),'sites')
if __name__=='__main__':export()
