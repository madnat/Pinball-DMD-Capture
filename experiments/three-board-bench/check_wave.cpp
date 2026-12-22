#include "c6/main/wave.h"
#include <cassert>
#include <cstdio>
#include <vector>
#include "c6/main/raster.hpp"
int main(){
    for(int profile=0;profile<3;profile++)for(int f=0;f<100;f++){
        bool w=profile!=0;
        uint8_t dst[wave::capacity];
        const auto p=row2+f*1024;
        unsigned n=wave::render(dst,p,w,profile==2?64:0)*2;
        std::vector<unsigned> clk,row;
        unsigned prev=w?0:8,high=0,overlap=0,fall=0;
        for(unsigned t=0;t<n;t++){
            unsigned s=(dst[t/2]>>(4*(t%2)))&15;
            if((s&1)&&!(prev&1))clk.push_back(t);
            if((s&8)&&!(prev&8)){row.push_back(t);overlap+=!!(s&4);}
            if(!(s&1)&&(prev&1)){
                bool bit=fall<8192 && (p[fall/8]&(128>>(fall%8)));
                assert(bit==bool(s&2));++fall;
            }
            high+=!!(s&4);prev=s;
        }
        assert(row.size()==32+w&&clk.size()==row.size()*256&&fall==clk.size()&&overlap==w);
        if(!f)printf("%s frame %.2f us row %.3f us lead %.2f us high %.2f us overlap %u dots %zu MHz %.5f %.5f\n",w?"Playboy":"Rocky",n/4.,(row.back()-row.front())/4./(row.size()-1),row.front()/4.,high/4.,overlap,clk.size(),508./(clk[127]-clk[0]),508./(clk[255]-clk[128]));
    }
}
