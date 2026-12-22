import unittest
from pathlib import Path
from live import receive
from codec import serial_frame
from stream import Stream,unframe,packet
class Chunks:
    def __init__(self,data):self.data=memoryview(data)
    def recv(self,n):
        n=min(67,n)
        block=self.data[:n]; self.data=self.data[n:]
        return block
class Tests(unittest.TestCase):
    def test_fragmentation(self):
        data=Path(__file__).with_name('bench.cobs').read_bytes()
        records=[unframe(x+b'\0') for x in data.split(b'\0') if x]
        source=receive(Chunks(b''.join(records)))
        s=Stream()
        frames=0
        for r in records:
            raw=next(source)
            self.assertEqual(r,raw)
            if s.accept(*packet(raw)):frames+=1
        self.assertEqual((frames,s.gaps,s.errors),(600,0,0))
        self.assertRaises(EOFError,next,source)
    def test_bounds(self):
        self.assertRaises(ValueError,next,receive(Chunks(b'PCAP\1\1'+b'\xff'*82)))
        self.assertRaises(EOFError,next,receive(Chunks(b'PCAP')))
if __name__=='__main__':unittest.main()
