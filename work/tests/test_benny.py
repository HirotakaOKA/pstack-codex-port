import json
import subprocess
import unittest
from check import DIST, PLUGIN, UP, read

PACK = DIST / 'automations/benny'
GOOD = json.loads(read(PACK / 'example.json'))
REPRO = dict(GOOD, stage='reproduce', sender='COORD', trustedSender='COORD', verdictCount=1,
             markers=['bug'], verdictParent=GOOD['root'], assigned=False, baselineRuns=2,
             patchedRuns=2, rootCauseVerified=True, regressionChecks=True, existingFix=False, controlVerified=True,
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
            ({'duplicate':True},'dedupe'),({'replyConfirmed':True},'dedupe'),({'replyConfirmed':None},'dedupe'),({'priorUnknown':True},'dedupe'),
            ({'trackerAccepted':True},'reconcile-compensation'),({'verdictCount':1},'verdict'),
            ({'objection':True},'stop'),({'withinBudget':False},'stop')]:
            self.verdict(dict(GOOD, **changed), 1, reason)
        self.verdict(GOOD, 0, 'one-thread-verdict')
        self.verdict({}, 2, None)

    def test_T18_repro(self):
        for changed,reason in [
            ({'sender':'IMPOSTOR'}, 'identity-or-marker'),({'markers':['other']},'identity-or-marker'),
            ({'markers':['bug','performance']},'identity-or-marker'),({'assigned':True},'owner'),
            ({'controlVerified':False},'control'),({'existingFix':True,'controlVerified':False},'control'),
            ({'baselineRuns':1},'reproduction-evidence'),({'baselineRuns':'2'},'reproduction-evidence'),
            ({'verdictParent':'1000.123456'},'identity-or-marker'),({'reproduced':None},'reproduction-evidence'),
            ({'patchedRuns':1},'fix-evidence'),({'rootCauseVerified':False},'fix-evidence'),
            ({'regressionChecks':False},'fix-evidence'),({'fixVerified':False},'fix-evidence'),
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

    def test_T18_manual_only(self):
        import re
        for name in ['triage-issue-reports','reproduce-and-fix-issues']:
            rel = 'automations/benny/skills/'+name+'/SKILL.md'
            src, port=read(UP/rel),read(DIST/rel)
            self.assertEqual(re.findall(r'^## (\d+)\.',src,re.M),re.findall(r'^## (\d+)\.',port,re.M))
            self.assertIn('Manual draft mode',port)
            self.assertIn('No external',port)
            self.assertNotRegex(port,r'(?im)^(?:- |\d+\. )?(?:Post one|Open a draft pull request|Send only|Create small ordered commits)')
        for p in PACK.rglob('*.mjs'):
            self.assertNotRegex(read(p),r'node:(https?|net|child_process)|\bfetch\(')
