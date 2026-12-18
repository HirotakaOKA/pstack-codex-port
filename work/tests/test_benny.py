import json
import subprocess
import unittest
from check import DIST, PLUGIN, UP, read

PACK = DIST / 'automations/benny'
GOOD = json.loads(read(PACK / 'example.json'))
REPRO = dict(GOOD, stage='reproduce', sender='COORD', trustedSender='COORD', verdictCount=1,
             markers=['bug'], assigned=False, existingFix=False, controlVerified=True,
             reproduced=True, evidenceVerified=True, boundedFix=True, fixVerified=True,
             rejectionWindowClear=True, draftAllowed=True)


class Benny(unittest.TestCase):
    def verdict(self, data, exit_code, value):
        r = subprocess.run(['node', str(PACK/'guard.mjs')], input=json.dumps(data), text=True,
                           capture_output=True, timeout=8)
        self.assertEqual(r.returncode, exit_code)
        if exit_code < 2:
            self.assertEqual(json.loads(r.stdout),
                             {'state':'hold','reason':value} if exit_code else {'state':'draft-only','next':value})

    def test_T18_scope(self):
        for changed,reason in [
            ({'topLevel':False},'source'),({'parent':'0.999999'},'source'),({'parentPresent':False},'source'),
            ({'workerHasSlack':True},'isolation'),({'isolationVerified':False},'isolation'),
            ({'duplicate':True},'dedupe'),({'priorUnknown':True},'dedupe'),
            ({'trackerAccepted':True},'reconcile-compensation'),({'verdictCount':1},'verdict'),
            ({'objection':True},'stop'),({'withinBudget':False},'stop')]:
            self.verdict(dict(GOOD, **changed), 1, reason)
        self.verdict(GOOD, 0, 'one-thread-verdict')
        self.verdict({}, 2, None)

    def test_T18_repro(self):
        for changed,reason in [
            ({'sender':'IMPOSTOR'}, 'identity-or-marker'),({'markers':['other']},'identity-or-marker'),
            ({'markers':['bug','performance']},'identity-or-marker'),({'assigned':True},'owner'),
            ({'controlVerified':False},'control'),({'fixVerified':False},'fix-evidence'),
            ({'draftAllowed':False},'fix-evidence'),({'rejectionWindowClear':False},'fix-evidence')]:
            self.verdict(dict(REPRO, **changed),1,reason)
        self.verdict(dict(REPRO, existingFix=True),0,'verify-existing-fix')
        self.verdict(dict(REPRO, reproduced=False),0,'reproduction-report')
        self.verdict(REPRO,0,'draft-pr-description')

    def test_T18_dormant(self):
        original = {x.relative_to(UP / 'automations/benny') for x in (UP / 'automations/benny').rglob('SKILL.md')}
        self.assertEqual(original, {x.relative_to(PACK) for x in PACK.rglob('SKILL.md')})
        self.assertEqual(len(original), 3)
        self.assertFalse((PLUGIN / 'automations').exists())
        bot = read(PLUGIN / 'skills/make-bot-ui/SKILL.md')
        self.assertIn('preview only',bot)
        self.assertIn('200 response acknowledges receipt alone',bot)
        self.assertNotIn('sudo',bot)
