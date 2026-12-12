"""Public trip estimates, derived from OSRM/OpenStreetMap and editorial research."""
import json, pathlib, requests, re, time, sqlite3, collections
from urllib.parse import quote
ROOT=pathlib.Path(__file__).resolve().parent
BACONG=(9.24626,123.29497)
SIQ=(9.21788,123.5123)
DUMPORT=(9.312772,123.310839)
MALATAPAY=(9.1216453,123.2139706)
BASE='https://routing.openstreetmap.de/routed-car/table/v1/driving/'
HEAD={'User-Agent':'NegrosNatureAtlas/1.0 (public travel directory)'}
def batch(origin,targets):
 out={}
 items=list(targets.items())
 for i in range(0,len(items),25):
  group=items[i:i+25]
  pts=[origin]+[p for k,p in group]
  u=BASE+';'.join(f'{b:.6f},{a:.6f}' for a,b in pts)
  try:
   r=requests.get(u,params={'annotations':'distance,duration','sources':'0','destinations':';'.join(str(j) for j in range(1,len(pts)))},headers=HEAD,timeout=20)
   d=r.json()
   if d.get('code')!='Ok':raise ValueError(d.get('code'))
   for (k,p),dist,dur,w in zip(group,d['distances'][0],d['durations'][0],d['destinations']):
    if dist is None or dur is None:continue
    out[k]={'km':round(dist/1000,1),'minutes':round(dur/60),'road_gap_m':round(w['distance']),'road_point':[round(w['location'][1],6),round(w['location'][0],6)]}
  except Exception as e:print('route batch failed',str(e)[:120],flush=True)
  time.sleep(1)
 return out
titles=['Dumaguete','Bacong','Dauin','Zamboanguita','Siaton','Valencia, Negros Oriental','Amlan','Sibulan','San Jose, Negros Oriental','Tanjay','Bais, Negros Oriental','Manjuyod','Bindoy','Ayungon','Tayasan','Jimalalud','La Libertad, Negros Oriental','Guihulngan','Vallehermoso, Negros Oriental','Santa Catalina, Negros Oriental','Bayawan','Basay','Mabinay','Pamplona, Negros Oriental','Canlaon','San Carlos, Negros Occidental','Calatrava, Negros Occidental','Toboso, Negros Occidental','Sagay, Negros Occidental','Cadiz, Negros Occidental','Cauayan, Negros Occidental','Sipalay','Hinoba-an','Silay','Murcia, Negros Occidental','Don Salvador Benedicto','Bago, Negros Occidental','La Carlota, Negros Occidental','Kabankalan','Victorias','Siquijor, Siquijor','San Juan, Siquijor','Lazi, Siquijor','Maria, Siquijor','Enrique Villanueva','Larena']
towns={}
try:
 for i in range(0,len(titles),10):
  r=requests.get('https://en.wikipedia.org/w/api.php',params={'action':'query','prop':'coordinates','titles':'|'.join(titles[i:i+10]),'redirects':1,'coprimary':'primary','colimit':50,'format':'json'},headers=HEAD,timeout=12)
  for p in r.json().get('query',{}).get('pages',{}).values():
   c=p.get('coordinates',[])
   if c and 8.9<c[0]['lat']<11.3 and 122.1<c[0]['lon']<123.9:towns[p['title']]=(c[0]['lat'],c[0]['lon'])
  time.sleep(.3)
except Exception as e:print('municipality lookup',e)
print('Town reference coordinates',len(towns),flush=True)
data=sum([json.load(open(ROOT/f)) for f in ('reefs.json','freshwater.json','mountains.json')],[])
# Use municipality anchors only when an unambiguous town name appears; never imply attraction-specific driving distance.
def townmatch(s):
 st=s['town'].lower(); si=s['area']=='Siquijor'
 for title in sorted(towns,key=len,reverse=True):
  name=title.split(',')[0].lower()
  if title.endswith(', Siquijor') and not si:continue
  if si and title not in ['Enrique Villanueva','Larena'] and not title.endswith(', Siquijor'):continue
  if re.search(r'\b'+re.escape(name)+r'\b',st):return title
 return None
neg={'port:du':DUMPORT,'port:apo':MALATAPAY}; island={}; refs={}
for s in data:
 k=s['id']; n=(s['name']+' '+s['town']+' '+s['area']).lower()
 apo=s['area']=='Apo Island' or ('apo island' in s['name'].lower())
 offshore=apo or any(v in n for v in ['sipaway','refugio island','carbin reef','panal reef','macahulom','sagay marine reserve','molocaboc','matabas island','suyac island','lakawon','danjugan','agutayan island','mantalip reef','offshore','off siquijor'])
 if apo:refs[k]=('apo','port:apo','Malatapay boat terminal');continue
 si=s['area']=='Siquijor'
 target=island if si else neg
 mountain=k.startswith('peak-') and s['kind']!='Viewpoint'
 restricted= k.startswith('peak-') and ('Kanlaon' in s['name'] or 'Makawiwili' in s['name'])
 if restricted:refs[k]=('restricted',None,None);continue
 # Don't route to a summit point or offshore reef, even if router can snap to an unrelated road.
 if not offshore and not mountain and s.get('lat') is not None and s.get('lon') is not None:
  target[k]=(s['lat'],s['lon']);refs[k]=('siq_site' if si else 'site',k,None)
 else:
  t=townmatch(s)
  if t:
   key='town:'+t;target[key]=towns[t];refs[k]=('siq_town' if si else 'town',key,t)
  else:refs[k]=('unknown',None,None)
