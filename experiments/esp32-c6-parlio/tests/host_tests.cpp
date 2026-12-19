#include "lab_core.h"
#include "patterns.h"
#include <cassert>
#include <cstdio>
#include <vector>
#include <algorithm>
using namespace lab;
static void append(std::vector<uint8_t>& v,const Plane &p){v.insert(v.end(),p.begin(),p.end());}
static void feed_chunks(BenchScanner &s,const std::vector<uint8_t>& v,size_t chunk){
    for(size_t i=0;i<v.size();i+=chunk)s.feed(v.data()+i,std::min(chunk,v.size()-i));
}
int main(){
    Plane blank{},ones{},mask{};ones.fill(255);mask.fill(255);
    Gray dark{},lit{},shape{};lit.fill(3);shape.fill(1);
    assert(crc32((const uint8_t*)"123456789",9)==0xcbf43926u);
    assert(crc32(blank.data(),blank.size())==0xb2aa7578u);
    assert(serum_crc(dark)==0xc71c0011u);
    assert(pin_mask_crc(ones,blank)==0xb2aa7578u);
    assert(pin_mask_crc(ones,mask)==crc32(ones.data(),ones.size()));
    assert(serum_crc(lit,nullptr,true)==serum_crc(shape));
    assert(serum_crc(lit,&shape)==0); // all excluded
    Gray exclude{};exclude[1]=1;uint8_t expected[4095];std::fill_n(expected,4095,3);
    assert(serum_crc(lit,&exclude)==crc32(expected,sizeof expected));
    for(unsigned i=0;i<256;++i)assert(reverse_bits(reverse_bits(uint8_t(i)))==i);
    assert(reverse_bits(0x80)==1);
    puts("PASS CRC and mask/shape compatibility vectors");

    std::vector<uint8_t> v{0,1,2,0xd3,0x6c,4};
    for(uint32_t i=0;i<3000;++i)append(v,synthetic_plane(i));
    BenchScanner s;feed_chunks(s,v,1536);
    assert(s.stats.valid==3000&&s.stats.gaps==0&&s.stats.corrupt==0&&s.stats.last==2999&&s.stats.skipped_bytes==6);
    puts("PASS 3000 synthetic planes with arbitrary initial offset and DMA chunks");

    v.clear();append(v,synthetic_plane(0));auto bad=synthetic_plane(1);bad[21]^=0x40;append(v,bad);
    append(v,synthetic_plane(3));append(v,synthetic_plane(3));append(v,synthetic_plane(2));append(v,synthetic_plane(4));
    BenchScanner errors;feed_chunks(errors,v,317);
    assert(errors.stats.valid==5&&errors.stats.corrupt==1&&errors.stats.gaps==2&&errors.stats.duplicate==1&&errors.stats.backwards==1&&errors.stats.last==4);
    puts("PASS corruption, dropped planes, duplicate and backward sequence");

    v.clear();append(v,synthetic_plane(5));auto damaged=synthetic_plane(6);v.insert(v.end(),damaged.begin(),damaged.end()-1);
    append(v,synthetic_plane(7));append(v,synthetic_plane(8));
    BenchScanner resync;feed_chunks(resync,v,73);
    assert(resync.stats.valid==3&&resync.stats.gaps==1&&resync.stats.corrupt==1);
    BenchScanner interrupted;auto a=synthetic_plane(0);interrupted.feed(a.data(),200);interrupted.discontinuity();
    auto b=synthetic_plane(1);interrupted.feed(b.data(),512);assert(interrupted.stats.valid==1);
    BenchScanner wrap;v.clear();append(v,synthetic_plane(0xffffffffu));append(v,synthetic_plane(0));feed_chunks(wrap,v,100);
    assert(wrap.stats.valid==2&&wrap.stats.gaps==0&&wrap.stats.backwards==0);
    puts("PASS deletion resync, explicit gap and sequence wrap");

    History h;Plane out{};auto p=synthetic_plane(42);
    // A plane shifted 3 bits, split across byte boundaries and DMA append calls.
    std::array<uint8_t,513> shifted{};
    for(size_t i=0;i<pixels;++i)if(p[i/8]&(0x80>>(i%8)))shifted[(i+3)/8]|=0x80>>((i+3)%8);
    assert(h.append(0,shifted.data(),200));
    assert(h.plane(3,4099,out)==History::Result::Pending);
    assert(h.append(200,shifted.data()+200,313));
    assert(h.plane(3,4099,out)==History::Result::Ready&&out==p);
    assert(h.plane(3,4098,out)==History::Result::Invalid);
    assert(!h.append(1024,blank.data(),512));
    assert(h.plane(3,4099,out)==History::Result::Expired);
    for(size_t i=1536;i<1536+8192;i+=512)assert(h.append(i,blank.data(),512));
    assert(h.plane(1024*8,1536*8,out)==History::Result::Expired);
    puts("PASS marker history: arbitrary bit alignment, pending, discontinuity, expiry");

    Gray g{};GrayDecoder d;Plane p1{},p2{},p3{};p1[0]=0x50;p2[0]=0x30;p3[0]=0x10;
    assert(!d.push(p1,1,g)&&!d.push(p2,2,g)&&d.push(p3,3,g));
    assert(g[0]==0&&g[1]==1&&g[2]==1&&g[3]==3);
    assert(!d.push(p1,4,g));assert(!d.push(p2,6,g));assert(!d.push(p2,7,g));assert(d.push(p2,8,g));
    assert(g[1]==0&&g[2]==3&&g[3]==3);
    puts("PASS grayscale accumulation and gap reset");
    assert(diagnostic_plane(0)==blank&&diagnostic_plane(3)==ones);
    auto vertical=diagnostic_plane(6), horizontal=diagnostic_plane(9);
    for(unsigned y=0;y<32;++y)for(unsigned x=0;x<128;++x){
        auto bit=uint8_t(0x80u>>(x%8));
        assert(bool(vertical[y*16+x/8]&bit)==(x==0));
        assert(bool(horizontal[y*16+x/8]&bit)==(y==0));
    }
    auto checker=diagnostic_plane(12);
    assert(checker[0]==255&&checker[1]==0&&checker[8*16]==0);
    puts("PASS exact diagnostic patterns and orientation");
    GrayDecoder gray_check;
    for(uint32_t i=0;i<120;++i){
        auto plane=grayscale_plane(i);
        bool complete=gray_check.push(plane,i,g);
        assert(complete==(i%3==2));
        if(complete)assert(g==grayscale_image(i/3));
    }
    puts("PASS grayscale generation and round-trip 40 frames");
    return 0;
}
