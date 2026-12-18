"""Portable search data only. No private gallery, location, labels or customers."""
import sys,json
from scene import j
def export():
    return dict(nm_version=j.nm.VERSION,phy_version=j.phy.VERSION,format='search/1',
        concepts={k:v['path'] for k,v in j.db[0].items()},
        terms=j.db[1],ambiguous={k:[r['nm'] for r in j.query(k)['candidates']] for k in j.nm.AMBIG},
        blocks=j.blocks,physical={k:v['name'] for k,v in j.types.items()},
        reverse=j.reverse,links=j.links,action_allowed=False)
if __name__=='__main__':
    sys.stdout.buffer.write(json.dumps(export(),ensure_ascii=False,separators=(',',':')).encode('utf8'))
