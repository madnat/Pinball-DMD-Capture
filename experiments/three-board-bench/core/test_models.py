import unittest
from models import Results,names,families,passed
class Bench(unittest.TestCase):
    def simulate(self,wrong=False):
        r=Results()
        for i,name in enumerate(names):
            state=dict(epoch=i,body=dict(capture_state='running',reason='WPC' if wrong else families[i]+(('|415|675|32|100|100|648|389|0|3' if families[i]=='LONG32' else '|415|416|33|100|100|12|389|1|3') if families[i] in ('LONG32','EVEN') else '')))
            r.status(state);r.status(state)
            for f in range(1,101):
                r.frame(dict(width=192 if i==7 else 128,height=16 if i==0 else 64 if i==7 else 32,sequence=f),
                        dict(scene='Test / %03d'%f,streak=f))
        return r
    def test_schedule(self):
        self.assertTrue(passed(self.simulate().rows))
        self.assertFalse(passed(self.simulate(True).rows))
    def test_extra_epoch(self):
        r=self.simulate()
        r.status(dict(epoch=123,body=dict(capture_state='running',reason='ROW2')))
        self.assertFalse(passed(r.rows))
