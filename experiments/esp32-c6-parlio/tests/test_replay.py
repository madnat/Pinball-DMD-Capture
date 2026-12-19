import sys
import tempfile
import unittest
import json
import zlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import prepare_replay as r

class Replay(unittest.TestCase):
    def test_gray(self):
        gray=bytes([0,1,2,3])*1024
        planes=list(r.gray_planes(gray))
        for i,level in enumerate(gray):
            self.assertEqual(level,sum(bool(p[i//8]&(0x80>>(i%8))) for p in planes))
    def test_bin_and_header(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"in.bin";p.write_bytes(bytes(512)+bytes([255])*512)
            data=r.load_planes(p,"plane-bin")
            h=Path(d)/"local.h";r.write_header(data,h)
            self.assertEqual(h.read_text().count("0x"),1024)
            p.write_bytes(b"x")
            with self.assertRaises(ValueError):r.load_planes(p,"plane-bin")
    def test_jsonl(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"in.jsonl";raw=bytes([31])*512
            obj={"format":"mono1_candidate_msb","marker_seq":4,"pixels_hex":raw.hex(),"crc32":f"{zlib.crc32(raw):08x}"}
            p.write_text(json.dumps(obj)+"\n")
            self.assertEqual(r.load_planes(p,"jsonl"),raw)
            p.write_text(json.dumps(obj)+"\n"+json.dumps(obj)+"\n")
            with self.assertRaises(ValueError):r.load_planes(p,"jsonl")
            obj["crc32"]="00000000";p.write_text(json.dumps(obj)+"\n")
            with self.assertRaises(ValueError):r.load_planes(p,"jsonl")
    def test_limits(self):
        for data in (b"",b"x",bytes(r.MAX_BYTES+512)):
            with self.assertRaises(ValueError):r.validate(data)
        with self.assertRaises(ValueError):list(r.gray_planes(bytes([4])*4096))
if __name__=="__main__":
    unittest.main()
