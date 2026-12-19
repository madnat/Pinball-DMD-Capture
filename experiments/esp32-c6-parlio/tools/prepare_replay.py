#!/usr/bin/env python3
"""Prepare a local, bounded C6 replay header: no game artwork is distributed."""
import argparse
import hashlib
import json
from pathlib import Path
import zlib

PLANE = 512
PIXELS = 4096
MAX_BYTES = 512 * 1024

def gray_planes(gray):
    if len(gray) != PIXELS or any(x > 3 for x in gray):
        raise ValueError("gray8 frame must be 4096 intensity bytes in range 0..3")
    for threshold in range(3):
        out = bytearray(PLANE)
        for i, level in enumerate(gray):
            if level > threshold:
                out[i//8] |= 0x80 >> (i%8)
        yield bytes(out)

def load_planes(path, fmt):
    if fmt == "jsonl":
        planes = []
        previous = None
        with path.open() as f:
            for line in f:
                obj = json.loads(line)
                if obj.get("format") not in ("mono1", "mono1_candidate_msb"):
                    raise ValueError("JSONL requires mono1 or mono1_candidate_msb")
                seq = int(obj["marker_seq"])
                if previous is not None and seq != previous + 1:
                    raise ValueError("non-contiguous marker sequence")
                previous = seq
                p = bytes.fromhex(obj["pixels_hex"])
                if len(p) != PLANE or zlib.crc32(p) != int(obj["crc32"], 16):
                    raise ValueError("bad candidate size or CRC")
                planes.append(p)
                if len(planes)*PLANE > MAX_BYTES:
                    raise ValueError("input exceeds replay size limit")
        data = b"".join(planes)
    else:
        if path.stat().st_size > MAX_BYTES * 3:
            raise ValueError("input exceeds replay size limit")
        raw = path.read_bytes()
        if fmt == "plane-bin":
            data = raw
        elif fmt == "gray8-bin":
            if len(raw)%PIXELS:
                raise ValueError("partial grayscale frame")
            data = b"".join(p for i in range(0,len(raw),PIXELS)
                            for p in gray_planes(raw[i:i+PIXELS]))
        else:
            raise ValueError("unknown replay input format")
    return validate(data)

def validate(data):
    if not data or len(data)%PLANE or len(data)>MAX_BYTES:
        raise ValueError("replay requires 1..1024 complete 512-byte planes")
    return data

def write_header(data, output):
    validate(data)
    lines = ["#pragma once", "#include <stdint.h>",
             "// Local replay data: do not commit or redistribute.",
             "static constexpr uint8_t c6_replay_data[] = {"]
    for i in range(0,len(data),16):
        lines.append("    " + ",".join(f"0x{v:02x}" for v in data[i:i+16]) + ",")
    lines.append("};")
    output.write_text("\n".join(lines)+"\n")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", nargs="?", type=Path)
    p.add_argument("--format", choices=["plane-bin","gray8-bin","jsonl"], default="plane-bin")
    p.add_argument("--demo", action="store_true", help="original blank/solid/stripe test planes")
    p.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1]/"main/replay_local.h")
    args = p.parse_args()
    if args.demo == bool(args.input):
        p.error("choose exactly one input file or --demo")
    data = bytes(PLANE)+bytes([255])*PLANE+bytes([0xaa])*PLANE if args.demo else load_planes(args.input,args.format)
    write_header(data,args.output)
    print(f"planes={len(data)//PLANE} bytes={len(data)} sha256={hashlib.sha256(data).hexdigest()}")
if __name__ == "__main__":
    main()
