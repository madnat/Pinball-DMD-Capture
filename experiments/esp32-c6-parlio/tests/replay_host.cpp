#include "replay.h"
#include <cassert>
#include <cstdio>
int main(){
    using namespace lab;
    assert(configured_tx_mode()==Mode::Replay&&configured_rx_mode()==Mode::Replay);
    assert(replay_count()==3);
    Plane out{},expected{};
    assert(mode_plane(Mode::Replay,0,out)&&out==expected);
    expected.fill(255);assert(mode_plane(Mode::Replay,1,out)&&out==expected);
    expected.fill(0xaa);assert(mode_plane(Mode::Replay,2,out)&&out==expected);
    expected.fill(0);assert(mode_plane(Mode::Replay,3,out)&&out==expected);
    assert(!mode_plane(Mode::Raw,0,out));
    puts("PASS local replay header, exact bytes and looping");
}