routes=batch(BACONG,neg); siqroutes=batch(SIQ,island);du=routes.get('port:du')
# Separate subjective scenic appeal and recognition. No fabricated visitor ratings.
ratings={}
def score(ids,b,i,why):
 for k in ids.split():ratings[k]={'beauty':b,'iconic':i,'reason':why,'basis':'Editorial estimate from published descriptions and/or existing visitor reports; not a measured review score.'}
score('orig-16 new-139 orig-38 orig-17 new-138',5,5,'Strong visitor or established reef evidence; underwater scenery is the main attraction.')
# Sandugan local standout, separate from broad fame.
score('orig-38',5,3,'Visitor favorite: impressive reef; less widely recognized than Apo Island or Tubod.')
score('new-138',5,3,'Visitor praised marine terrain and formations; operator describes a coral-covered wall.')
score('orig-18',2,3,'Existing firsthand report describes Maite as disappointing; individual experience, not a coral-cover measure.')
score('dec-236 dec-237',4,2,'Existing firsthand favorable report of the natural reef; local rather than nationally known.')
score('orig-24',5,3,'Local snorkeling guide and visitor reports praise the coral; not a firsthand atlas inspection.')
score('dec-190 dec-197 new-132 orig-10',4,3,'Named natural reef reports and visitor footage; current coral condition still varies.')
score('orig-3 orig-4 orig-19 orig-22 orig-25 orig-39',4,3,'Established reef location with published diving or snorkeling evidence.')
score('coast-289',4,4,'Established protected offshore reef and recognizable sandbar.')
score('fresh-020 fresh-046 fresh-042',5,5,'Major documented waterfall with distinctive plunge or tiered pool scenery.')
score('fresh-021 fresh-016 fresh-017',5,4,'Distinctive red rock or protected mountain-lake setting; recognized regional attraction.')
score('fresh-003',5,3,'Distinctive natural river basin and blue-water reports.')
score('fresh-034 fresh-049 fresh-050 fresh-051 fresh-055 fresh-061 fresh-040 fresh-041',4,3,'Documented scenic waterfall or pool setting; quality and flow vary.')
score('fresh-001 fresh-004 fresh-010 fresh-014',4,3,'Established scenic freshwater destination; bathing rules vary.')
score('fresh-022 fresh-023 fresh-029 fresh-033 fresh-047 fresh-052 fresh-068',4,2,'Published description of distinctive cascades or natural pools; lesser-known.')
score('peak-001 peak-007 peak-008 peak-009 peak-011',5,4,'Distinctive mountain or viewpoint with regional recognition; access restrictions assessed separately.')
score('peak-002 peak-012 peak-015',5,3,'Published hiking descriptions indicate distinctive mountain views or crater scenery.')
out={}
for s in data:
 k=s['id']; typ,key,place=refs[k]; r=(siqroutes if typ.startswith('siq_') else routes).get(key)
 d={'rating':ratings.get(k),'route':None,'route_note':'No reliable destination or municipality route yet. Use the named-location search.'}
 if typ=='restricted':d['route_note']='No route to a restricted volcanic summit. Check official access rules.'
 elif r:
  # Long snap offsets or disconnected island roads do not constitute a usable exact route.
  if r['road_gap_m']>2500:
   d['route_note']='Mapped point too far from routed road; road access unknown.'
  else:
   rr=dict(r); rr['basis']='municipality reference only' if 'town' in typ else 'nearest routable road to mapped site' if typ!='apo' else 'boat terminal'
   rr['origin']='Siquijor town port' if typ.startswith('siq_') else 'Bacong town centre'
   rr['target']=place or s['name'];rr['mode']='car road-network estimate, no live traffic'
   if typ.startswith('siq_'):
    rr['ferry_required']=True
    rr['bacong_port_leg']=du
    d['route_note']='Ferry between Dumaguete and Siquijor required; island road leg shown separately. No ferry wait or crossing included.'
   elif typ=='apo':d['route_note']='Road to Malatapay only; boat to Apo Island required. No crossing or dive transfer included.'
   elif 'town' in typ:d['route_note']='Approximate road distance to municipality reference point, not the attraction or trailhead. Additional travel unknown.'
   else:d['route_note']='Road estimate to nearest routable road, not a verified entrance. Off-road walk, swim or boat access may be required; road gap is straight-line only.'
   d['route']=rr
 out[k]=d
with sqlite3.connect(ROOT/'private'/'reefs.sqlite3') as db:
 db.execute('CREATE TABLE IF NOT EXISTS travel(site_id TEXT PRIMARY KEY,record TEXT NOT NULL CHECK(json_valid(record)))')
 db.executemany('INSERT INTO travel VALUES(?,?) ON CONFLICT(site_id) DO UPDATE SET record=excluded.record',[(k,json.dumps(v,ensure_ascii=False)) for k,v in out.items()])
(ROOT/'travel.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('Travel records',len(out),'routes',sum(bool(x['route']) for x in out.values()),'ratings',sum(bool(x['rating']) for x in out.values()),'town estimates',sum(x['route'] is not None and 'municipality' in x['route']['basis'] for x in out.values()))
print('Examples',[(s['name'],out[s['id']]['route']) for s in data if s['id'] in ['fresh-004','fresh-020','fresh-034','fresh-046','orig-16','peak-001']])
