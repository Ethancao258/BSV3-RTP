"""Offline research adapter. Synthetic events only. No physical or network commands."""
import importlib.util, sqlite3, hashlib
from pathlib import Path
from types import MappingProxyType
ROOT=Path(__file__).resolve().parents[4]
def reader():
    # Private module instance; never modify a process-wide joint/physical module.
    spec=importlib.util.spec_from_file_location('snapshot_joint',ROOT/'dictionary/joint/v1/joint.py')
    local=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(local)
    cache=MappingProxyType({k:MappingProxyType(v.copy()) for k,v in local.types.items()})
    local.phy.dictionary=lambda:cache
    return local.read

class Sandbox:
    """One nonpersistent simulation run. No global identity issuance."""
    def __init__(self):
        self.db=sqlite3.connect(':memory:')
        self.db.executescript("""
        CREATE TABLE seen(track TEXT PRIMARY KEY, token TEXT UNIQUE, state TEXT, feature BLOB);
        CREATE TABLE events(track TEXT, state TEXT);
        CREATE INDEX feature_id ON seen(feature);
        """)
    def stage(self,track,feature):
        if not isinstance(track,str) or not track.strip() or not isinstance(feature,bytes) or not feature:
            raise ValueError('bad observation')
        token='SIM-ONLY-'+hashlib.sha256(track.encode()).hexdigest()[:20]
        with self.db:
            old=self.db.execute('SELECT feature FROM seen WHERE track=?',(track,)).fetchone()
            if old:
                if old[0]!=feature: raise ValueError('changed request')
                return None
            self.db.execute("INSERT INTO seen VALUES(?,?,'PENDING',?)",(track,token,feature))
            self.db.execute("INSERT INTO events VALUES(?,'PENDING')",(track,))
        return token
    def finish(self,observations):
        # Closed batch, one simulated fixture per track. Missing independent evidence always holds.
        expected=dict(self.db.execute("SELECT track,token FROM seen WHERE state='PENDING'"))
        if set(observations)!=set(expected): raise ValueError('batch incomplete')
        tokens=[o['decoded'] for o in observations.values()]
        result={}
        with self.db:
            for track,o in observations.items():
                ok=(expected[track]==o['decoded'] and tokens.count(o['decoded'])==1
                    and o['continuous'] is True and o['independent_match'] is True
                    and o['position_ok'] is True and o['fresh'] is True)
                state='SIM_ID_ONLY' if ok else 'HOLD'
                self.db.execute('UPDATE seen SET state=? WHERE track=?',(state,track))
                self.db.execute('INSERT INTO events VALUES(?,?)',(track,state))
                result[track]=state
        return result
