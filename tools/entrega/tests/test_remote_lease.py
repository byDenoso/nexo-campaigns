import unittest
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from remote_lease import transition
class Lease(unittest.TestCase):
    def setUp(self):
        self.doc={"schema":1,"revision":0,"leases":{}}
    def t(self,action,now,owner="LUMIA",gen=None,receipt=None):
        return dict(transition(self.doc,"a"*64,owner,action,gen,now,60,receipt))
    def test_expired_claim_retry_fences_old_generation(self):
        a=self.t("claim",0)
        with self.assertRaises(ValueError): self.t("claim",59,"HEDRON")
        b=self.t("claim",60,"HEDRON")
        self.assertNotEqual(a["generation"],b["generation"])
        with self.assertRaises(ValueError): self.t("start",61,gen=a["generation"])
    def test_started_run_expires_into_reconcile(self):
        a=self.t("claim",0)["generation"]; self.t("start",1,gen=a)
        self.assertEqual(self.t("status",62)["effective_state"],"reconcile")
        with self.assertRaises(ValueError): self.t("claim",62,"HEDRON")
        with self.assertRaises(ValueError): self.t("abandon",62,gen=a)
        self.t("abandon",62,gen=a,receipt="https://example.com/stop-evidence")
        self.assertEqual(self.t("claim",63,"HEDRON")["state"],"claimed")
    def test_finished_run_retains_receipt(self):
        a=self.t("claim",0)["generation"]; self.t("start",1,gen=a)
        with self.assertRaises(ValueError): self.t("finish",2,gen=a)
        self.t("finish",3,gen=a,receipt="https://example.com/receipt")
        with self.assertRaises(ValueError): self.t("claim",999)
        self.assertTrue(self.t("status",4)["receipt"])
if __name__=="__main__": unittest.main()
