"""NINEMELD scene memory v1. Trusted event replay only. No hardware, authorization or image inference."""
import importlib.util
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location('local_joint', ROOT/'dictionary/joint/v1/joint.py')
j = importlib.util.module_from_spec(spec)
spec.loader.exec_module(j)
if (j.nm.VERSION, j.phy.VERSION) != ('1.0.0', '1.0.0'):
    raise ValueError('unsupported dictionaries')

def check(condition, reason):
    if not condition:
        raise ValueError(reason)

def text(*args):
    check(all(j.phy.text(x) for x in args), 'identifier')

def out(status, **values):
    return dict(status=status, action_allowed=False, **values)

class Scene:
    """Use a separate authenticated store per customer. site is a second logical partition."""
    def __init__(self, path=':memory:'):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS assets(
        site TEXT, issuer TEXT, subject TEXT, nm TEXT, phy TEXT, home TEXT, seen TEXT,
        usage TEXT, fill TEXT, rev INTEGER, last_ms INTEGER, until_ms INTEGER, active INTEGER,
        PRIMARY KEY(site,issuer,subject));
        CREATE INDEX IF NOT EXISTS active_type ON assets(site,phy,active,nm);
        CREATE TABLE IF NOT EXISTS gallery(
        site TEXT, issuer TEXT, subject TEXT, signature TEXT, learned INTEGER, start_ms INTEGER, end_ms INTEGER,
        PRIMARY KEY(site,issuer,subject,signature));
        CREATE INDEX IF NOT EXISTS lookup ON gallery(site,signature,issuer,subject);
        CREATE TABLE IF NOT EXISTS audit(
        site TEXT, eid TEXT, payload TEXT, PRIMARY KEY(site,eid));
        """)

    def apply(self, e):
        """Caller authenticates each event and assigns a monotone per-object sequence."""
        fields = {'REGISTER':('nm','phy','home'), 'SIGHT':('place',),
                  'USE':('usage',), 'REFILL':('fill',), 'LEARN':('signature',),
                  'FORGET':('signature',), 'RETIRE':()}
        base = 'site issuer subject eid op rev at until source'.split()
        check(type(e) is dict and type(e.get('op')) is str and e['op'] in fields,'op')
        op=e['op']
        check(set(e)==set(base).union(fields[op]),'fields')
        text(*(e[k] for k in ('site','issuer','subject','eid','source')+fields[op]))
        check(e['source']==dict(REGISTER='registry',SIGHT='verified_track',USE='workflow',
            REFILL='fill_station',LEARN='independent_witness',FORGET='revocation',RETIRE='registry')[op],'source')
        check(all(j.phy.time(e[k]) for k in ('at','until','rev')) and e['at']<e['until'],'time')
        key=(e['site'],e['issuer'],e['subject'])
        at,rev=e['at'],e['rev']
        encoded=json.dumps(e,sort_keys=True,ensure_ascii=False)
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            prior=self.db.execute('SELECT payload FROM audit WHERE site=? AND eid=?',(e['site'],e['eid'])).fetchone()
            if prior:
                check(prior[0]==encoded,'conflicting replay')
                return out('DUPLICATE')
            current=self._get(key)
            if op=='REGISTER':
                check(not current and rev==1,'existing or bad revision')
                check(e['phy'] in j.links.get(e['nm'],()),'unknown pair')
                self.db.execute('INSERT INTO assets VALUES(?,?,?,?,?,?,NULL,NULL,NULL,?,?,0,1)',
                    (*key,e['nm'],e['phy'],e['home'],rev,at))
            else:
                check(current and current['active'] and rev==current['rev']+1 and at>=current['last_ms'],'stale or missing')
                clause=' WHERE site=? AND issuer=? AND subject=?'
                self.db.execute('UPDATE assets SET rev=?,last_ms=?'+clause,(rev,at,*key))
                if op=='SIGHT':
                    self.db.execute('UPDATE assets SET seen=?,until_ms=?'+clause,(e['place'],e['until'],*key))
                if op in ('REFILL','USE'):
                    col='fill' if op=='REFILL' else 'usage'
                    if op=='USE':self.db.execute('UPDATE assets SET fill=NULL'+clause,key)
                    self.db.execute('UPDATE assets SET '+col+'=?,until_ms=0'+clause,(e[col],*key))
                    self.db.execute('DELETE FROM gallery'+clause,key)
                if op=='LEARN':
                    self.db.execute('INSERT OR REPLACE INTO gallery VALUES(?,?,?,?,?,?,?)',(*key,e['signature'],rev,at,e['until']))
                    self.db.execute('DELETE FROM gallery WHERE rowid IN (SELECT rowid FROM gallery'+clause+
                        ' ORDER BY learned DESC LIMIT -1 OFFSET 3)',key)
                if op=='FORGET':
                    self.db.execute('DELETE FROM gallery'+clause+' AND signature=?',(*key,e['signature']))
                if op=='RETIRE':
                    self.db.execute('UPDATE assets SET active=0,until_ms=0'+clause,key)
                    self.db.execute('DELETE FROM gallery'+clause,key)
            self.db.execute('INSERT INTO audit VALUES(?,?,?)',(e['site'],e['eid'],encoded))
        return out('RECORDED',rev=rev)

    def _get(self,key):
        return self.db.execute('SELECT * FROM assets WHERE site=? AND issuer=? AND subject=?',key).fetchone()

    def state(self,site,issuer,subject,now):
        text(site,issuer,subject)
        check(j.phy.time(now),'clock')
        a=self._get((site,issuer,subject))
        if not a or not a['active'] or now<a['last_ms']:
            return out('HOLD')
        fresh=now<a['until_ms']
        return out('UNLOCATED' if not fresh else 'IN_PLACE' if a['seen']==a['home'] else 'MISPLACED',
            nm=a['nm'],phy=a['phy'],home=a['home'],last_seen=a['seen'],last_usage=a['usage'],
            last_fill=a['fill'],rev=a['rev'])

    def candidates(self,site,*,word=None,phy=None,signature=None,now=None):
        """Exact registered term or coarse type. Local familiarity only changes order."""
        text(site)
        if word is None and phy is None and signature is None:
            return out('UNKNOWN',codes=[])
        if phy is not None and phy not in j.types:
            return out('UNKNOWN',codes=[])
        if word is not None:
            text(word)
            keys=[v['nm'] for v in j.query(word)['candidates']]
            if not keys:return out('UNKNOWN',codes=[])
        else:
            keys=list(j.reverse.get(phy,()))
        if phy is not None:keys=[k for k in keys if phy in j.links[k]]
        if phy is not None and not keys:return out('CONFLICT',codes=[])
        if signature is not None:
            text(signature)
            check(j.phy.time(now),"clock")
            hits={r[0] for r in self.db.execute("""SELECT DISTINCT a.nm FROM gallery g
              JOIN assets a USING(site,issuer,subject) WHERE g.site=? AND g.signature=? AND a.active=1 AND g.start_ms<=? AND g.end_ms>? AND a.last_ms<=?""",
              (site,signature,now,now,now))}
            if word is None and phy is None:keys=sorted(hits)
            if hits and not hits.intersection(keys):return out('CONFLICT',codes=[])
        else:hits=set()
        familiar=set()
        if phy is not None:
            familiar={r[0] for r in self.db.execute('SELECT DISTINCT nm FROM assets WHERE site=? AND phy=? AND active=1',(site,phy))}
        keys.sort(key=lambda k:(k not in hits,k not in familiar,k))
        return out('CANDIDATES' if keys else 'UNKNOWN',codes=keys)
