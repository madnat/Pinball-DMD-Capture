#!/usr/bin/env python3
"""Save provisional WPC marker-candidate datagrams as JSONL, not validated frames."""
import argparse
import json
import socket
import struct
import time
import zlib

def decode(data):
    if len(data)!=524 or data[:4]!=b"C6RA":
        raise ValueError("invalid raw candidate")
    seq, crc=struct.unpack_from(">II",data,4)
    pixels=data[12:]
    if zlib.crc32(pixels)!=crc:
        raise ValueError("CRC mismatch")
    return {"marker_seq":seq,"crc32":f"{crc:08x}","format":"mono1_candidate_msb",
            "validated":False,"pixels_hex":pixels.hex(),"receive_ns":time.time_ns()}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("output")
    p.add_argument("--bind",default="0.0.0.0")
    p.add_argument("--port",type=int,default=9876)
    args=p.parse_args()
    count=bad=0
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s,open(args.output,"x",encoding="utf-8") as f:
        s.bind((args.bind,args.port))
        s.settimeout(1)
        print("Capturing unvalidated WPC candidates. Ctrl-C to stop.",flush=True)
        try:
            while True:
                try:
                    data,_=s.recvfrom(2048)
                except socket.timeout:
                    continue
                try:
                    record=decode(data)
                except ValueError:
                    bad+=1
                    continue
                f.write(json.dumps(record,separators=(",",":"))+"\n")
                count+=1
                if count%122==0:
                    f.flush()
                    print(f"candidate_frames={count} bad_packets={bad}",flush=True)
        except KeyboardInterrupt:
            print(f"candidate_frames={count} bad_packets={bad}")
if __name__=="__main__":
    main()
