import unittest
from models import Results

class TimingEvidence(unittest.TestCase):
    def check_signal(self, high=389, overlap=0, probes=3):
        r=Results()
        r.status(dict(epoch=1,body=dict(capture_state='running',reason='DE16')))
        r.status(dict(epoch=2,body=dict(capture_state='running',
            reason=f'LONG32|443|450|32|100|100|650|{high}|{overlap}|{probes}')))
        for i in range(1,101):
            r.frame(dict(width=128,height=32,sequence=i),dict(scene=f'Pattern / {i:03}',streak=i))
        return r.rows['DE32']['passed']

    def test_phase(self):
        self.assertTrue(self.check_signal())
        self.assertFalse(self.check_signal(overlap=1))
        self.assertFalse(self.check_signal(high=20))
        self.assertFalse(self.check_signal(probes=2))
