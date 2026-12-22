// Host regression for the two-phase PCNT snapshot. Simulate each ISR read
// between 0.25 and 20 us after the edge on two complete strict scans.
#include "c6/main/wave.h"
#include <cassert>
#include <cstdio>
int main(){
    unsigned char buf[wave::capacity],pixels[1024]={};
    unsigned n=2*wave::render(buf,pixels,true);
    for(unsigned lag=1;lag<=80;lag++){
        unsigned dh=0,dl=0,rh=0,rl=0,prev=0,sd=0,sr=0;
        unsigned liveRows=0,liveDots=0;
        for(unsigned t=0;t<2*n;t++){
            unsigned k=t%n,s=(buf[k/2]>>(4*(k%2)))&15;
            if((s&1)&&!(prev&1))++((s&4)?dh:dl);
            if((s&8)&&!(prev&8))++((s&4)?rh:rl);
            if(k==1558+lag){sd=dh;sr=rh;}
            if(t==n+lag){
                assert(sd+dl==8448&&sr+rl==33&&sr==1);
                liveRows=rh+rl;liveDots=dh+dl;
            }
            prev=s;
        }
        if(lag==4||lag==16||lag==80)
            printf("Delay %.2f us, live %u rows %u clocks, split 33 rows 8448 clocks\n",lag/4.,liveRows,liveDots);
    }
}
