#pragma once
#include <stdint.h>
#include <string.h>
inline const uint8_t *glyph(char c) {
 static const uint8_t font[][7]={
 {31,4,4,4,4,4,4},{14,17,16,23,17,17,14},{14,17,17,17,17,17,14},
 {17,17,17,21,21,21,10},{15,16,16,14,1,1,30},{31,16,16,30,16,16,31},
 {14,17,19,21,25,17,14},{4,12,4,4,4,4,14},{14,17,1,2,4,8,31},
 {30,1,1,14,1,1,30},{2,6,10,18,31,2,2},{31,16,16,30,1,1,30},
 {14,16,16,30,17,17,14},{31,1,2,4,8,8,8},{14,17,17,14,17,17,14},
 {14,17,17,15,1,1,14},{0,0,0,0,0,0,0}};
 unsigned i=16;
 if(c=='T')i=0;else if(c=='G')i=1;else if(c=='O')i=2;else if(c=='W')i=3;else if(c=='S')i=4;else if(c=='E')i=5;else if(c>='0'&&c<='9')i=6+c-'0';
 return font[i];
}
inline void text(uint8_t *p,int x,int y,const char *s) {
 for(;*s && x<123;++s,x+=6){const auto *g=glyph(*s);for(int r=0;r<7;++r)for(int c=0;c<5;++c)if(g[r]&(1<<(4-c)))p[(y+r)*128+x+c]=3;}
}
inline void pattern(uint8_t *p,uint32_t frame) {
 memset(p,0,4096);text(p,3,2,"TTGO WS TEST");
 char digits[7];uint32_t n=frame%1000000;for(int i=5;i>=0;--i){digits[i]='0'+n%10;n/=10;}digits[6]=0;text(p,89,2,digits);
 for(int y=12;y<27;++y)for(int x=0;x<128;++x)p[y*128+x]=x/32;
 for(int y=11;y<28;++y)p[y*128+frame%128]=3;
 for(int x=0;x<128;++x)p[30*128+x]=((x/4+frame/4)&1)?3:0;
}
