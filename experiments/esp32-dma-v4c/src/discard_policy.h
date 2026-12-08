#pragma once
#include <stdint.h>
namespace discard_compare {
enum class Variant : unsigned { Unselected, Control, DiscardFirst };
constexpr Variant variant(char command) {
    return command=='C'?Variant::Control:(command=='D'?Variant::DiscardFirst:Variant::Unselected);
}
constexpr const char *name(Variant value) {
    return value==Variant::Control?"CONTROL":(value==Variant::DiscardFirst?"DISCARD_FIRST":"UNSELECTED");
}
struct State {
    bool consumed=false,triggered=false,reclaimed=false;
    unsigned candidates=0,bytes=0;
    const char *disposition="NOT_REACHED";
    void natural(Variant selected,uint32_t candidate,const char *reason) {
        if(candidate!=1 || consumed)return;
        consumed=true;disposition=selected==Variant::DiscardFirst?reason:"CONTROL";
    }
    bool trigger(Variant selected,uint32_t candidate,bool validated) {
        if(selected!=Variant::DiscardFirst) {if(selected==Variant::Control)disposition="CONTROL";return false;}
        if(consumed || candidate!=1 || !validated)return false;
        consumed=triggered=true;disposition="TRIGGERED";return true;
    }
    bool mayPublish(uint32_t candidate) const {return !(triggered && candidate==1);}
    void completed() {reclaimed=true;candidates=1;bytes=512;disposition="RECLAIMED_AND_REALIGNED_PENDING";}
};
constexpr bool ownedCompletion(bool exact,bool owned,bool user,uint32_t bits) {
    return exact && owned && user && bits==4096;
}
constexpr bool nextSafe(uint32_t oldGeneration,uint32_t generation,bool different,bool owned,bool user) {
    return uint32_t(generation-oldGeneration)==1 && different && owned && user;
}
}
