#!/usr/bin/env python3
"""Read-only bench UDP monitor. Not the production PC-006 protocol."""
import argparse
import socket
import struct
import time
import zlib

MAGIC = b"\xd3\x6c\x9a\x15\x77\xe8\x42\xb0"

def synthetic_plane(seq):
    seq &= 0xffffffff
    p = bytearray(MAGIC + struct.pack(">II", seq, seq ^ 0xffffffff))
    x = seq ^ 0x6d2b79f5
    for _ in range(16, 508):
        x ^= (x << 13) & 0xffffffff
        x ^= x >> 17
        x ^= (x << 5) & 0xffffffff
        p.append(x >> 24)
    p.extend(struct.pack(">I", zlib.crc32(p)))
    return bytes(p)

def decode(data):
    if len(data) != 524 or data[:4] != b"C6LB":
        raise ValueError("invalid header or length")
    seq, crc = struct.unpack_from(">II", data, 4)
    pixels = data[12:]
    if zlib.crc32(pixels) != crc or pixels != synthetic_plane(seq):
        raise ValueError("invalid CRC or deterministic payload")
    return seq

class Stats:
    def __init__(self):
        self.valid = self.bad = self.lost = self.duplicates = self.backwards = 0
        self.first = self.last = None

    def ingest(self, data):
        try:
            seq = decode(data)
        except ValueError:
            self.bad += 1
            return
        self.valid += 1
        if self.last is None:
            self.first = self.last = seq
            return
        delta = (seq - self.last) & 0xffffffff
        if delta == 0:
            self.duplicates += 1
        elif delta >= 0x80000000:
            self.backwards += 1
        else:
            self.lost += delta - 1  # apparent gaps; reordering is reported separately
            self.last = seq

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--bind", default="0.0.0.0")
    p.add_argument("--port", type=int, default=9876)
    args = p.parse_args()
    stats = Stats()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind((args.bind, args.port))
        s.settimeout(0.5)
        start = last = time.monotonic()
        print(f"Listening on {args.bind}:{args.port}; one generator run per invocation", flush=True)
        try:
            while True:
                try:
                    data, _ = s.recvfrom(2048)
                    stats.ingest(data)
                except socket.timeout:
                    pass
                now = time.monotonic()
                if now - last >= 1:
                    print(f"{vars(stats)} rate={stats.valid/(now-start):.1f}/s", flush=True)
                    last = now
        except KeyboardInterrupt:
            print(vars(stats))
if __name__ == "__main__":
    main()
