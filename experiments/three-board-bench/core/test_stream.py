import unittest
from stream import *
class Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from pathlib import Path
        cls.data=Path(__file__).with_name('bench.cobs').read_bytes()
        cls.parts=[p+b'\0' for p in cls.data.split(b'\0') if p]
        cls.start=next(i for i,p in enumerate(cls.parts) if unframe(p)[6]==6)
    def test_chunks(self):
        s=Stream();frames=[]
        for i in range(0,len(self.data),231):frames.extend(s.feed(self.data[i:i+231]))
        self.assertEqual((s.errors,s.gaps,len(frames),sum(x['boundary'] for x in frames)),(0,0,600,6))
    def test_corrupt(self):
        x=self.parts.copy();i=self.start+3;p=bytearray(x[i]);p[-3]^=4;x[i]=bytes(p)
        s=Stream();frames=list(s.feed(b''.join(x)))
        self.assertEqual(len(frames),599)
        self.assertTrue(frames[3]['boundary'] and s.errors and s.gaps)
    def test_duplicate(self):
        i=self.start+4;s=Stream();frames=list(s.feed(b''.join(self.parts[:i]+self.parts[i-1:])))
        self.assertEqual((len(frames),s.errors),(600,1))
    def test_limit(self):
        s=Stream();frames=list(s.feed(b'X'*4800+b'\0'+self.data))
        self.assertEqual((len(frames),s.errors),(600,1))
if __name__=='__main__':unittest.main()
