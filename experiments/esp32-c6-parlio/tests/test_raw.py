import struct
import sys
import unittest
import zlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from raw_listener import decode
class TestRaw(unittest.TestCase):
    def test_raw(self):
        b=bytes(512)
        d=b"C6RA"+struct.pack(">II",1,zlib.crc32(b))+b
        r=decode(d)
        self.assertEqual(r["crc32"],"b2aa7578")
        self.assertFalse(r["validated"])
        self.assertEqual(bytes.fromhex(r["pixels_hex"]),b)
        with self.assertRaises(ValueError):decode(d[:-1])
        with self.assertRaises(ValueError):decode(d[:-1]+b"\1")
        with self.assertRaises(ValueError):decode(b"C6LB"+d[4:])
