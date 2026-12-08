import unittest
from power_compare import Tasmota, RelayError, summarize, drain_terminal

class RelayTests(unittest.TestCase):
    def test_readonly_query(self):
        commands=[]
        def request(cmd): commands.append(cmd);return {'POWER':'ON'}
        self.assertEqual(Tasmota('unused',request=request).query(),'ON')
        self.assertEqual(commands,['Power'])
    def test_lost_write_reads_back_without_retry(self):
        commands=[]
        def request(cmd):
            commands.append(cmd)
            if cmd!='Power': raise TimeoutError('lost response')
            return {'POWER':'OFF'}
        Tasmota('unused',request=request).set('OFF')
        self.assertEqual(commands,['Power OFF','Power'])
    def test_unverified_state_stops(self):
        with self.assertRaises(RelayError):
            Tasmota('unused',request=lambda cmd:{'POWER':'ON'}).set('OFF')
        with self.assertRaises(RelayError):
            Tasmota('unused',request=lambda cmd:{}).query()
    def test_no_toggle(self):
        with self.assertRaises(ValueError): Tasmota('unused').set('TOGGLE')
    def test_timing_wrap(self):
        raw='CONT FIRST_HANDOVER transaction=1 outcome=FAIL cyclesPerUs=240 deadlineStartCycle=4294967280 callbackEntryCycle=224 generationSampleCycle=464 callbackSeen=1\nCONT STATUS frames=0 gray=0 Errors=1 maxReopen=0\n'
        report=summarize(raw)
        self.assertEqual(report['callback_entry_us'],1)
        self.assertEqual(report['task_observation_us'],2)
        self.assertEqual(report['capture_errors'],1)
    def test_unseen_callback_not_zero_latency(self):
        raw='CONT HANDOVER_FAIL transaction=1 callbackSeen=0 callbackEntryCycle=0 deadlineStartCycle=100 generationSampleCycle=24100 cyclesPerUs=240\n'
        self.assertIsNone(summarize(raw)['callback_entry_us'])

    def test_terminal_drain_keeps_reading_without_reset(self):
        class FakeCapture:
            calls=0
            def poll(self): self.calls+=1
        capture=FakeCapture()
        ticks=iter([0,0,1,2,3])
        drain_terminal(capture,seconds=3,clock=lambda:next(ticks))
        self.assertEqual(capture.calls,3)
