"""Drive actual watch-pr through a private PATH that contains only synthetic readers."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from check import PLUGIN

WATCH = PLUGIN/'skills/poteto-mode/scripts/watch-pr/watch-pr'
FAKE = r'''#!/usr/bin/env python3
import json,os,sys
from pathlib import Path
opt=sys.argv[1:]
case=os.environ['CASE']
ledger=Path('reads')
sha='a'*40
with ledger.open('a') as f: print(*opt[:2],file=f)
def answer(obj,exit=0):
    print(json.dumps(obj))
    sys.exit(exit)
def node(n,h,b):
    return dict(number=n,headRefName=h,baseRefName=b,isCrossRepository=False)
if opt[0]=='pr':
    assert opt[opt.index('--repo')+1]=='fixture/local'
    if opt[1]=='list':
        if case=='absent': answer([])
        if case=='ambiguous': answer([node(1,'one','main'),node(2,'two','one'),node(3,'two','unrelated'),node(4,'three','two')])
        if case=='many': answer([node(n,str(n),'main') for n in range(1,301)])
        answer([node(1,'one','main'),node(2,'two','one')])
    n=int(opt[2])
    if opt[1]=='view':
        merged=case in ['complete','wrong-trunk','bad-date','bad-sha','out-of-order']
        if case=='out-of-order' and n==1: merged=False
        base='main' if merged or n==1 else 'one'
        if case in ['wrong-trunk','unexpected-base']: base='somewhere'
        oid='bad' if case=='bad-sha' else sha
        if case=='head-change' and ledger.read_text().count('pr view')>1: oid='b'*40
        answer(dict(number=n if case!='wrong-number' else n+1,url='https://github.com/fixture/local/pull/'+str(n),
                    mergeable='MERGEABLE',mergeStateStatus='CLEAN',reviewDecision='APPROVED',headRefOid=oid,
                    headRefName='one' if n==1 else 'two',baseRefName=base,isDraft=False,
                    state='MERGED' if merged else 'OPEN',
                    mergedAt=('bad-date' if case=='bad-date' else '2026-12-18T00:00:00Z') if merged else None))
    if opt[1]=='checks':
        if case in ['graphql','rollup-mismatch','no-checks']: answer([],1)
        checks=[dict(name='build',state='SUCCESS',bucket='pass')]
        if case=='bad-status': checks.append(dict(name='smoke',state='CANCELLED',bucket='pass'))
        if case=='gate': checks.append(dict(name='Code Review Gate',state='ACTION_REQUIRED',bucket='fail'))
        if case=='gate-pending': checks.append(dict(name='Code Review Gate',state='PENDING',bucket='pending'))
        if case=='failure': answer([dict(name='build',state='FAILURE',bucket='fail')],1)
        answer(checks)
if opt[:2]==['api','graphql']:
    assert 'owner=fixture' in opt and 'repo=local' in opt
    assert any(arg in ['pr=1','pr=2'] for arg in opt)
    query=next(s for s in opt if s.startswith('query='))
    assert 'mutation' not in query
    page=dict(hasNextPage=False,endCursor=None)
    def comment(body):
        return dict(body=body,author=dict(login='reviewer'),createdAt='2026-12-18T00:00:00Z',path='example',line=1)
    def result(**obj):
        r=dict(data=dict(repository=dict(pullRequest=obj)))
        if case=='partial': r['errors']=[dict(message='untrusted text should not be echoed')]
        answer(r)
    if 'ReviewThreads' in query:
        if case=='read-denied':
            print('synthetic private detail',file=sys.stderr)
            sys.exit(1)
        nodes=[]
        if case=='thread':
            nodes=[dict(id='t1',isResolved=False,comments=dict(nodes=[comment('first')]),
                        latest=dict(nodes=[comment('latest')]))]
        result(reviewThreads=dict(nodes=nodes,pageInfo=page))
    if 'PrCheckRollup' in query:
        nodes=[dict(__typename='CheckRun',name='build',status='COMPLETED',conclusion='SUCCESS')]
        if case=='no-checks': nodes=[]
        commit=dict(oid='b'*40 if case=='rollup-mismatch' else sha,
                    statusCheckRollup=dict(contexts=dict(nodes=nodes,pageInfo=page)))
        result(commits=dict(nodes=[dict(commit=commit)]))
    if 'PrCommitStatuses' in query:
        commit=dict(oid=sha,statusCheckRollup=dict(state='SUCCESS'))
        result(commits=dict(nodes=[dict(commit=commit)]))
sys.exit(97)
'''


@unittest.skipUnless(sys.platform.startswith('linux'),'POSIX fake gh')
class Reader(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(prefix='watch 空 白 ')
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        tools=self.root/'private'
        tools.mkdir()
        for tool in ['node','python3','dirname']:
            (tools/tool).symlink_to(shutil.which(tool))
        gh=tools/'gh'
        gh.write_text(FAKE)
        gh.chmod(0o700)
        self.env=dict(HOME=tmp.name,LANG='C.UTF-8',PATH=str(tools))

    def run_case(self,case,expected,*args):
        base=['--live','--owner','fixture','--repo','local','--pr','1','--timeout','2',
              '--max-query-errors','1','--interval','0.1']
        calls=self.root/'reads'
        calls.write_text('')
        r=subprocess.run([str(WATCH),*base,*args],cwd=self.root,capture_output=True,timeout=12,
                         env=dict(self.env,CASE=case))
        self.assertNotIn(b'private detail', r.stdout+r.stderr)
        self.assertNotIn(b'untrusted text',r.stdout+r.stderr)
        self.assertFalse(set(calls.read_text().splitlines())-{'pr view','pr list','api graphql','pr checks'})
        out=[json.loads(s) for s in r.stdout.splitlines()]
        self.assertTrue(out,(r.stderr[:200],case))
        self.assertEqual(r.returncode,expected,(case,out[-1]['kind']))
        self.assertTrue(out[-1]['terminal'])
        self.assertEqual(out[-1]['exitCode'],r.returncode)
        return out[-1]

    def test_T15_live_contract_with_offline_reader(self):
        self.assertEqual(self.run_case('ok',0)['kind'],'READY')
        self.assertEqual(self.run_case('graphql',0)['kind'],'READY')
        self.assertEqual(self.run_case('ok',0,'--stack')['kind'],'READY')
        for case,status in [('thread',3),('failure',4),('read-denied',7),('partial',7),
                            ('no-checks',7),('head-change',7)]:
            with self.subTest(case=case):
                self.run_case(case,status)
        row=self.run_case('thread',0,'--status-only')['rows'][0]
        self.assertEqual(row['threads'][0]['latestComment']['body'],'latest')
        self.run_case('many',7,'--stack')

    def test_T15_reject_ambiguous_success(self):
        for case,status,opts in [
            ('bad-status',4,[]),('gate',6,[]),('gate-pending',6,[]),('wrong-number',7,[]),
            ('unexpected-base',7,['--base','main']),('rollup-mismatch',7,[]),
            ('absent',7,['--stack']),('ambiguous',7,['--stack'])]:
            with self.subTest(case=case):
                self.run_case(case,status,*opts)

    def test_T16_queue_evidence(self):
        args=['--queued-stack','--base','main','--stack-prs','1,2']
        self.assertEqual(self.run_case('complete',0,*args)['kind'],'COMPLETE')
        for case in ['wrong-trunk','bad-date','bad-sha','out-of-order']:
            with self.subTest(case=case):
                self.run_case(case,7,*args)

    def test_T15_T23_absolute_tool_only(self):
        # Harmless shadow in the caller directory. Never consult an actual forge.
        other=self.root/'gh'
        other.write_text('#!/bin/sh\nexit 9\n')
        other.chmod(0o700)
        self.env['PATH']=os.pathsep.join(['.',str(self.root),self.env['PATH']])
        self.assertEqual(self.run_case('ok',0)['kind'],'READY')
        (self.root/'private/gh').unlink()
        args=['--live','--owner','fixture','--repo','local','--pr','1','--status-only']
        p=subprocess.run([str(WATCH),*args],cwd=self.root,capture_output=True,timeout=10,env=self.env)
        self.assertEqual(p.returncode,7,(p.stdout[:200],p.stderr[:200]))
        self.assertNotIn(b'READY',p.stdout)
