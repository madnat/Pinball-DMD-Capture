#include "lab_core.h"
#include <algorithm>

namespace lab {
static uint32_t step(uint32_t crc,uint8_t byte) {
    crc ^= byte;
    for(unsigned i=0;i<8;++i) crc=(crc>>1)^(0xedb88320u & (0u-(crc&1u)));
    return crc;
}
uint32_t crc32(const uint8_t *p,size_t n) {
    uint32_t c=0xffffffffu;
    for(size_t i=0;i<n;++i)c=step(c,p[i]);
    return ~c;
}
uint32_t pin_mask_crc(const Plane &p,const Plane &mask) {
    uint32_t c=0xffffffffu;
    for(size_t i=0;i<p.size();++i)c=step(c,p[i]&mask[i]);
    return ~c;
}
uint32_t serum_crc(const Gray &p,const Gray *mask,bool shape) {
    uint32_t c=0xffffffffu;
    for(size_t i=0;i<p.size();++i)if(!mask||(*mask)[i]==0)c=step(c,shape?uint8_t(p[i]!=0):p[i]);
    return ~c;
}
uint8_t reverse_bits(uint8_t x) {
    x=uint8_t((x>>4)|(x<<4)); x=uint8_t(((x&0xcc)>>2)|((x&0x33)<<2));
    return uint8_t(((x&0xaa)>>1)|((x&0x55)<<1));
}
void put_be32(uint8_t *d,uint32_t v){for(int i=0;i<4;++i)d[i]=uint8_t(v>>(24-8*i));}
uint32_t get_be32(const uint8_t *d){return (uint32_t(d[0])<<24)|(uint32_t(d[1])<<16)|(uint32_t(d[2])<<8)|d[3];}
static constexpr uint8_t magic[]={0xd3,0x6c,0x9a,0x15,0x77,0xe8,0x42,0xb0};
Plane synthetic_plane(uint32_t seq){
    Plane p{}; std::copy(std::begin(magic),std::end(magic),p.begin());
    put_be32(p.data()+8,seq); put_be32(p.data()+12,~seq);
    uint32_t x=seq^0x6d2b79f5u;
    for(size_t i=16;i<508;++i){x^=x<<13;x^=x>>17;x^=x<<5;p[i]=uint8_t(x>>24);}
    put_be32(p.data()+508,crc32(p.data(),508));return p;
}
bool verify_synthetic(const Plane &p,uint32_t &seq){
    seq=get_be32(p.data()+8);
    return p==synthetic_plane(seq);
}
void BenchScanner::discontinuity(){stats.skipped_bytes+=used;used=0;}
void BenchScanner::feed(const uint8_t *data,size_t n,PlaneFn fn,void *ctx){
    for(size_t i=0;i<n;++i){
        const uint8_t b=data[i];
        if(used<sizeof magic && b!=magic[used]){
            stats.skipped_bytes+=used;used=0;
            if(b!=magic[0]){++stats.skipped_bytes;continue;}
        }
        candidate[used++]=b;
        if(used!=candidate.size())continue;
        uint32_t seq;
        if(verify_synthetic(candidate,seq)){
            if(have_last){
                uint32_t delta=seq-stats.last;
                if(delta==0)++stats.duplicate;
                else if(delta>=0x80000000u)++stats.backwards;
                else if(delta>1)stats.gaps+=delta-1;
                if(delta>0 && delta<0x80000000u)stats.last=seq;
            }else{stats.last=seq;have_last=true;}
            ++stats.valid;
            if(fn)fn(candidate,seq,ctx);
            used=0;
        }else{
            ++stats.corrupt;
            // Preserve a potential newer magic prefix inside a damaged candidate.
            size_t start=1;
            for(;start<candidate.size();++start){
                size_t len=std::min(sizeof magic,candidate.size()-start);
                if(std::equal(magic,magic+len,candidate.begin()+start))break;
            }
            stats.skipped_bytes+=start;
            used=candidate.size()-start;
            if(used)std::move(candidate.begin()+start,candidate.end(),candidate.begin());
        }
    }
}
void History::reset(uint64_t base){first=next=base;}
bool History::append(uint64_t base,const uint8_t *p,size_t n){
    bool continuous=base==next;
    if(!continuous)reset(base);
    for(size_t i=0;i<n;++i)bytes[next++%capacity]=p[i];
    if(next-first>capacity)first=next-capacity;
    return continuous;
}
History::Result History::plane(uint64_t begin,uint64_t end,Plane &out)const{
    if(end<begin||end-begin!=pixels)return Result::Invalid;
    if(begin/8<first)return Result::Expired;
    if(end/8+(end%8!=0)>next)return Result::Pending;
    out.fill(0);
    for(size_t i=0;i<pixels;++i){
        uint64_t bit=begin+i;
        if(bytes[(bit/8)%capacity]&(0x80u>>(bit%8)))out[i/8]|=uint8_t(0x80u>>(i%8));
    }
    return Result::Ready;
}
void GrayDecoder::gap(){count=0;sum.fill(0);}
bool GrayDecoder::push(const Plane &p,uint64_t seq,Gray &out){
    if(count&&seq!=previous+1)gap();
    previous=seq;
    for(size_t i=0;i<pixels;++i)sum[i]+=uint8_t((p[i/8]>>(7-i%8))&1);
    if(++count<3)return false;
    out=sum;gap();return true;
}
}
