"""Export landscape and trip records already reviewed on the VPS."""
import json,sqlite3,pathlib,os
ROOT=pathlib.Path(__file__).resolve().parent
with sqlite3.connect(ROOT/'private'/'reefs.sqlite3') as db:
 for filename,table,key,asdict in [('mountains.json','mountains','id',False),('travel.json','travel','site_id',True)]:
  pairs=[(k,json.loads(v)) for k,v in db.execute(f'SELECT {key},record FROM {table} ORDER BY {key}')]
  p=ROOT/filename;tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(dict(pairs) if asdict else [v for k,v in pairs],ensure_ascii=False,indent=2)+'\n');os.replace(tmp,p)
