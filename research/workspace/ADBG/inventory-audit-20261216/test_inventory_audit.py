import unittest
from datetime import date
from core import connect, seed
from test_core import image
from inventory_audit import InventoryAudit

C = 'BSV3:C:FRIDGE-01'
I = lambda n: 'BSV3:I:BOTTLE-0' + str(n)

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(':memory:')
        seed(self.db)
        self.db.execute("UPDATE objects SET location='FRIDGE-01' WHERE id='BOTTLE-01'")
        self.db.execute("UPDATE objects SET expiry='2026-12-15' WHERE id='BOTTLE-01'")
        self.db.commit()
        self.audit = InventoryAudit(self.db, C, date(2026, 12, 16))

    def tearDown(self):
        self.db.close()

    def report(self):
        return self.audit.report(self.db)

    def test_missing_hidden_item_and_holds(self):
        self.audit.observe_image(image([I(1)]))
        r = self.report()
        self.assertEqual(r['missing'], ['BOTTLE-03'])
        self.assertEqual(r['expiry_holds'], {'BOTTLE-01': 'EXPIRED', 'BOTTLE-03': 'UNKNOWN'})
        self.assertEqual(r['identity_status'], 'REVIEW_REQUIRED')

    def test_actual_multi_qr_readback(self):
        self.audit.observe_image(image([I(1), I(3)]))
        r = self.report()
        self.assertEqual(r['identity_status'], 'EXPECTED_SET_MATCH')
        self.assertFalse(r['use_authorized'])
        self.assertFalse(r['physical_inventory_verified'])

    def test_cross_frame_dedup(self):
        for code in [I(1), I(1), I(3)]:
            self.audit.observe([code])
        self.assertEqual(self.report()['identity_status'], 'EXPECTED_SET_MATCH')

    def test_same_frame_duplicate_blocks(self):
        self.audit.observe([I(1), I(1), I(3)])
        self.assertEqual(self.report()['duplicates'], [I(1)])
        self.assertEqual(self.report()['identity_status'], 'REVIEW_REQUIRED')

    def test_unexpected_registered(self):
        self.audit.observe([I(1), I(2), I(3)])
        self.assertEqual(self.report()['unexpected'], ['BOTTLE-02'])
        self.assertEqual(self.report()['identity_status'], 'REVIEW_REQUIRED')

    def test_unknown_and_foreign(self):
        self.audit.observe([I(1), I(3), 'BSV3:I:ABSENT', 'https://example.com'])
        self.assertEqual(self.report()['unregistered'], ['BSV3:I:ABSENT'])
        self.assertEqual(self.report()['foreign'], ['https://example.com'])
        self.assertEqual(self.report()['identity_status'], 'REVIEW_REQUIRED')

    def test_wrong_container(self):
        self.audit.observe([I(1), I(3), 'BSV3:C:SHELF-01'])
        self.assertEqual(self.report()['other_containers'], ['SHELF-01'])
        self.assertEqual(self.report()['identity_status'], 'REVIEW_REQUIRED')

    def test_membership_change(self):
        self.audit.observe([I(1), I(3)])
        self.db.execute("UPDATE objects SET location='FRIDGE-01' WHERE id='BOTTLE-02'")
        self.assertTrue(self.report()['stale_snapshot'])
        self.assertEqual(self.report()['identity_status'], 'REVIEW_REQUIRED')

    def test_expiry_change_without_version(self):
        self.audit.observe([I(1), I(3)])
        self.db.execute("UPDATE objects SET expiry='2026-12-30' WHERE id='BOTTLE-01'")
        self.assertTrue(self.report()['stale_snapshot'])

    def test_empty_container_not_proven(self):
        a = InventoryAudit(self.db, 'BSV3:C:SHELF-01', date(2026, 12, 16))
        a.observe([])
        self.assertEqual(a.report(self.db)['identity_status'], 'REVIEW_REQUIRED')

    def test_read_only(self):
        before = self.db.total_changes
        self.audit.observe([I(1), I(3), I(2)])
        self.assertEqual(self.report()['writes_performed'], 0)
        self.assertEqual(self.db.total_changes, before)
        self.assertEqual(self.db.execute('SELECT count(*) FROM movements').fetchone()[0], 0)

    def test_invalid_container_and_date(self):
        with self.assertRaises(ValueError):
            InventoryAudit(self.db, 'BSV3:C:ABSENT', date(2026, 12, 16))
        with self.assertRaises(ValueError):
            InventoryAudit(self.db, C, '2026-12-16')

if __name__ == '__main__':
    unittest.main(verbosity=2)
