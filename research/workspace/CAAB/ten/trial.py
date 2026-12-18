"""Synthetic visual aliasing and self-labeling audit. No printer, camera, control or production writes."""
import sys, json, sqlite3, time, statistics, hashlib, copy
from pathlib import Path
import numpy as np
from PIL import Image
import qrcode, zxingcpp
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'dictionary/joint/v1'))
import joint as j
from observe import Sandbox, reader
# Shape and tone are only simulation controls. Hidden role/material never enter the query image.
P='NM:VBAB'
V='candidate:vase'
scene=[
 ('A',P,'glass',0),('B',V,'polymer',0),
 ('C',P,'polymer',1),('D','NM:VBAH','glass',1),
 ('E',P,'glass',2),('F','NM:VBAC','polymer',2),
 ('G',P,'polymer',3),('H',V,'glass',3),
 ('I','NM:VBAA','glass',4),('J','NM:VBAI','polymer',5)]
def pixels(style,view=0):
    y,x=np.indices((96,56))
    x=abs(x-28)
    w=[17,23,18,21,16,20,14,22,24,15,19,16,20,13][style]
    neck=5+(style*3)%8
    h=14+(style*7)%31
    mask=(x<=np.clip(neck+(y-h)*.85,neck,w))&(y>=4)&(y<92)
    body=45+((style*23)%131)+np.where(x==neck-2,25,0)+view*3
    return np.where(mask,body,245).astype('uint8')
def vision():
    # Oracle-separated crops, no QR, no position. Pixel nearest neighbour is a diagnostic baseline.
    bank=np.stack([pixels(x[3]).astype(float) for x in scene])
    trials={}
    for mode in ('same','supplier','occlusion'):
        matches=[]
        for i,(_,_,_,s) in enumerate(scene):
            img=pixels(6+i%8 if mode=='supplier' and i%2==0 else s,1)
            if mode=='occlusion':img[30:]=245
            d=np.abs(bank-img).mean(axis=(1,2))
            matches.append(np.where(d==d.min())[0].tolist())
        # Evaluate all tied nearest choices uniformly, removing row-order bias.
        trials[mode]=dict(tied=sum(len(t)>1 for t in matches),
            expected_correct=[round(sum(sum(scene[k][c]==scene[i][c] for k in t)/len(t) for i,t in enumerate(matches)),3) for c in range(3)],
            unique_accepted=[i for i,t in enumerate(matches) if len(t)==1],
            unique_wrong=sum(len(t)==1 and t[0]!=i for i,t in enumerate(matches)))
    assert trials['same']['tied']==8
    return trials
def qr(token):
    m=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q,box_size=4,border=4)
    m.add_data(token);m.make(fit=True)
    return np.array(m.make_image().convert('L'))
def decode(img):
    hits=zxingcpp.read_barcodes(img)
    return hits[0].text if len(hits)==1 else None
def decision(expected, seen, unique, continuous, current, role):
    if not (unique and continuous and current and expected and expected==seen):
        return 'HOLD'
    return 'ROLE_LINKED' if role in j.links and 'PHY:BOTL' in j.links[role] else 'ID_ONLY'
