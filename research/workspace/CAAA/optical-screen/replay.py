"""Synthetic optical + local ledger + mass replay. No actuators, no issuer."""
import sqlite3,tempfile,itertools
from pathlib import Path
from bench import qr,token,view,decode
def simulate(db,order,frames,ref_mg,returned=(True,True),fault_at=None):
    # Two synthetic fixtures, immutable test-only whitelist. No production identity/clock.
    def state(stage):
        with db: db.execute('UPDATE runs SET stage=? WHERE job=?',(stage,order))
        return stage
    try:
        with db: db.execute('INSERT INTO runs VALUES (?,?)',(order,'PENDING'))
    except sqlite3.IntegrityError:return 'RECONCILE'
    if not(len(frames)==len(ref_mg)==len(returned)==2):return state('HOLD_FORMAT')
    last=0
    for i,target in enumerate([50000,20000]):
        # frames must include every decoder output for this step
        if frames[i]!=[token(i+1)]:return state('HOLD_ID')
        state('PENDING_'+str(i))
        if fault_at==i:raise InterruptedError
        m=ref_mg[i]
        if type(m)!=int or abs(m-last-target)>2000:return state('HOLD_MASS')
        if returned[i] is not True:return state('HOLD_RETURN')
        last=m
    return state('SIM_REVIEW')
def run():
    frames=[decode(view(qr(token(i)),4,200,30,.35))[0] for i in [1,2]]
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'test.db';db=sqlite3.connect(path)
        db.execute('CREATE TABLE runs(job TEXT PRIMARY KEY NOT NULL, stage TEXT NOT NULL)')
        for i in range(100):
            assert simulate(db,str(i),frames,[50000,70000])=='SIM_REVIEW'
        print('100 deterministic ledger replays; same two decoded images, no independent cups')
        for j,(codes,mass,ret,expect) in enumerate([
          (frames[::-1],[50000,70000],True,'HOLD_ID'),
          ([frames[0],frames[0]],[50000,70000],True,'HOLD_ID'),
          ([[],frames[1]],[50000,70000],True,'HOLD_ID'),
          ([frames[0]*2,frames[1]],[50000,70000],True,'HOLD_ID'),
          (frames,[53000,70000],True,'HOLD_MASS'),
          (frames,[50000,73000],True,'HOLD_MASS'),
          (frames,[50000,None],True,'HOLD_MASS'),
          (frames,[50000,70000],False,'HOLD_RETURN'),
          (frames,[52000,70000],True,'SIM_REVIEW')]):
            actual=simulate(db,'t'+str(j),codes,mass,[True,ret]);assert actual==expect;print(j,actual)
        for i in [0,1]:
            k='restart'+str(i)
            try:simulate(db,k,frames,[50000,70000],fault_at=i)
            except InterruptedError:pass
            else:raise AssertionError
            db.close();db=sqlite3.connect(path)
            assert db.execute('SELECT stage FROM runs WHERE job=?',(k,)).fetchone()==('PENDING_'+str(i),)
            assert simulate(db,k,frames,[50000,70000])=='RECONCILE';print(k,'RECONCILE')
        assert simulate(db,'0',frames,[50000,70000])=='RECONCILE'
        db.close();print('duplicate completed job RECONCILE; PASS')
if __name__=='__main__':run()
