#pragma once
#include <cstring>
// Policy uses observed row intervals only, independent of pattern or test order.
// Integer microseconds, remove the longest interval before estimating the baseline.
static inline const char *timing_family(unsigned sum,unsigned longest,unsigned intervals){
    if(intervals<30 || intervals>33 || sum<=longest)return "ROW2";
    unsigned mean=(sum-longest)/(intervals-1);
    if(mean<355||mean>470)return "ROW2";
    if(longest>=mean+205 && longest<=mean+325)return "LONG32";
    if(longest<=mean+65)return "EVEN";
    return "ROW2";
}

// A transient delay is not a new machine. Keep raw votes visible.
// Reset immediately at a geometry change, or after three conflicting scans.
struct TimingLock {
    const char *stable=nullptr,*candidate=nullptr;
    unsigned count=0,rows=0;
    const char *step(const char *raw,unsigned current){
        if(!stable||rows!=current){stable=raw;rows=current;count=0;return stable;}
        if(!strcmp(raw,stable)){count=0;return stable;}
        if(!count||strcmp(raw,candidate)){candidate=raw;count=0;}
        if(++count>=3){stable=raw;count=0;}
        return stable;
    }
};

// A stretched row can straddle RDATA. In that case the leading delay,
// measured from RDATA, carries the distinction the internal intervals lack.
static inline const char *marked_family(unsigned sum,unsigned longest,unsigned intervals,unsigned delay){
    const char *basic=timing_family(sum,longest,intervals);
    if(intervals==31 && delay>=575 && delay<=760 && strcmp(basic,"ROW2"))return "LONG32";
    if(intervals==31 && !strcmp(basic,"LONG32"))return basic;
    if(intervals==32 && delay<=100 && !strcmp(basic,"EVEN"))return basic;
    return "ROW2";
}
