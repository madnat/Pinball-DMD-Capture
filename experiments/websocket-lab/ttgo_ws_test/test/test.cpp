#include "pattern.h"
#include "dmd_ws_protocol.h"
#include <assert.h>
int main(){uint8_t p[4096],q[4096],wire[dmd_ws::frameBytes];pattern(p,0);pattern(q,1);assert(memcmp(p,q,4096)!=0);for(auto v:p)assert(v<4);assert(p[15*128+40]==1);assert(p[15*128+80]==2);assert(p[15*128+110]==3);dmd_ws::gray2(wire,p,123);assert(!memcmp(wire,"gray2Planes",12));assert(wire[12]==123);for(unsigned i=0;i<4096;i++){unsigned b=i/8,k=i%8;unsigned decoded=((wire[dmd_ws::frameHeaderBytes+b]>>k)&1)|(((wire[dmd_ws::frameHeaderBytes+512+b]>>k)&1)<<1);assert(decoded==p[i]);}}
