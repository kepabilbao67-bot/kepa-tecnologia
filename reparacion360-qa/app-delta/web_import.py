import json,sqlite3,hashlib,uuid,datetime,tempfile
from pathlib import Path
from contextlib import closing
DEVICES={'Ordenador Windows','Mac','Android','iPhone o iPad','Red o impresora','Otro dispositivo'}
def ingest(db,path):
 with open(path,'rb') as f: raw=f.read(8193)
 if len(raw)>8192: raise ValueError('size')
 x=json.loads(raw.decode('utf-8-sig'))
 if type(x) is not dict or set(x)!={'schema','mode','device','issue'} or type(x['schema']) is not int or x['schema']!=1 or x['mode']!='QA_REQUEST' or type(x['device']) is not str or x['device'] not in DEVICES or type(x['issue']) is not str or not 1<=len(x['issue'].strip())<=600: raise ValueError('schema')
 issue=x['issue'].strip(); digest=hashlib.sha256(json.dumps([x['device'],issue],ensure_ascii=False).encode()).hexdigest()
 with db:
  db.execute('CREATE TABLE IF NOT EXISTS web_requests(ref TEXT PRIMARY KEY,digest TEXT UNIQUE,device TEXT,issue TEXT,state TEXT,utc TEXT)')
  cur=db.execute('INSERT OR IGNORE INTO web_requests VALUES(?,?,?,?,?,?)',(str(uuid.uuid4()),digest,x['device'],issue,'QA_PENDING_REVIEW',datetime.datetime.now(datetime.timezone.utc).isoformat()))
  return 'IMPORTED' if cur.rowcount==1 else 'DUPLICATE'
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/'request.json'; x=dict(schema=1,mode='QA_REQUEST',device='Android',issue='Prueba ficticia');p.write_text(json.dumps(x))
  with closing(sqlite3.connect(Path(d)/'isolated.sqlite')) as db:
   assert ingest(db,p)=='IMPORTED';assert ingest(db,p)=='DUPLICATE'
   for bad in [dict(x,command='test'),dict(x,schema=True),dict(x,issue=''),dict(x,device='unknown'),dict(x,issue='x'*601)]:
    p.write_text(json.dumps(bad))
    try: ingest(db,p)
    except ValueError: pass
    else: raise AssertionError('accepted invalid')
   assert db.execute('SELECT count(*) FROM web_requests').fetchone()[0]==1
 print('IMPORT_PASS=8')
