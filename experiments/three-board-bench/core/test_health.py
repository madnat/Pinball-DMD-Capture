import unittest
from health import verdict,difference
class Health(unittest.TestCase):
    def setUp(self):
        self.core=dict(frames=800,hits=800,complete=8,gaps=0,invalid=0,connections=0,capture_errors=0,local_drops=0)
        self.bridge=dict(frames=800,exhausted=0)
    def check_path(self,rx=800,usb=799,damaged=True):
        return verdict(rx,self.bridge,self.core,usb,damaged,usb==self.core['frames'],True)
    def test_warning(self):
        self.assertEqual(self.check_path(),'USB monitor only')
        self.assertEqual(self.check_path(damaged=False),'Unresolved')
        self.assertEqual(self.check_path(usb=800,damaged=False),'Pass')
    def test_missing_evidence(self):
        self.assertEqual(self.check_path(None),'Unresolved')
        self.bridge=difference({}, {})
        self.assertEqual(self.check_path(),'Unresolved')
    def test_priority(self):
        self.core['frames']=797
        self.bridge['exhausted']=3
        self.assertEqual(self.check_path(),'Bridge queue loss')
        self.core['capture_errors']=1
        self.assertEqual(self.check_path(),'Capture error')
    def test_startup(self):
        self.core['frames']=self.bridge['frames']=799
        self.assertEqual(self.check_path(799,799,False),'Source or acquisition shortfall')
    def test_bad_match(self):
        self.core['hits']=799
        self.assertEqual(self.check_path(),'Recognition or profile error')
