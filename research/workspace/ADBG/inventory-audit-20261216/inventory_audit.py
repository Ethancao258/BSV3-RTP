"""Read-only expected-vs-observed audit for the existing MultiQR MVP.
Synthetic namespace and local SQLite only. Never authorizes stock changes or use.
"""
from collections import Counter
from datetime import date
from core import parse, decode


def snapshot(db):
    return {r['id']: dict(r) for r in db.execute('SELECT * FROM objects')}


def expiry_state(value, on_date):
    try:
        days = (date.fromisoformat(value) - on_date).days
    except (TypeError, ValueError):
        return 'UNKNOWN'
    if days < 0:
        return 'EXPIRED'
    if days == 0:
        return 'DUE_TODAY'
    return 'NEAR_EXPIRY' if days <= 2 else 'VALID'


class InventoryAudit:
    def __init__(self, db, container_code, on_date):
        p = parse(container_code)
        self.start = snapshot(db)
        if not p or p[0] != 'C' or self.start.get(p[1], {}).get('kind') != 'C':
            raise ValueError('unknown container')
        if type(on_date) is not date:
            raise ValueError('explicit site-local date required')
        self.container = p[1]
        self.on_date = on_date
        self.expected = self._members(self.start)
        self.seen = set()
        self.duplicates = set()
        self.unregistered = set()
        self.foreign = set()
        self.other_containers = set()
        self.frames = 0

    def _members(self, rows):
        return {k for k, v in rows.items() if v['kind'] == 'I' and v['location'] == self.container}

    def observe(self, codes):
        if not isinstance(codes, (list, tuple)) or len(codes) > 200 or any(not isinstance(c, str) for c in codes):
            raise ValueError('invalid frame')
        self.frames += 1
        for code, count in Counter(codes).items():
            p = parse(code)
            if not p:
                self.foreign.add(code)
                continue
            kind, key = p
            if count > 1:
                self.duplicates.add(code)
            if self.start.get(key, {}).get('kind') != kind:
                self.unregistered.add(code)
            elif kind == 'C':
                if key != self.container:
                    self.other_containers.add(key)
            else:
                self.seen.add(key)

    def observe_image(self, image_bytes):
        hits = decode(image_bytes)
        self.observe([hit['code'] for hit in hits])
        return hits

    def report(self, db):
        current = snapshot(db)
        missing = self.expected - self.seen
        unexpected = self.seen - self.expected
        relevant = self.expected | self.seen | {self.container}
        stale = self._members(current) != self.expected or any(
            self.start.get(k) != current.get(k) for k in relevant)
        hazards = {k: expiry_state(self.start[k]['expiry'], self.on_date)
                   for k in sorted(self.expected | self.seen)}
        holds = {k: v for k, v in hazards.items() if v in ('UNKNOWN', 'EXPIRED', 'DUE_TODAY')}
        matched = bool(self.expected) and not (missing or unexpected or stale or self.duplicates
                    or self.unregistered or self.other_containers or self.foreign)
        return {'container': self.container, 'as_of_date': self.on_date.isoformat(),
                'frames': self.frames, 'expected': sorted(self.expected), 'observed': sorted(self.seen),
                'missing': sorted(missing), 'unexpected': sorted(unexpected),
                'duplicates': sorted(self.duplicates), 'unregistered': sorted(self.unregistered),
                'foreign': sorted(self.foreign), 'other_containers': sorted(self.other_containers),
                'stale_snapshot': stale, 'expiry_states': hazards, 'expiry_holds': holds,
                'identity_status': 'EXPECTED_SET_MATCH' if matched else 'REVIEW_REQUIRED',
                'physical_inventory_verified': False, 'use_authorized': False, 'writes_performed': 0}
