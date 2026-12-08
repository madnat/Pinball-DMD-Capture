from pathlib import Path
import subprocess,tempfile,unittest
from startup_gpio import is_panic
class StartupGpioTests(unittest.TestCase):
    def test_register_decode_and_counter_wrap(self):
        source=r'''
#include "startup_gpio_decode.h"
#include <assert.h>
int main(){
 using namespace startup_gpio;
 assert(type(1<<7)==1);assert(enable(1<<13)==1);assert(enable(4<<13)==4);
 assert(type(0)==0 && enable(0)==0);assert(type(5<<7)==5);
 assert(delta(3,0xfffffffe)==5);assert(relevant(25) && relevant(33));assert(!relevant(1));
}
'''
        with tempfile.TemporaryDirectory() as temporary:
            d=Path(temporary);(d/'test.cpp').write_text(source)
            subprocess.run(['/usr/bin/clang++','-std=c++11','-I',str(Path(__file__).resolve().parents[1]/'src'),str(d/'test.cpp'),'-o',str(d/'test')],check=True,capture_output=True)
            subprocess.run([str(d/'test')],check=True,capture_output=True)
    def test_panic_detection_in_interleaved_status(self):
        self.assertTrue(is_panic("CONT STATUS state=WAITING Guru Meditation Error: Core 1 panic'ed"))
        self.assertTrue(is_panic('Interrupt wdt timeout on CPU1'))
        self.assertFalse(is_panic('WS STATUS wifi=0 ready=0'))
    def test_measurement_header_has_no_clear_or_configuration_write(self):
        source=(Path(__file__).resolve().parents[1]/'src/startup_gpio.h').read_text()
        self.assertNotIn('_w1tc',source);self.assertNotIn('_w1ts',source)
        self.assertNotIn('gpio_set_',source);self.assertNotIn('detachInterrupt',source)
        isr=source[source.index('void startupRowProbe'):source.index('struct StartupGpioStage')]
        for forbidden in ('Serial','malloc','printf','delay','gpio_get_','portENTER_CRITICAL','esp_timer_get_time'):
            self.assertNotIn(forbidden,isr)
