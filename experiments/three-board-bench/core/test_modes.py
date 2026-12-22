import unittest
import models

class ModeTests(unittest.TestCase):
    def test_release_and_probe_requirements(self):
        rows=models.empty()
        for i,r in enumerate(rows.values()):
            r.update(passed=True,probes=0,releases=i,lock_us=22000)
        self.assertTrue(models.passed(rows,'realistic'))
        self.assertFalse(models.passed(rows,'stress'))
        rows['SAM']['releases']=0
        self.assertFalse(models.passed(rows,'realistic'))
        for r in rows.values():r.update(probes=3,releases=0)
        self.assertTrue(models.passed(rows,'stress'))
        self.assertFalse(models.passed(rows,'realistic'))
        rows['SAM']['lock_us']=0
        self.assertFalse(models.passed(rows,'stress'))

    def test_metadata_retained(self):
        r=models.Results()
        for msg in ['DE16|24150|0|0','LONG32|43500|0|1','LONG32|443|450|32|99|100|648|389|0|0']:
            r.status(dict(epoch=msg.split('|')[0],body=dict(capture_state='running',reason=msg)))
        self.assertEqual(r.rows['DE32']['lock_us'],43500)
        self.assertEqual(r.rows['DE32']['releases'],1)
