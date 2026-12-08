from pathlib import Path
import subprocess,tempfile,unittest
from power_compare import variant_command,finish_off,Tasmota
from compare_discard import TRIAL_PLAN,blocker
class DiscardCompareTests(unittest.TestCase):
    def test_exact_firmware_policy(self):
        source=r'''
#include "discard_policy.h"
#include <assert.h>
using namespace discard_compare;
int main(){
 assert(variant('C')==Variant::Control);assert(variant('D')==Variant::DiscardFirst);assert(variant('A')==Variant::Unselected);
 State control;assert(!control.trigger(Variant::Control,1,true));assert(control.mayPublish(1));
 State a;assert(!a.trigger(Variant::DiscardFirst,2,true));assert(!a.trigger(Variant::DiscardFirst,1,false));
 assert(a.trigger(Variant::DiscardFirst,1,true));assert(!a.trigger(Variant::DiscardFirst,1,true));assert(!a.trigger(Variant::DiscardFirst,2,true));
 assert(!a.mayPublish(1));assert(a.mayPublish(2));assert(!a.reclaimed);assert(a.bytes==0);a.completed();assert(a.bytes==512 && a.candidates==1 && a.reclaimed);
 State natural;natural.natural(Variant::DiscardFirst,1,"NATURAL");assert(!natural.trigger(Variant::DiscardFirst,1,true));assert(!natural.trigger(Variant::DiscardFirst,2,true));assert(!natural.triggered && natural.bytes==0);
 assert(ownedCompletion(true,true,true,4096));assert(!ownedCompletion(false,true,true,4096));assert(!ownedCompletion(true,false,true,4096));assert(!ownedCompletion(true,true,false,4096));assert(!ownedCompletion(true,true,true,4095));
 assert(nextSafe(1,2,true,true,true));assert(nextSafe(0xffffffff,0,true,true,true));
 assert(!nextSafe(1,1,true,true,true));assert(!nextSafe(1,3,true,true,true));assert(!nextSafe(1,2,false,true,true));assert(!nextSafe(1,2,true,false,true));assert(!nextSafe(1,2,true,true,false));
}
'''
        with tempfile.TemporaryDirectory() as directory:
            d=Path(directory);(d/'test.cpp').write_text(source)
            subprocess.run(['/usr/bin/clang++','-std=c++11','-I',str(Path(__file__).resolve().parents[1]/'src'),str(d/'test.cpp'),'-o',str(d/'test')],check=True,capture_output=True)
            subprocess.run([str(d/'test')],check=True,capture_output=True)
    def test_alternation(self):
        self.assertEqual(TRIAL_PLAN,[('CONTROL',1),('DISCARD_FIRST',1),('CONTROL',2),('DISCARD_FIRST',2),('CONTROL',3),('DISCARD_FIRST',3)])
    def test_variant_commands(self):
        self.assertEqual(variant_command('CONTROL'),'C');self.assertEqual(variant_command('DISCARD_FIRST'),'D')
        with self.assertRaises(ValueError):variant_command('UNKNOWN')
    def test_explicit_final_off_even_initial_on(self):
        commands=[]
        def request(cmd):commands.append(cmd);return {'POWER':'OFF'}
        self.assertEqual(finish_off(Tasmota('unused',request=request)),'OFF')
        self.assertEqual(commands,['Power OFF','Power','Power'])
    def test_failures_and_missing_prerequisites(self):
        self.assertIsNone(blocker(dict(outcome='FATAL',fatal='CONT FATAL SPI setup callback observed too late',core1_aligned='yes')))
        self.assertIn('ownership',blocker(dict(outcome='FATAL',fatal='DMA ownership unsafe',core1_aligned='yes')))
        self.assertIsNotNone(blocker(dict(outcome='FATAL',panic=True)))
        self.assertIsNotNone(blocker(dict(outcome='INCOMPLETE')))
        self.assertIsNotNone(blocker(dict(outcome='FATAL',fatal='other')))
