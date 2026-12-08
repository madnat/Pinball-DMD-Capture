import pathlib, subprocess, tempfile, unittest
class GateTest(unittest.TestCase):
 def test_stable_capture_and_restarts(self):
  source = r"""
#include <cassert>
#include "stream_gate.h"
int main() {
 StreamGate g;
 for(int i=0;i<20;++i) assert(!g.offer(1,0));
 for(int i=1;i<8;++i) assert(!g.offer(1,1));
 assert(g.offer(1,1)); assert(g.offer(1,1));
 assert(!g.offer(2,1)); // recovery invalidates settling
 for(int i=2;i<8;++i) assert(!g.offer(2,1));
 assert(g.offer(2,1));
 assert(!g.offer(2,2)); // reconnect also settles again
 assert(!g.offer(2,0));
 assert(!g.offer(2,2)); assert(g.count==1);
}
"""
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d);(p/'test.cpp').write_text(source)
   subprocess.run(['clang++','-std=c++11','-I',str(pathlib.Path(__file__).resolve().parents[1]/'src'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
   subprocess.run([str(p/'test')],check=True)
