import unittest
from planner import plan
class Tests(unittest.TestCase):
    def test_fridge(self):
        p=plan("FR1","four_door_fridge",["D1","D2","D3","D4"])
        self.assertEqual(len(p["markers"]),14)
        self.assertEqual(sum(m["role"]=="fixed" for m in p["markers"]),6)
        self.assertTrue(all(m["tag_id"] is None for m in p["markers"]))
        self.assertFalse(p["print_allowed"])
    def test_unknown(self):
        self.assertEqual(plan("X","unknown_device",[])["markers"],[])
    def test_duplicate(self):
        with self.assertRaises(ValueError): plan("X","double_cabinet",["D","D"])
    def test_notes(self):
        self.assertFalse(plan("X","office_window",["D"],"force open")["action_allowed"])
if __name__=="__main__": unittest.main()
