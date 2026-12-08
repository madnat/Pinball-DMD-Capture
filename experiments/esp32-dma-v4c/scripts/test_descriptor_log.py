import unittest
from analyse_descriptor_log import callback_bounds,analyse
class DescriptorTests(unittest.TestCase):
    def test_same_core_wrap_bounds(self):
        r=dict(core=1,anchorBefore=10,anchorAfter=34,commonUs=100)
        self.assertEqual(callback_bounds(r,2**32-230,240,1,True),[98.9,100.0])
    def test_cross_core_and_unknown_age_rejected(self):
        r=dict(core=0,anchorBefore=250,anchorAfter=274,commonUs=100)
        self.assertIsNone(callback_bounds(r,10,240,1,True))
        r['core']=1
        self.assertIsNone(callback_bounds(r,10,240,1,False))
    def test_missing_trace_unverified(self):
        self.assertFalse(analyse('CONT FATAL reason=error')['verified'])
    def test_descriptor_queue_association_and_signed_overlap(self):
        text='''DESC TRACE begin capacityPerCore=48 isrCore=1 cyclesPerUs=240 commonClock=esp_timer_us
DESC kind=QUEUE core=0 index=0 descriptor=00001000 next=00000000 generation=0 nextGeneration=1 candidate=0 transaction=0 commonUs=10 anchorBefore=10 anchorAfter=20 a=10 b=20 c=0 d=5 e=0
DESC kind=QUEUE core=1 index=0 descriptor=00002000 next=00000000 generation=0 nextGeneration=0 candidate=0 transaction=0 commonUs=1 anchorBefore=1 anchorAfter=2 a=1 b=2 c=0 d=1 e=0
DESC kind=STARTUP_ARMED core=1 index=1 descriptor=00001000 next=00000000 generation=1 nextGeneration=0 candidate=0 transaction=0 commonUs=13 anchorBefore=1000 anchorAfter=1024 a=1000 b=0 c=0 d=0 e=0
DESC kind=ALIGNED core=1 index=2 descriptor=00001000 next=00000000 generation=1 nextGeneration=0 candidate=1 transaction=1 commonUs=30000000 anchorBefore=2000 anchorAfter=2024 a=1000 b=0 c=0 d=0 e=0
DESC TRACE core=0 count=1 lost=0
DESC TRACE core=1 count=3 lost=0
DESC TRACE end
'''
        result=analyse(text)
        self.assertTrue(result['verified'])
        a=result['alignments'][0]
        self.assertEqual(a['queue_core'],0)
        self.assertLess(a['queue_return_to_callback_us_bounds'][1],0)
        self.assertGreater(a['armed_to_alignment_snapshot_us_bounds'][0],29999900)
