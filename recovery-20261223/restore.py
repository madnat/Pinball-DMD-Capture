"""Decrypt the recovery archive into a new file. Requires cryptography."""
import hashlib
from pathlib import Path
import sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

key = Path(sys.argv[1]).read_bytes()
blob = Path(__file__).with_name("snapshot.000").read_bytes()
data = AESGCM(key).decrypt(blob[:12], blob[12:], None)
if hashlib.sha256(data).hexdigest() != "ca8c68bffd542d2843fc3336f268ad89f57431858e02b305c0da8df317690c68":
    raise ValueError("Unexpected archive digest")
with Path("snapshot.tar.gz").open("xb") as output:
    output.write(data)
