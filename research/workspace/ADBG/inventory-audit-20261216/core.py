import sqlite3, re, datetime as dt
import cv2, numpy as np
PAT=re.compile(r'^BSV3:(C|I):([A-Z0-9-]{1,40})$')
def parse(s):
    m=PAT.fullmatch(s or '')
    return m.groups() if m else None

def decode(data):
    img=cv2.imdecode(np.frombuffer(data,np.uint8),cv2.IMREAD_COLOR)
    if img is None or img.shape[0]*img.shape[1]>16000000: raise ValueError('无效图片或图片过大')
    ok, vals, corners, _=cv2.QRCodeDetector().detectAndDecodeMulti(img)
    if not ok:
        val, points, _=cv2.QRCodeDetector().detectAndDecode(img)
        vals=[val] if val else []
        corners=points if val else []
    return [{'code':v,'corners':p.tolist()} for v,p in zip(vals,corners) if v]

def connect(path):
    db=sqlite3.connect(path);db.row_factory=sqlite3.Row
    db.executescript('''CREATE TABLE IF NOT EXISTS objects(id TEXT PRIMARY KEY,kind TEXT NOT NULL,name TEXT NOT NULL,expiry TEXT,location TEXT,version INTEGER NOT NULL DEFAULT 0);CREATE TABLE IF NOT EXISTS movements(id INTEGER PRIMARY KEY, object_id TEXT NOT NULL, old_location TEXT, new_location TEXT NOT NULL, observed_at TEXT NOT NULL);''')
    return db

def seed(db):
    db.executemany('INSERT OR IGNORE INTO objects(id,kind,name,expiry,location) VALUES(?,?,?,?,?)', [('FRIDGE-01','C','演示冰箱',None,None),('SHELF-01','C','演示货架',None,None),('BOTTLE-01','I','演示柠檬汁',(dt.date.today()-dt.timedelta(days=1)).isoformat(),'SHELF-01'),('BOTTLE-02','I','演示糖浆',(dt.date.today()+dt.timedelta(days=5)).isoformat(),None),('BOTTLE-03','I','演示预调',None,'FRIDGE-01')]);db.commit()

def status(expiry):
    if not expiry:return 'UNKNOWN'
    days=(dt.date.fromisoformat(expiry)-dt.date.today()).days
    return 'EXPIRED' if days<0 else 'DUE_TODAY' if days==0 else 'NEAR_EXPIRY' if days<=2 else 'VALID'

def preview(db, codes):
    from collections import Counter
    out=[]
    for code,n in Counter(codes).items():
        p=parse(code)
        if not p:out.append({'code':code,'status':'FOREIGN_CODE','count':n});continue
        row=db.execute('SELECT * FROM objects WHERE id=? AND kind=?',(p[1],p[0])).fetchone()
        if not row:out.append({'code':code,'status':'UNREGISTERED','count':n});continue
        out.append({**dict(row),'code':code,'status':'DUPLICATE_CODE' if n>1 else ('CONTAINER' if p[0]=='C' else status(row['expiry'])),'count':n})
    return out

def commit(db, container, items):
    p=parse(container)
    if not p or p[0]!='C' or not items or len(items)>200:raise ValueError('无效容器或清单')
    ids=[];changed=0
    with db:
        db.execute('BEGIN IMMEDIATE')
        if not db.execute('SELECT 1 FROM objects WHERE id=? AND kind="C"',(p[1],)).fetchone():raise ValueError('容器未登记')
        for item in items:
            x=parse(item['code'])
            if not x or x[0]!='I' or x[1] in ids:raise ValueError('清单含非法或重复物品')
            ids.append(x[1]);r=db.execute('SELECT * FROM objects WHERE id=? AND kind="I"',(x[1],)).fetchone()
            if not r or r['version']!=item['version']:raise ValueError('物品未登记或记录已变更，请重扫')
            if r['location']!=p[1]:
                db.execute('UPDATE objects SET location=?,version=version+1 WHERE id=?',(p[1],x[1]))
                db.execute('INSERT INTO movements(object_id,old_location,new_location,observed_at) VALUES(?,?,?,?)',(x[1],r['location'],p[1],dt.datetime.now(dt.timezone.utc).isoformat()));changed+=1
    return {'confirmed':len(ids),'changed':changed}