def tests():
    names=['clear','turned','covered','duplicate','swapped','two_misapplied','lost_track','expired','no_role','unobserved_transfer']
    tokens=['SIM-ONLY-%02d'%i for i in range(10)]
    imgs=list(map(qr,tokens))
    bank=[decode(im) for im in imgs]
    assert bank==tokens
    outcomes={}
    for name in names:
        reads=bank.copy()
        if name=='turned':reads=[decode(np.rot90(im).copy()) for im in imgs]
        if name=='covered':
            for i,im in enumerate(imgs):
                if i%2==0:
                    a=im.copy();a[:,:a.shape[1]//2]=255;reads[i]=decode(a)
        if name=='duplicate':reads[1]=reads[0]
        if name in ('swapped','unobserved_transfer'):reads[0],reads[1]=reads[1],reads[0]
        if name=='two_misapplied':reads[4],reads[5]=reads[5],reads[4]
        rows=[]
        for i,seen in enumerate(reads):
            track=name!='lost_track' or i>1
            fresh=name!='expired' or i>1
            # After a silent tag transfer, an independent witness is absent. Test failure explicitly.
            exp=seen if name=='unobserved_transfer' else tokens[i]
            role=scene[tokens.index(seen)][1] if seen in tokens and name!='no_role' else None
            state=decision(exp,seen,reads.count(seen)==1,track,fresh,role)
            rows.append((state,seen is not None,seen in tokens and seen!=tokens[i]))
        outcomes[name]=dict(decoded=sum(t[1] for t in rows),hold=sum(t[0]=='HOLD' for t in rows),
            linked=sum(t[0]=='ROLE_LINKED' for t in rows),id_only=sum(t[0]=='ID_ONLY' for t in rows),
            naive_wrong=sum(t[2] for t in rows),wrong=sum(t[2] and t[0]!='HOLD' for t in rows))
    assert outcomes['unobserved_transfer']['wrong']==2
    assert outcomes['duplicate']['hold']==2 and outcomes['swapped']['hold']==2
    return outcomes
def store(db):
    # Ephemeral local gallery only. Evidence for roles is simulated by a separate event fixture.
    db.executescript('''CREATE TABLE objects(id TEXT PRIMARY KEY, token TEXT UNIQUE, appearance BLOB);
    CREATE TABLE hypotheses(id TEXT,role TEXT,source TEXT, status TEXT);
    CREATE INDEX appearance_idx ON objects(appearance);''')
    for id,role,mat,s in scene:
        sig=hashlib.sha256(pixels(s).tobytes()).digest()
        db.execute('INSERT INTO objects VALUES(?,?,?)',(id,'SIM-ONLY-%02d'%(ord(id)-65),sig))
        db.execute('INSERT INTO hypotheses VALUES(?,?,?,?)',(id,role,'SIMULATED_ROLE_EVENT','CANDIDATE' if role==V else 'SIMULATED'))
    db.commit()
    assert db.execute('SELECT COUNT(DISTINCT appearance) FROM objects').fetchone()[0]==6
def bench():
    args=json.loads((ROOT/'dictionary/joint/v1/demo.json').read_text())
    fast=reader()
    records=[]
    for i in range(8):
        read=j.read if i%2==0 else fast
        start=time.perf_counter_ns()
        for _ in range(60):result=read(**args)
        records.append((time.perf_counter_ns()-start)/60000)
        assert result['status']=='OBSERVATIONS_ONLY' and not result['action_allowed']
        if not i:base=result
        assert base==result
    for prop in ['context','zone','token','expected_nm','site']:
        bad=dict(args,**{prop:'wrong'})
        assert fast(**bad)==j.read(**bad) and fast(**bad)['status']=='HOLD'
    for event in args['snapshot']['events']:
        bad=copy.deepcopy(args)
        bad['snapshot']['events'].remove(event)
        x,y=fast(**bad),j.read(**bad)
        assert x==y and x['status']=='INCOMPLETE'
    return [round(statistics.median(records[i::2]),2) for i in range(2)]
def batch():
    report={}
    for mode in ['normal','no_witness','swap','duplicate','position','interrupted','expired','partial','rollback']:
        sim=Sandbox()
        obs={}
        for name,_,_,style in scene:
            feature=pixels(style).tobytes()
            token=sim.stage(name,feature)
            assert sim.stage(name,feature) is None
            obs[name]=dict(decoded=decode(qr(token)),continuous=True,independent_match=True,position_ok=True,fresh=True)
        if mode=='no_witness':
            for row in obs.values():row['independent_match']=None
        if mode=='swap':obs['A'],obs['B']=obs['B'],obs['A']
        if mode=='duplicate':obs['B']=obs['A']
        if mode=='position':obs['C']['position_ok']=False
        if mode=='interrupted':obs['D']['continuous']=False
        if mode=='expired':obs['E']['fresh']=False
        if mode=='partial':del obs['J']
        if mode=='rollback':del obs['J']['fresh']
        try:
            out=sim.finish(obs)
            report[mode]=list(out.values()).count('SIM_ID_ONLY')
        except (ValueError,KeyError):
            assert mode in ['partial','rollback']
            assert sim.db.execute("SELECT count(*) FROM seen WHERE state='PENDING'").fetchone()[0]==10
            report[mode]=0
    assert list(report.values())==[10,0,8,8,9,9,9,0,0]
    return report
if __name__=='__main__':
    db=sqlite3.connect(':memory:')
    store(db)
    print(json.dumps(dict(vision=vision(),qr=tests(),guarded_batch=batch(),microseconds=bench()),indent=2))
