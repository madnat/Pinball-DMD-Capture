#include "patterns.h"
namespace lab {
static void set(Plane &p,unsigned x,unsigned y){
    unsigned i=y*128+x;p[i/8]|=uint8_t(0x80u>>(i%8));
}
// Each geometry holds for three refreshes. Walking dot advances each group.
Plane diagnostic_plane(uint32_t seq){
    Plane p{};const uint32_t f=seq/3;
    for(unsigned y=0;y<32;++y)for(unsigned x=0;x<128;++x){
        bool lit=false;
        switch(f%8){
        case 0:lit=false;break;
        case 1:lit=true;break;
        case 2:lit=x==0;break;
        case 3:lit=y==0;break;
        case 4:lit=((x/8+y/8)%2)==0;break;
        case 5:lit=x==127||y==31;break;
        case 6:lit=(y*128+x)==((f/8)%4096);break;
        case 7:lit=x==y||x==127-y;break;
        }
        if(lit)set(p,x,y);
    }
    return p;
}
Gray grayscale_image(uint32_t frame){
    Gray g{};
    for(unsigned y=0;y<32;++y)for(unsigned x=0;x<128;++x){
        g[y*128+x]=uint8_t(((x/32)+(frame%4)+(y>=16?1:0))%4);
    }
    return g;
}
Plane grayscale_plane(uint32_t seq){
    auto g=grayscale_image(seq/3);Plane p{};
    // Equal-duration threshold planes: sum of three reproduces intensity 0..3.
    for(unsigned i=0;i<pixels;++i)if(g[i]>seq%3)p[i/8]|=uint8_t(0x80u>>(i%8));
    return p;
}
}
