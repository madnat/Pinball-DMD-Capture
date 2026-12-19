import struct
import sys
import unittest
import zlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from udp_listener import synthetic_plane, decode, Stats

def packet(seq):
    p = synthetic_plane(seq)
    return b"C6LB" + struct.pack(">II", seq, zlib.crc32(p)) + p

class TestUdp(unittest.TestCase):
    def test_vector(self):
        p = synthetic_plane(0)
        self.assertEqual(len(p),512)
        self.assertEqual(decode(packet(0)),0)
        self.assertEqual(p[8:16], bytes.fromhex("00000000ffffffff"))
    def test_corruption(self):
        d = bytearray(packet(0));d[55] ^= 1
        with self.assertRaises(ValueError): decode(d)
        # A recalculated transport CRC cannot conceal wrong synthetic content.
        struct.pack_into(">I",d,8,zlib.crc32(d[12:]))
        with self.assertRaises(ValueError): decode(d)
    def test_sequence(self):
        s = Stats()
        for seq in (0,1,4,4,3,5):s.ingest(packet(seq))
        s.ingest(b"bad")
        self.assertEqual((s.valid,s.lost,s.duplicates,s.backwards,s.bad,s.last),(6,2,1,1,1,5))
    def test_wrap(self):
        s=Stats();s.ingest(packet(0xffffffff));s.ingest(packet(0))
        self.assertEqual((s.valid,s.lost,s.backwards),(2,0,0))
