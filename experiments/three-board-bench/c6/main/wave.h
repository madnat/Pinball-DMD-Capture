#pragma once
#include <stdint.h>
#include <string.h>
// Four GPIO levels per 250 ns sample, earlier sample in low nibble.
// Bits 0..3 correspond to DOTCLK, SDATA, RDATA, RCLK.
namespace wave {
constexpr unsigned capacity=25800;
static inline void level(uint8_t *dst,unsigned a,unsigned b,uint8_t mask){
    if(a>=b)return;
    if(a&1){dst[a/2]|=mask<<4;++a;}
    for(;a+1<b;a+=2)dst[a/2]|=mask*17;
    if(a<b)dst[a/2]|=mask;
}
static inline unsigned render(uint8_t *dst,const uint8_t *pixels,bool white,unsigned guard=0){
    // guard is an optional offset in quarter-microsecond ticks.
    unsigned bytes=white?25712+guard/2:25608;
    memset(dst,0,bytes);
    level(dst,0,white?1558:1554,4);
    if(!white)level(dst,0,1553,8);
    for(unsigned y=0;y<(white?33u:32u);++y){
        unsigned base=white?guard+(y*155835+50)/100:(y*156809+50)/100;
        unsigned rise=base+(white?4:2593);
        level(dst,rise,rise+(white?526:528)>2*bytes?2*bytes:rise+(white?526:528),8);
        for(unsigned z=0;z<2;++z){
            unsigned start=base+(white?(z?537:13):(z?1556:1026));
            for(unsigned i=0;i<128;++i){
                // 127.54 and 255.08 us for the two Whitestar bursts.
                unsigned a=start+(white?(i*(z?7971:3986)+500)/1000:i*(z?8:4));
                unsigned end=start+(white?((i+1)*(z?7971:3986)+500)/1000:(i+1)*(z?8:4));
                // Data changes while the clock is low, stable at falling edge.
                if(y<32&&(pixels[y*32+z*16+i/8]&(128u>>(i%8))))
                    level(dst,a-1,end-1,2);
                level(dst,a,a+(end-a)/2,1);
            }
        }
    }
    return bytes;
}
}
